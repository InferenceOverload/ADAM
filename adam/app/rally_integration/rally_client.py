"""
ADAM Rally API Client

Enterprise-grade Rally client for Hartford Insurance
Provides async operations, connection pooling, and comprehensive error handling
"""

import asyncio
import aiohttp
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Union, AsyncGenerator
from dataclasses import dataclass, field
import uuid
from pathlib import Path

# GCP imports
from google.cloud import secretmanager
from google.cloud import logging as cloud_logging

# ADAM imports  
from ..adam_core.models import (
    ADAMError, ErrorCodes, CircuitBreakerState, TelemetryEvent,
    WorkflowResponse
)
from .rally_models import (
    RallyWorkItem, RallyEpic, RallyFeature, RallyStory, RallyTask,
    RallyQueryFilter, RallyBatchOperation, RallyStatus, RallyState
)


@dataclass
class RallyConfig:
    """Rally configuration for Hartford Insurance ADAM integration"""
    
    # Rally instance details
    base_url: str = "https://rally1.rallydev.com/slm/webservice/v2.0"
    workspace_oid: str = ""  # Hartford's Rally workspace OID
    project_oid: str = ""    # ADAM project OID in Rally
    
    # Authentication
    api_key: str = ""
    username: str = ""
    
    # Performance settings
    max_concurrent_requests: int = 10
    request_timeout: int = 30
    retry_attempts: int = 3
    retry_delay: float = 1.0
    
    # Rate limiting (Rally API limits)
    max_requests_per_minute: int = 1000
    max_requests_per_hour: int = 50000
    
    # Connection pooling
    connection_pool_size: int = 100
    connection_keepalive: int = 30
    
    # Hartford compliance
    audit_logging_enabled: bool = True
    encryption_in_transit: bool = True
    
    @classmethod
    def from_secret_manager(cls, gcp_project_id: str) -> 'RallyConfig':
        """
        Load Rally configuration from GCP Secret Manager
        
        Expected secrets in Secret Manager:
        - rally-api-credentials: {"api_key": "...", "username": "..."}
        - rally-instance-config: {"workspace_oid": "...", "project_oid": "..."}
        """
        try:
            client = secretmanager.SecretManagerServiceClient()
            
            # Get Rally API credentials
            credentials_secret = f"projects/{gcp_project_id}/secrets/rally-api-credentials/versions/latest"
            credentials_response = client.access_secret_version(request={"name": credentials_secret})
            credentials_data = json.loads(credentials_response.payload.data.decode("UTF-8"))
            
            # Get Rally instance configuration  
            config_secret = f"projects/{gcp_project_id}/secrets/rally-instance-config/versions/latest"
            config_response = client.access_secret_version(request={"name": config_secret})
            config_data = json.loads(config_response.payload.data.decode("UTF-8"))
            
            return cls(
                api_key=credentials_data["api_key"],
                username=credentials_data["username"],
                workspace_oid=config_data["workspace_oid"],
                project_oid=config_data["project_oid"]
            )
            
        except Exception as e:
            logging.error(f"Failed to load Rally config from Secret Manager: {str(e)}")
            raise ADAMError(
                error_type="ConfigurationError",
                error_code=ErrorCodes.SECRETS_UNAVAILABLE,
                message=f"Cannot access Rally configuration: {str(e)}",
                recoverable=False,
                suggested_actions=[
                    "Verify GCP Secret Manager permissions",
                    "Check that rally-api-credentials secret exists",
                    "Validate rally-instance-config secret exists"
                ]
            )
    
    def validate(self) -> List[str]:
        """Validate configuration"""
        errors = []
        
        if not self.api_key:
            errors.append("Rally API key is required")
        if not self.username:
            errors.append("Rally username is required")
        if not self.workspace_oid:
            errors.append("Rally workspace OID is required")
        if not self.project_oid:
            errors.append("Rally project OID is required")
        if not self.base_url.startswith("https://"):
            errors.append("Rally base URL must use HTTPS")
            
        return errors


class RallyRateLimiter:
    """Rate limiter for Rally API compliance"""
    
    def __init__(self, max_per_minute: int = 1000, max_per_hour: int = 50000):
        self.max_per_minute = max_per_minute
        self.max_per_hour = max_per_hour
        self.minute_requests: List[datetime] = []
        self.hour_requests: List[datetime] = []
        self._lock = asyncio.Lock()
    
    async def acquire(self) -> bool:
        """Acquire rate limit permission"""
        async with self._lock:
            now = datetime.utcnow()
            
            # Clean old requests
            minute_ago = now - timedelta(minutes=1)
            hour_ago = now - timedelta(hours=1)
            
            self.minute_requests = [req for req in self.minute_requests if req > minute_ago]
            self.hour_requests = [req for req in self.hour_requests if req > hour_ago]
            
            # Check limits
            if len(self.minute_requests) >= self.max_per_minute:
                return False
            if len(self.hour_requests) >= self.max_per_hour:
                return False
            
            # Record request
            self.minute_requests.append(now)
            self.hour_requests.append(now)
            
            return True
    
    async def wait_if_needed(self) -> None:
        """Wait if rate limit would be exceeded"""
        while not await self.acquire():
            await asyncio.sleep(0.1)


class ADAMRallyClient:
    """
    Production Rally API client for ADAM virtual teammate
    
    Features:
    - Async operations with connection pooling
    - Automatic rate limiting and retry logic  
    - Circuit breaker for fault tolerance
    - Comprehensive audit logging
    - Hartford security compliance
    """
    
    def __init__(self, config: RallyConfig):
        self.config = config
        self.session: Optional[aiohttp.ClientSession] = None
        self.rate_limiter = RallyRateLimiter(
            config.max_requests_per_minute,
            config.max_requests_per_hour
        )
        
        # Circuit breakers for different operations
        self.circuit_breakers = {
            "create": CircuitBreakerState("rally_create"),
            "update": CircuitBreakerState("rally_update"),
            "query": CircuitBreakerState("rally_query"),
            "delete": CircuitBreakerState("rally_delete")
        }
        
        # Setup logging
        self.logger = logging.getLogger('adam.rally_client')
        
        # Initialize GCP Cloud Logging for audit trail
        if config.audit_logging_enabled:
            try:
                cloud_logging_client = cloud_logging.Client()
                cloud_logging_client.setup_logging()
                self.audit_logger = logging.getLogger('adam.rally_audit')
            except Exception as e:
                self.logger.warning(f"Could not initialize GCP Cloud Logging: {str(e)}")
                self.audit_logger = self.logger
        else:
            self.audit_logger = self.logger
    
    async def __aenter__(self):
        """Async context manager entry"""
        await self._initialize_session()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self._cleanup_session()
    
    async def _initialize_session(self) -> None:
        """Initialize aiohttp session with connection pooling"""
        connector = aiohttp.TCPConnector(
            limit=self.config.connection_pool_size,
            limit_per_host=20,
            keepalive_timeout=self.config.connection_keepalive,
            enable_cleanup_closed=True
        )
        
        timeout = aiohttp.ClientTimeout(total=self.config.request_timeout)
        
        # Hartford security: Use API key authentication
        auth = aiohttp.BasicAuth(self.config.username, self.config.api_key)
        
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': 'ADAM-Hartford-Insurance/1.0.0',
            'X-ADAM-Version': '1.0.0'
        }
        
        self.session = aiohttp.ClientSession(
            connector=connector,
            timeout=timeout,
            auth=auth,
            headers=headers
        )
        
        self.logger.info("ADAM Rally client session initialized")
    
    async def _cleanup_session(self) -> None:
        """Cleanup aiohttp session"""
        if self.session:
            await self.session.close()
            self.logger.info("ADAM Rally client session closed")
    
    async def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        operation_type: str = "query"
    ) -> Dict[str, Any]:
        """
        Make authenticated request to Rally API with error handling
        """
        circuit_breaker = self.circuit_breakers.get(operation_type)
        
        if circuit_breaker and not circuit_breaker.should_allow_request():
            raise ADAMError(
                error_type="CircuitBreakerOpen",
                error_code=ErrorCodes.RALLY_CONNECTION_FAILED,
                message=f"Rally {operation_type} circuit breaker is open",
                recoverable=True,
                suggested_actions=["Wait for circuit breaker to reset", "Check Rally service status"]
            )
        
        # Apply rate limiting
        await self.rate_limiter.wait_if_needed()
        
        url = f"{self.config.base_url}/{endpoint.lstrip('/')}"
        request_id = str(uuid.uuid4())
        
        # Audit logging
        self.audit_logger.info({
            "event": "rally_api_request",
            "request_id": request_id,
            "method": method,
            "endpoint": endpoint,
            "operation_type": operation_type,
            "timestamp": datetime.utcnow().isoformat(),
            "user": self.config.username
        })
        
        for attempt in range(self.config.retry_attempts):
            try:
                start_time = datetime.utcnow()
                
                if method.upper() == "GET":
                    response = await self.session.get(url, params=params)
                elif method.upper() == "POST":
                    response = await self.session.post(url, json=data, params=params)
                elif method.upper() == "PUT":
                    response = await self.session.put(url, json=data, params=params)
                elif method.upper() == "DELETE":
                    response = await self.session.delete(url, params=params)
                else:
                    raise ValueError(f"Unsupported HTTP method: {method}")
                
                duration = (datetime.utcnow() - start_time).total_seconds() * 1000
                
                # Handle response
                if response.status == 200:
                    result = await response.json()
                    
                    # Record success for circuit breaker
                    if circuit_breaker:
                        circuit_breaker.record_success()
                    
                    # Success audit log
                    self.audit_logger.info({
                        "event": "rally_api_success",
                        "request_id": request_id,
                        "duration_ms": duration,
                        "status_code": response.status,
                        "timestamp": datetime.utcnow().isoformat()
                    })
                    
                    return result
                
                else:
                    error_text = await response.text()
                    
                    # Record failure for circuit breaker
                    if circuit_breaker:
                        circuit_breaker.record_failure()
                    
                    # Error audit log
                    self.audit_logger.error({
                        "event": "rally_api_error",
                        "request_id": request_id,
                        "status_code": response.status,
                        "error": error_text,
                        "attempt": attempt + 1,
                        "timestamp": datetime.utcnow().isoformat()
                    })
                    
                    if attempt == self.config.retry_attempts - 1:
                        raise ADAMError(
                            error_type="RallyAPIError",
                            error_code=ErrorCodes.RALLY_CONNECTION_FAILED,
                            message=f"Rally API error {response.status}: {error_text}",
                            recoverable=response.status >= 500,
                            context={
                                "status_code": response.status,
                                "endpoint": endpoint,
                                "method": method
                            }
                        )
            
            except aiohttp.ClientError as e:
                if circuit_breaker:
                    circuit_breaker.record_failure()
                
                self.logger.error(f"Rally API client error (attempt {attempt + 1}): {str(e)}")
                
                if attempt == self.config.retry_attempts - 1:
                    raise ADAMError(
                        error_type="RallyConnectionError",
                        error_code=ErrorCodes.RALLY_CONNECTION_FAILED,
                        message=f"Failed to connect to Rally API: {str(e)}",
                        recoverable=True,
                        suggested_actions=[
                            "Check network connectivity",
                            "Verify Rally service status",
                            "Validate authentication credentials"
                        ]
                    )
            
            # Wait before retry
            if attempt < self.config.retry_attempts - 1:
                await asyncio.sleep(self.config.retry_delay * (2 ** attempt))  # Exponential backoff
    
    async def create_work_item(
        self,
        work_item_type: str,
        work_item: RallyWorkItem
    ) -> Dict[str, Any]:
        """
        Create a Rally work item (Epic, Feature, Story, or Task)
        
        Args:
            work_item_type: Rally type ("HierarchicalRequirement", "Task", etc.)
            work_item: Work item data
            
        Returns:
            Dict containing creation result with Rally references
        """
        try:
            self.logger.info(f"ADAM creating Rally {work_item_type}: {work_item.name}")
            
            # Prepare payload
            payload = {
                work_item_type: {
                    **work_item.to_rally_payload(),
                    "Workspace": f"/workspace/{self.config.workspace_oid}",
                    "Project": f"/project/{self.config.project_oid}"
                }
            }
            
            # Make request
            response = await self._make_request(
                method="POST",
                endpoint=f"{work_item_type.lower()}/create",
                data=payload,
                operation_type="create"
            )
            
            # Extract result
            create_result = response.get("CreateResult", {})
            if create_result.get("Errors"):
                error_messages = [error.get("Message", "Unknown error") for error in create_result["Errors"]]
                raise ADAMError(
                    error_type="RallyValidationError",
                    error_code=ErrorCodes.RALLY_CONNECTION_FAILED,
                    message=f"Rally validation errors: {', '.join(error_messages)}",
                    recoverable=True
                )
            
            rally_object = create_result.get("Object", {})
            
            result = {
                "status": "success",
                "formatted_id": rally_object.get("FormattedID"),
                "object_id": rally_object.get("ObjectID"),
                "ref": rally_object.get("_ref"),
                "url": f"https://rally1.rallydev.com/#/{self.config.workspace_oid}d/detail/{work_item_type.lower()}/{rally_object.get('FormattedID')}",
                "created_at": datetime.utcnow().isoformat()
            }
            
            self.logger.info(f"ADAM successfully created Rally {work_item_type} {result['formatted_id']}")
            return result
            
        except ADAMError:
            raise
        except Exception as e:
            self.logger.error(f"ADAM unexpected error creating {work_item_type}: {str(e)}")
            raise ADAMError(
                error_type="UnexpectedError",
                error_code=ErrorCodes.RALLY_CONNECTION_FAILED,
                message=f"Unexpected error creating Rally work item: {str(e)}",
                recoverable=False
            )
    
    async def update_work_item(
        self,
        work_item_ref: str,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update existing Rally work item"""
        try:
            self.logger.info(f"ADAM updating Rally work item: {work_item_ref}")
            
            # Extract work item type from ref
            work_item_type = work_item_ref.split('/')[-2]
            
            payload = {work_item_type: updates}
            
            response = await self._make_request(
                method="POST",
                endpoint=f"{work_item_ref}/update",
                data=payload,
                operation_type="update"
            )
            
            update_result = response.get("OperationResult", {})
            if update_result.get("Errors"):
                error_messages = [error.get("Message", "Unknown error") for error in update_result["Errors"]]
                raise ADAMError(
                    error_type="RallyUpdateError",
                    error_code=ErrorCodes.RALLY_CONNECTION_FAILED,
                    message=f"Rally update errors: {', '.join(error_messages)}",
                    recoverable=True
                )
            
            result = {
                "status": "success",
                "ref": work_item_ref,
                "updated_at": datetime.utcnow().isoformat(),
                "updates": updates
            }
            
            self.logger.info(f"ADAM successfully updated Rally work item {work_item_ref}")
            return result
            
        except ADAMError:
            raise
        except Exception as e:
            self.logger.error(f"ADAM unexpected error updating work item: {str(e)}")
            raise ADAMError(
                error_type="UnexpectedError",
                error_code=ErrorCodes.RALLY_CONNECTION_FAILED,
                message=f"Unexpected error updating Rally work item: {str(e)}",
                recoverable=False
            )
    
    async def query_work_items(
        self,
        work_item_type: str,
        query_filter: Optional[RallyQueryFilter] = None,
        fetch_fields: Optional[List[str]] = None,
        order: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Query Rally work items with filters"""
        try:
            params = {
                "pagesize": min(limit, 200),  # Rally API limit
                "start": 1
            }
            
            if query_filter:
                query_string = query_filter.to_rally_query()
                if query_string:
                    params["query"] = query_string
            
            if fetch_fields:
                params["fetch"] = ",".join(fetch_fields)
            
            if order:
                params["order"] = order
            
            response = await self._make_request(
                method="GET",
                endpoint=f"{work_item_type.lower()}",
                params=params,
                operation_type="query"
            )
            
            query_result = response.get("QueryResult", {})
            results = query_result.get("Results", [])
            
            self.logger.info(f"ADAM queried {len(results)} Rally {work_item_type} items")
            return results
            
        except ADAMError:
            raise
        except Exception as e:
            self.logger.error(f"ADAM unexpected error querying work items: {str(e)}")
            raise ADAMError(
                error_type="UnexpectedError",
                error_code=ErrorCodes.RALLY_CONNECTION_FAILED,
                message=f"Unexpected error querying Rally work items: {str(e)}",
                recoverable=False
            )
    
    async def batch_create_work_items(
        self,
        batch_operation: RallyBatchOperation
    ) -> List[Dict[str, Any]]:
        """Create multiple work items efficiently"""
        validation_errors = batch_operation.validate()
        if validation_errors:
            raise ADAMError(
                error_type="BatchValidationError",
                error_code=ErrorCodes.WORKFLOW_INVALID_REQUEST,
                message=f"Batch operation validation failed: {', '.join(validation_errors)}",
                recoverable=True
            )
        
        results = []
        
        # Process in smaller batches for reliability
        batch_size = 20
        work_items = batch_operation.work_items
        
        for i in range(0, len(work_items), batch_size):
            batch = work_items[i:i + batch_size]
            
            # Create semaphore to limit concurrent requests
            semaphore = asyncio.Semaphore(self.config.max_concurrent_requests)
            
            async def create_item(item):
                async with semaphore:
                    if isinstance(item, RallyEpic):
                        return await self.create_work_item("HierarchicalRequirement", item)
                    elif isinstance(item, RallyFeature):
                        return await self.create_work_item("HierarchicalRequirement", item)
                    elif isinstance(item, RallyStory):
                        return await self.create_work_item("HierarchicalRequirement", item)
                    elif isinstance(item, RallyTask):
                        return await self.create_work_item("Task", item)
                    else:
                        raise ValueError(f"Unsupported work item type: {type(item)}")
            
            # Execute batch concurrently
            batch_results = await asyncio.gather(
                *[create_item(item) for item in batch],
                return_exceptions=True
            )
            
            # Process results
            for result in batch_results:
                if isinstance(result, Exception):
                    results.append({
                        "status": "failed",
                        "error": str(result)
                    })
                else:
                    results.append(result)
        
        self.logger.info(f"ADAM batch created {len(results)} Rally work items")
        return results
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform health check on Rally connection"""
        try:
            start_time = datetime.utcnow()
            
            # Simple query to test connection
            await self._make_request(
                method="GET",
                endpoint="workspace",
                params={"pagesize": 1},
                operation_type="query"
            )
            
            duration = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            return {
                "status": "healthy",
                "response_time_ms": duration,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
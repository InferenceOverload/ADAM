"""
ADAM API Interface

External system communication and API management for Hartford Insurance workflows
"""

import asyncio
import aiohttp
import logging
from typing import Dict, Any, List, Optional, Union, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import json
import time
import hashlib
import hmac
import base64
from urllib.parse import urljoin, urlencode

from .models import (
    WorkflowContext, SecurityLevel, Priority, ADAMError, ErrorCodes,
    CircuitBreakerState, TelemetryEvent
)
from .error_recovery import ErrorRecoveryManager

class APIProvider(Enum):
    """Supported API providers"""
    RALLY = "rally"
    GITHUB = "github"
    GCP = "gcp"
    HARTFORD_INTERNAL = "hartford_internal"
    THIRD_PARTY = "third_party"

class AuthenticationType(Enum):
    """Authentication types"""
    NONE = "none"
    BASIC = "basic"
    BEARER_TOKEN = "bearer_token"
    API_KEY = "api_key"
    OAUTH2 = "oauth2"
    HMAC = "hmac"
    CUSTOM = "custom"

class RateLimitStrategy(Enum):
    """Rate limiting strategies"""
    FIXED_WINDOW = "fixed_window"
    SLIDING_WINDOW = "sliding_window"
    TOKEN_BUCKET = "token_bucket"
    EXPONENTIAL_BACKOFF = "exponential_backoff"

@dataclass
class APIConfiguration:
    """API configuration for external systems"""
    provider: APIProvider
    base_url: str
    authentication_type: AuthenticationType
    
    # Authentication details
    api_key: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    token: Optional[str] = None
    oauth2_config: Dict[str, Any] = field(default_factory=dict)
    
    # Rate limiting
    rate_limit_strategy: RateLimitStrategy = RateLimitStrategy.TOKEN_BUCKET
    requests_per_minute: int = 60
    burst_limit: int = 10
    
    # Timeouts and retries
    connection_timeout: int = 30
    read_timeout: int = 60
    max_retries: int = 3
    retry_backoff_factor: float = 1.5
    
    # Security
    verify_ssl: bool = True
    security_level: SecurityLevel = SecurityLevel.INTERNAL
    
    # Headers
    default_headers: Dict[str, str] = field(default_factory=dict)
    
    # Circuit breaker settings
    circuit_breaker_failure_threshold: int = 5
    circuit_breaker_recovery_timeout: int = 300

@dataclass
class APIRequest:
    """API request specification"""
    method: str  # GET, POST, PUT, DELETE, PATCH
    endpoint: str
    
    # Request data
    headers: Dict[str, str] = field(default_factory=dict)
    query_params: Dict[str, Any] = field(default_factory=dict)
    json_data: Optional[Dict[str, Any]] = None
    form_data: Optional[Dict[str, Any]] = None
    body: Optional[str] = None
    
    # Request metadata
    timeout: Optional[int] = None
    retries: Optional[int] = None
    priority: Priority = Priority.MEDIUM
    
    # Security and compliance
    sensitive_data: bool = False
    requires_audit: bool = True
    compliance_tags: List[str] = field(default_factory=list)

@dataclass
class APIResponse:
    """API response wrapper"""
    status_code: int
    headers: Dict[str, str]
    content: Union[Dict[str, Any], str, bytes]
    
    # Response metadata
    request_id: str
    response_time_ms: int
    timestamp: datetime
    
    # Success/failure status
    is_success: bool
    error_message: Optional[str] = None
    
    # Rate limiting info
    rate_limit_remaining: Optional[int] = None
    rate_limit_reset: Optional[datetime] = None

class RateLimiter:
    """Rate limiter implementation"""
    
    def __init__(self, strategy: RateLimitStrategy, requests_per_minute: int, burst_limit: int):
        self.strategy = strategy
        self.requests_per_minute = requests_per_minute
        self.burst_limit = burst_limit
        
        # Token bucket implementation
        self.tokens = burst_limit
        self.last_refill = time.time()
        self.refill_rate = requests_per_minute / 60.0  # tokens per second
        
        # Sliding window implementation
        self.request_times: List[float] = []
        
    async def acquire(self) -> bool:
        """Acquire permission to make request"""
        
        if self.strategy == RateLimitStrategy.TOKEN_BUCKET:
            return await self._token_bucket_acquire()
        elif self.strategy == RateLimitStrategy.SLIDING_WINDOW:
            return await self._sliding_window_acquire()
        else:
            return True  # No limiting
    
    async def _token_bucket_acquire(self) -> bool:
        """Token bucket rate limiting"""
        current_time = time.time()
        time_passed = current_time - self.last_refill
        
        # Add tokens based on time passed
        tokens_to_add = time_passed * self.refill_rate
        self.tokens = min(self.burst_limit, self.tokens + tokens_to_add)
        self.last_refill = current_time
        
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        
        # Calculate wait time for next token
        wait_time = (1 - self.tokens) / self.refill_rate
        await asyncio.sleep(wait_time)
        self.tokens = 0
        return True
    
    async def _sliding_window_acquire(self) -> bool:
        """Sliding window rate limiting"""
        current_time = time.time()
        window_start = current_time - 60  # 1 minute window
        
        # Remove old requests
        self.request_times = [t for t in self.request_times if t > window_start]
        
        if len(self.request_times) < self.requests_per_minute:
            self.request_times.append(current_time)
            return True
        
        # Calculate wait time until oldest request expires
        oldest_request = min(self.request_times)
        wait_time = (oldest_request + 60) - current_time
        
        if wait_time > 0:
            await asyncio.sleep(wait_time)
        
        self.request_times.append(time.time())
        return True

class ADAMAPIInterface:
    """
    Comprehensive API interface for ADAM external system communication
    Handles Hartford Insurance API integrations with enterprise patterns
    """
    
    def __init__(self, gcp_project_id: str, error_recovery: Optional[ErrorRecoveryManager] = None):
        self.gcp_project_id = gcp_project_id
        self.error_recovery = error_recovery
        self.logger = logging.getLogger('adam.api_interface')
        
        # API configurations
        self._api_configs: Dict[APIProvider, APIConfiguration] = {}
        
        # Rate limiters
        self._rate_limiters: Dict[APIProvider, RateLimiter] = {}
        
        # Circuit breakers
        self._circuit_breakers: Dict[APIProvider, CircuitBreakerState] = {}
        
        # Session management
        self._sessions: Dict[APIProvider, aiohttp.ClientSession] = {}
        
        # Request tracking
        self._active_requests: Dict[str, APIRequest] = {}
        self._request_history: List[Dict[str, Any]] = []
        
        # Initialize default configurations
        self._init_default_configurations()
        
        self.logger.info("ADAM API Interface initialized")
    
    def _init_default_configurations(self):
        """Initialize default API configurations"""
        
        # Rally API configuration
        self._api_configs[APIProvider.RALLY] = APIConfiguration(
            provider=APIProvider.RALLY,
            base_url="https://rally1.rallydev.com",
            authentication_type=AuthenticationType.API_KEY,
            requests_per_minute=100,
            burst_limit=20,
            connection_timeout=30,
            read_timeout=60,
            security_level=SecurityLevel.INTERNAL,
            default_headers={
                "Content-Type": "application/json",
                "User-Agent": "ADAM-Hartford-Insurance/1.0"
            }
        )
        
        # GitHub API configuration
        self._api_configs[APIProvider.GITHUB] = APIConfiguration(
            provider=APIProvider.GITHUB,
            base_url="https://api.github.com",
            authentication_type=AuthenticationType.BEARER_TOKEN,
            requests_per_minute=5000,  # GitHub has high limits for enterprise
            burst_limit=100,
            connection_timeout=30,
            read_timeout=60,
            security_level=SecurityLevel.INTERNAL,
            default_headers={
                "Content-Type": "application/json",
                "Accept": "application/vnd.github.v3+json",
                "User-Agent": "ADAM-Hartford-Insurance/1.0"
            }
        )
        
        # GCP APIs configuration
        self._api_configs[APIProvider.GCP] = APIConfiguration(
            provider=APIProvider.GCP,
            base_url="https://googleapis.com",
            authentication_type=AuthenticationType.OAUTH2,
            requests_per_minute=600,
            burst_limit=50,
            connection_timeout=30,
            read_timeout=120,
            security_level=SecurityLevel.INTERNAL,
            default_headers={
                "Content-Type": "application/json"
            }
        )
        
        # Initialize rate limiters and circuit breakers
        for provider, config in self._api_configs.items():
            self._rate_limiters[provider] = RateLimiter(
                config.rate_limit_strategy,
                config.requests_per_minute,
                config.burst_limit
            )
            
            self._circuit_breakers[provider] = CircuitBreakerState(
                name=provider.value,
                failure_threshold=config.circuit_breaker_failure_threshold,
                timeout_seconds=config.circuit_breaker_recovery_timeout
            )
    
    def configure_api(self, provider: APIProvider, config: APIConfiguration):
        """Configure API settings for a provider"""
        self._api_configs[provider] = config
        
        # Update rate limiter
        self._rate_limiters[provider] = RateLimiter(
            config.rate_limit_strategy,
            config.requests_per_minute,
            config.burst_limit
        )
        
        # Update circuit breaker
        self._circuit_breakers[provider] = CircuitBreakerState(
            name=provider.value,
            failure_threshold=config.circuit_breaker_failure_threshold,
            timeout_seconds=config.circuit_breaker_recovery_timeout
        )
        
        self.logger.info(f"API configuration updated for {provider.value}")
    
    async def make_request(self, provider: APIProvider, request: APIRequest,
                          context: Optional[WorkflowContext] = None) -> APIResponse:
        """
        Make authenticated API request with full error handling
        
        Args:
            provider: API provider
            request: Request specification
            context: Workflow context for tracking
            
        Returns:
            APIResponse with result
        """
        
        request_id = self._generate_request_id(provider, request)
        start_time = time.time()
        
        try:
            self.logger.info(f"Making {request.method} request to {provider.value}: {request.endpoint}")
            
            # Check circuit breaker
            if not self._circuit_breakers[provider].should_allow_request():
                raise ADAMError(
                    error_type="CIRCUIT_BREAKER_OPEN",
                    error_code=ErrorCodes.RALLY_CONNECTION_FAILED,
                    message=f"Circuit breaker open for {provider.value}",
                    recoverable=True
                )
            
            # Rate limiting
            await self._rate_limiters[provider].acquire()
            
            # Track active request
            self._active_requests[request_id] = request
            
            # Make the actual request
            response = await self._execute_request(provider, request, request_id)
            
            # Record success
            self._circuit_breakers[provider].record_success()
            
            # Log request completion
            response_time = int((time.time() - start_time) * 1000)
            self._record_request_completion(provider, request, response, response_time, context)
            
            return response
            
        except Exception as e:
            # Record failure
            self._circuit_breakers[provider].record_failure()
            
            response_time = int((time.time() - start_time) * 1000)
            error_response = APIResponse(
                status_code=0,
                headers={},
                content={"error": str(e)},
                request_id=request_id,
                response_time_ms=response_time,
                timestamp=datetime.utcnow(),
                is_success=False,
                error_message=str(e)
            )
            
            # Log error
            self._record_request_error(provider, request, e, response_time, context)
            
            # Attempt error recovery if available
            if self.error_recovery and context:
                recovery_result = await self.error_recovery.handle_error(
                    context, e, f"api_request_{provider.value}"
                )
                
                if recovery_result.get("success"):
                    # Retry the request after recovery
                    return await self.make_request(provider, request, context)
            
            raise e
            
        finally:
            # Cleanup
            self._active_requests.pop(request_id, None)
    
    async def _execute_request(self, provider: APIProvider, request: APIRequest, 
                             request_id: str) -> APIResponse:
        """Execute the actual HTTP request"""
        
        config = self._api_configs[provider]
        
        # Get or create session
        session = await self._get_session(provider)
        
        # Build full URL
        url = urljoin(config.base_url, request.endpoint.lstrip('/'))
        
        # Prepare headers
        headers = {**config.default_headers, **request.headers}
        
        # Add authentication
        await self._add_authentication(provider, headers, request)
        
        # Prepare request parameters
        timeout = aiohttp.ClientTimeout(
            total=request.timeout or config.read_timeout,
            connect=config.connection_timeout
        )
        
        kwargs = {
            'headers': headers,
            'timeout': timeout,
            'ssl': config.verify_ssl
        }
        
        # Add query parameters
        if request.query_params:
            url += '?' + urlencode(request.query_params)
        
        # Add body data
        if request.json_data:
            kwargs['json'] = request.json_data
        elif request.form_data:
            kwargs['data'] = request.form_data
        elif request.body:
            kwargs['data'] = request.body
        
        # Execute request with retries
        for attempt in range((request.retries or config.max_retries) + 1):
            try:
                start_time = time.time()
                
                async with session.request(request.method.upper(), url, **kwargs) as response:
                    content_type = response.headers.get('content-type', '').lower()
                    
                    # Parse response content
                    if 'application/json' in content_type:
                        content = await response.json()
                    elif 'text/' in content_type:
                        content = await response.text()
                    else:
                        content = await response.read()
                    
                    response_time_ms = int((time.time() - start_time) * 1000)
                    
                    # Extract rate limiting information
                    rate_limit_remaining = None
                    rate_limit_reset = None
                    
                    if 'x-ratelimit-remaining' in response.headers:
                        rate_limit_remaining = int(response.headers['x-ratelimit-remaining'])
                    
                    if 'x-ratelimit-reset' in response.headers:
                        reset_timestamp = int(response.headers['x-ratelimit-reset'])
                        rate_limit_reset = datetime.fromtimestamp(reset_timestamp)
                    
                    api_response = APIResponse(
                        status_code=response.status,
                        headers=dict(response.headers),
                        content=content,
                        request_id=request_id,
                        response_time_ms=response_time_ms,
                        timestamp=datetime.utcnow(),
                        is_success=200 <= response.status < 300,
                        error_message=None if 200 <= response.status < 300 else f"HTTP {response.status}",
                        rate_limit_remaining=rate_limit_remaining,
                        rate_limit_reset=rate_limit_reset
                    )
                    
                    if api_response.is_success:
                        return api_response
                    else:
                        # Handle HTTP error
                        if response.status >= 500 and attempt < (request.retries or config.max_retries):
                            # Server error - retry
                            wait_time = config.retry_backoff_factor ** attempt
                            await asyncio.sleep(wait_time)
                            continue
                        else:
                            # Client error or max retries reached
                            return api_response
                            
            except asyncio.TimeoutError:
                if attempt < (request.retries or config.max_retries):
                    wait_time = config.retry_backoff_factor ** attempt
                    await asyncio.sleep(wait_time)
                    continue
                else:
                    raise ADAMError(
                        error_type="API_TIMEOUT",
                        error_code=ErrorCodes.RALLY_CONNECTION_FAILED,
                        message=f"Request timeout for {provider.value}",
                        recoverable=True
                    )
            
            except aiohttp.ClientError as e:
                if attempt < (request.retries or config.max_retries):
                    wait_time = config.retry_backoff_factor ** attempt
                    await asyncio.sleep(wait_time)
                    continue
                else:
                    raise ADAMError(
                        error_type="API_CONNECTION_ERROR",
                        error_code=ErrorCodes.RALLY_CONNECTION_FAILED,
                        message=f"Connection error for {provider.value}: {str(e)}",
                        recoverable=True
                    )
        
        raise ADAMError(
            error_type="API_MAX_RETRIES_EXCEEDED",
            error_code=ErrorCodes.RALLY_CONNECTION_FAILED,
            message=f"Maximum retries exceeded for {provider.value}",
            recoverable=False
        )
    
    async def _get_session(self, provider: APIProvider) -> aiohttp.ClientSession:
        """Get or create HTTP session for provider"""
        
        if provider not in self._sessions or self._sessions[provider].closed:
            config = self._api_configs[provider]
            
            # Create session with appropriate settings
            connector = aiohttp.TCPConnector(
                limit=100,  # Connection pool limit
                limit_per_host=20,
                ttl_dns_cache=300,
                use_dns_cache=True
            )
            
            self._sessions[provider] = aiohttp.ClientSession(
                connector=connector,
                timeout=aiohttp.ClientTimeout(total=config.read_timeout)
            )
        
        return self._sessions[provider]
    
    async def _add_authentication(self, provider: APIProvider, headers: Dict[str, str], 
                                request: APIRequest):
        """Add authentication to request headers"""
        
        config = self._api_configs[provider]
        
        if config.authentication_type == AuthenticationType.API_KEY:
            if config.api_key:
                headers['Authorization'] = f'Bearer {config.api_key}'
        
        elif config.authentication_type == AuthenticationType.BEARER_TOKEN:
            if config.token:
                headers['Authorization'] = f'Bearer {config.token}'
        
        elif config.authentication_type == AuthenticationType.BASIC:
            if config.username and config.password:
                credentials = base64.b64encode(
                    f"{config.username}:{config.password}".encode()
                ).decode()
                headers['Authorization'] = f'Basic {credentials}'
        
        elif config.authentication_type == AuthenticationType.HMAC:
            # HMAC authentication for sensitive APIs
            if config.api_key and hasattr(request, 'json_data'):
                timestamp = str(int(time.time()))
                payload = json.dumps(request.json_data or {}, sort_keys=True)
                
                message = f"{request.method.upper()}\n{request.endpoint}\n{timestamp}\n{payload}"
                signature = hmac.new(
                    config.api_key.encode(),
                    message.encode(),
                    hashlib.sha256
                ).hexdigest()
                
                headers['X-Timestamp'] = timestamp
                headers['X-Signature'] = signature
        
        elif config.authentication_type == AuthenticationType.OAUTH2:
            # OAuth2 token handling (would integrate with GCP service accounts)
            pass
    
    def _generate_request_id(self, provider: APIProvider, request: APIRequest) -> str:
        """Generate unique request ID"""
        timestamp = str(int(time.time() * 1000))
        request_hash = hashlib.md5(
            f"{provider.value}_{request.method}_{request.endpoint}_{timestamp}".encode()
        ).hexdigest()[:8]
        
        return f"{provider.value}_{request_hash}_{timestamp}"
    
    def _record_request_completion(self, provider: APIProvider, request: APIRequest,
                                 response: APIResponse, response_time: int,
                                 context: Optional[WorkflowContext]):
        """Record successful request completion"""
        
        request_record = {
            "timestamp": datetime.utcnow().isoformat(),
            "provider": provider.value,
            "method": request.method,
            "endpoint": request.endpoint,
            "status_code": response.status_code,
            "response_time_ms": response_time,
            "success": response.is_success,
            "workflow_id": context.workflow_id if context else None,
            "rate_limit_remaining": response.rate_limit_remaining
        }
        
        self._request_history.append(request_record)
        
        # Keep only last 1000 requests
        if len(self._request_history) > 1000:
            self._request_history = self._request_history[-1000:]
        
        self.logger.debug(f"API request completed: {provider.value} {request.method} {request.endpoint} - {response.status_code}")
    
    def _record_request_error(self, provider: APIProvider, request: APIRequest,
                            error: Exception, response_time: int,
                            context: Optional[WorkflowContext]):
        """Record request error"""
        
        error_record = {
            "timestamp": datetime.utcnow().isoformat(),
            "provider": provider.value,
            "method": request.method,
            "endpoint": request.endpoint,
            "error": str(error),
            "error_type": type(error).__name__,
            "response_time_ms": response_time,
            "workflow_id": context.workflow_id if context else None
        }
        
        self._request_history.append(error_record)
        
        self.logger.error(f"API request failed: {provider.value} {request.method} {request.endpoint} - {str(error)}")
    
    # High-level API methods for common operations
    
    async def rally_api_call(self, method: str, endpoint: str, data: Dict[str, Any] = None,
                           context: Optional[WorkflowContext] = None) -> APIResponse:
        """Make Rally API call"""
        
        request = APIRequest(
            method=method,
            endpoint=endpoint,
            json_data=data,
            priority=Priority.HIGH,
            requires_audit=True,
            compliance_tags=["SOX", "Hartford_Internal"]
        )
        
        return await self.make_request(APIProvider.RALLY, request, context)
    
    async def github_api_call(self, method: str, endpoint: str, data: Dict[str, Any] = None,
                            context: Optional[WorkflowContext] = None) -> APIResponse:
        """Make GitHub API call"""
        
        request = APIRequest(
            method=method,
            endpoint=endpoint,
            json_data=data,
            priority=Priority.MEDIUM,
            requires_audit=True
        )
        
        return await self.make_request(APIProvider.GITHUB, request, context)
    
    async def gcp_api_call(self, method: str, endpoint: str, data: Dict[str, Any] = None,
                         context: Optional[WorkflowContext] = None) -> APIResponse:
        """Make GCP API call"""
        
        request = APIRequest(
            method=method,
            endpoint=endpoint,
            json_data=data,
            priority=Priority.MEDIUM,
            requires_audit=True,
            sensitive_data=True
        )
        
        return await self.make_request(APIProvider.GCP, request, context)
    
    # Batch operations
    
    async def make_batch_requests(self, requests: List[tuple], 
                                context: Optional[WorkflowContext] = None,
                                max_concurrent: int = 10) -> List[APIResponse]:
        """
        Make multiple API requests concurrently
        
        Args:
            requests: List of (provider, request) tuples
            context: Workflow context
            max_concurrent: Maximum concurrent requests
            
        Returns:
            List of API responses in same order as requests
        """
        
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def make_single_request(provider_request_tuple):
            provider, request = provider_request_tuple
            async with semaphore:
                return await self.make_request(provider, request, context)
        
        tasks = [make_single_request(req) for req in requests]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Convert exceptions to error responses
        api_responses = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                provider, request = requests[i]
                error_response = APIResponse(
                    status_code=0,
                    headers={},
                    content={"error": str(result)},
                    request_id=f"batch_error_{i}",
                    response_time_ms=0,
                    timestamp=datetime.utcnow(),
                    is_success=False,
                    error_message=str(result)
                )
                api_responses.append(error_response)
            else:
                api_responses.append(result)
        
        return api_responses
    
    # Monitoring and statistics
    
    def get_api_statistics(self) -> Dict[str, Any]:
        """Get API usage statistics"""
        
        if not self._request_history:
            return {"message": "No request history available"}
        
        stats = {
            "total_requests": len(self._request_history),
            "by_provider": {},
            "by_status": {},
            "average_response_time": 0,
            "error_rate": 0
        }
        
        total_response_time = 0
        successful_requests = 0
        
        for record in self._request_history:
            provider = record.get("provider", "unknown")
            success = record.get("success", False)
            response_time = record.get("response_time_ms", 0)
            
            # By provider
            if provider not in stats["by_provider"]:
                stats["by_provider"][provider] = {"requests": 0, "success": 0}
            stats["by_provider"][provider]["requests"] += 1
            if success:
                stats["by_provider"][provider]["success"] += 1
            
            # By status
            status_key = "success" if success else "error"
            stats["by_status"][status_key] = stats["by_status"].get(status_key, 0) + 1
            
            # Response time
            total_response_time += response_time
            if success:
                successful_requests += 1
        
        if stats["total_requests"] > 0:
            stats["average_response_time"] = total_response_time / stats["total_requests"]
            stats["error_rate"] = (stats["total_requests"] - successful_requests) / stats["total_requests"]
        
        # Circuit breaker status
        stats["circuit_breakers"] = {}
        for provider, cb in self._circuit_breakers.items():
            stats["circuit_breakers"][provider.value] = {
                "state": cb.state,
                "failure_count": cb.failure_count,
                "allows_requests": cb.should_allow_request()
            }
        
        return stats
    
    def get_active_requests(self) -> Dict[str, Dict[str, Any]]:
        """Get currently active requests"""
        
        return {
            request_id: {
                "method": request.method,
                "endpoint": request.endpoint,
                "priority": request.priority.value,
                "started_at": "tracking_not_implemented"  # Could add timestamps
            }
            for request_id, request in self._active_requests.items()
        }
    
    def reset_circuit_breaker(self, provider: APIProvider) -> bool:
        """Reset circuit breaker for specific provider"""
        
        if provider in self._circuit_breakers:
            self._circuit_breakers[provider].record_success()
            self.logger.info(f"Circuit breaker reset for {provider.value}")
            return True
        
        return False
    
    async def health_check(self, provider: APIProvider) -> Dict[str, Any]:
        """Perform health check on API provider"""
        
        try:
            # Simple health check request
            request = APIRequest(
                method="GET",
                endpoint="/",  # Most APIs have a root endpoint
                timeout=10,
                retries=0
            )
            
            start_time = time.time()
            response = await self.make_request(provider, request)
            response_time = int((time.time() - start_time) * 1000)
            
            return {
                "provider": provider.value,
                "healthy": response.is_success,
                "response_time_ms": response_time,
                "status_code": response.status_code,
                "circuit_breaker_state": self._circuit_breakers[provider].state,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            return {
                "provider": provider.value,
                "healthy": False,
                "error": str(e),
                "circuit_breaker_state": self._circuit_breakers[provider].state,
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def close(self):
        """Close all HTTP sessions"""
        
        for session in self._sessions.values():
            if not session.closed:
                await session.close()
        
        self._sessions.clear()
        self.logger.info("All API sessions closed")
    
    def __del__(self):
        """Cleanup on deletion"""
        try:
            # Create a new event loop if none exists
            try:
                loop = asyncio.get_event_loop()
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
            
            # Close sessions if they exist
            if hasattr(self, '_sessions'):
                for session in self._sessions.values():
                    if not session.closed:
                        loop.run_until_complete(session.close())
        except:
            pass
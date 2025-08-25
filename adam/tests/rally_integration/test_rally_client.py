"""
Test ADAM Rally API Client

Tests for Rally API client functionality including async operations,
error handling, and Hartford compliance features
"""

import pytest
import asyncio
import aiohttp
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from datetime import datetime
import json

from app.rally_integration.rally_client import (
    ADAMRallyClient, RallyConfig, RallyRateLimiter
)
from app.rally_integration.rally_models import RallyEpic, RallyStory, RallyQueryFilter
from app.adam_core.models import ADAMError, ErrorCodes


class TestRallyConfig:
    """Test Rally configuration management"""
    
    def test_config_creation(self):
        """Test basic config creation"""
        config = RallyConfig(
            workspace_oid="12345",
            project_oid="67890",
            api_key="test_key",
            username="test_user"
        )
        
        assert config.workspace_oid == "12345"
        assert config.project_oid == "67890"
        assert config.api_key == "test_key"
        assert config.base_url.startswith("https://")
        assert config.audit_logging_enabled is True
    
    def test_config_validation_success(self):
        """Test successful config validation"""
        config = RallyConfig(
            workspace_oid="12345",
            project_oid="67890", 
            api_key="test_key",
            username="test_user"
        )
        
        errors = config.validate()
        assert len(errors) == 0
    
    def test_config_validation_failures(self):
        """Test config validation with missing fields"""
        config = RallyConfig()
        
        errors = config.validate()
        
        assert "Rally API key is required" in errors
        assert "Rally username is required" in errors
        assert "Rally workspace OID is required" in errors
        assert "Rally project OID is required" in errors
    
    @patch('app.rally_integration.rally_client.secretmanager.SecretManagerServiceClient')
    def test_config_from_secret_manager(self, mock_sm_client):
        """Test loading config from GCP Secret Manager"""
        # Mock Secret Manager responses
        mock_client = Mock()
        mock_sm_client.return_value = mock_client
        
        # Mock credentials response
        credentials_response = Mock()
        credentials_response.payload.data.decode.return_value = json.dumps({
            "api_key": "secret_key",
            "username": "secret_user"
        })
        
        # Mock config response  
        config_response = Mock()
        config_response.payload.data.decode.return_value = json.dumps({
            "workspace_oid": "workspace_123",
            "project_oid": "project_456"
        })
        
        mock_client.access_secret_version.side_effect = [
            credentials_response,
            config_response
        ]
        
        config = RallyConfig.from_secret_manager("test-project")
        
        assert config.api_key == "secret_key"
        assert config.username == "secret_user"
        assert config.workspace_oid == "workspace_123" 
        assert config.project_oid == "project_456"
    
    @patch('app.rally_integration.rally_client.secretmanager.SecretManagerServiceClient')
    def test_config_from_secret_manager_failure(self, mock_sm_client):
        """Test Secret Manager access failure"""
        mock_client = Mock()
        mock_sm_client.return_value = mock_client
        mock_client.access_secret_version.side_effect = Exception("Access denied")
        
        with pytest.raises(ADAMError) as exc_info:
            RallyConfig.from_secret_manager("test-project")
        
        assert exc_info.value.error_code == ErrorCodes.SECRETS_UNAVAILABLE
        assert "Cannot access Rally configuration" in exc_info.value.message


class TestRallyRateLimiter:
    """Test Rally API rate limiting"""
    
    @pytest.mark.asyncio
    async def test_rate_limiter_allow(self):
        """Test rate limiter allows requests under limit"""
        limiter = RallyRateLimiter(max_per_minute=10, max_per_hour=100)
        
        # Should allow request under limit
        allowed = await limiter.acquire()
        assert allowed is True
    
    @pytest.mark.asyncio 
    async def test_rate_limiter_minute_limit(self):
        """Test rate limiter blocks when minute limit exceeded"""
        limiter = RallyRateLimiter(max_per_minute=2, max_per_hour=100)
        
        # Use up the minute limit
        await limiter.acquire()
        await limiter.acquire()
        
        # Should block the third request
        blocked = await limiter.acquire()
        assert blocked is False
    
    @pytest.mark.asyncio
    async def test_rate_limiter_wait_if_needed(self):
        """Test rate limiter wait functionality"""
        limiter = RallyRateLimiter(max_per_minute=1, max_per_hour=100)
        
        # Use up the limit
        await limiter.acquire()
        
        # Mock sleep to avoid actual waiting
        with patch('asyncio.sleep', new_callable=AsyncMock) as mock_sleep:
            # This should wait
            await asyncio.wait_for(limiter.wait_if_needed(), timeout=1.0)
            mock_sleep.assert_called()


@pytest.mark.asyncio
class TestADAMRallyClient:
    """Test ADAM Rally API client"""
    
    @pytest.fixture
    def rally_config(self):
        """Test Rally configuration"""
        return RallyConfig(
            workspace_oid="12345",
            project_oid="67890",
            api_key="test_key",
            username="test_user"
        )
    
    @pytest.fixture
    def rally_client(self, rally_config):
        """Test Rally client"""
        return ADAMRallyClient(rally_config)
    
    async def test_client_session_management(self, rally_client):
        """Test async session management"""
        async with rally_client as client:
            assert client.session is not None
            assert isinstance(client.session, aiohttp.ClientSession)
        
        # Session should be closed after context
        assert client.session.closed
    
    async def test_create_work_item_success(self, rally_client):
        """Test successful work item creation"""
        # Mock the session and response
        mock_session = AsyncMock()
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.json.return_value = {
            "CreateResult": {
                "Object": {
                    "FormattedID": "US1234",
                    "ObjectID": "123456",
                    "_ref": "/hierarchicalrequirement/123456"
                }
            }
        }
        mock_session.post.return_value = mock_response
        
        rally_client.session = mock_session
        
        epic = RallyEpic(
            name="Test Epic",
            description="Test Description"
        )
        
        result = await rally_client.create_work_item("HierarchicalRequirement", epic)
        
        assert result["status"] == "success"
        assert result["formatted_id"] == "US1234"
        assert "rally1.rallydev.com" in result["url"]
    
    async def test_create_work_item_rally_error(self, rally_client):
        """Test work item creation with Rally validation errors"""
        mock_session = AsyncMock()
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.json.return_value = {
            "CreateResult": {
                "Errors": [
                    {"Message": "Name is required"},
                    {"Message": "Project is required"}
                ]
            }
        }
        mock_session.post.return_value = mock_response
        
        rally_client.session = mock_session
        
        epic = RallyEpic(name="Test Epic", description="Test")
        
        with pytest.raises(ADAMError) as exc_info:
            await rally_client.create_work_item("HierarchicalRequirement", epic)
        
        assert "Rally validation errors" in exc_info.value.message
        assert "Name is required" in exc_info.value.message
    
    async def test_create_work_item_http_error(self, rally_client):
        """Test work item creation with HTTP error"""
        mock_session = AsyncMock()
        mock_response = AsyncMock()
        mock_response.status = 401
        mock_response.text.return_value = "Unauthorized"
        mock_session.post.return_value = mock_response
        
        rally_client.session = mock_session
        
        epic = RallyEpic(name="Test Epic", description="Test")
        
        with pytest.raises(ADAMError) as exc_info:
            await rally_client.create_work_item("HierarchicalRequirement", epic)
        
        assert exc_info.value.error_code == ErrorCodes.RALLY_CONNECTION_FAILED
        assert "Rally API error 401" in exc_info.value.message
    
    async def test_create_work_item_network_error(self, rally_client):
        """Test work item creation with network error"""
        mock_session = AsyncMock()
        mock_session.post.side_effect = aiohttp.ClientError("Network error")
        
        rally_client.session = mock_session
        
        epic = RallyEpic(name="Test Epic", description="Test")
        
        with pytest.raises(ADAMError) as exc_info:
            await rally_client.create_work_item("HierarchicalRequirement", epic)
        
        assert exc_info.value.error_code == ErrorCodes.RALLY_CONNECTION_FAILED
        assert "Failed to connect to Rally API" in exc_info.value.message
    
    async def test_update_work_item_success(self, rally_client):
        """Test successful work item update"""
        mock_session = AsyncMock()
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.json.return_value = {
            "OperationResult": {
                "Object": {
                    "FormattedID": "US1234"
                }
            }
        }
        mock_session.post.return_value = mock_response
        
        rally_client.session = mock_session
        
        updates = {"ScheduleState": "In-Progress"}
        result = await rally_client.update_work_item(
            "/hierarchicalrequirement/123456",
            updates
        )
        
        assert result["status"] == "success"
        assert result["updates"] == updates
    
    async def test_query_work_items_success(self, rally_client):
        """Test successful work items query"""
        mock_session = AsyncMock()
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.json.return_value = {
            "QueryResult": {
                "Results": [
                    {
                        "FormattedID": "US1234",
                        "Name": "Test Story",
                        "_ref": "/hierarchicalrequirement/123456"
                    },
                    {
                        "FormattedID": "US1235", 
                        "Name": "Another Story",
                        "_ref": "/hierarchicalrequirement/123457"
                    }
                ]
            }
        }
        mock_session.get.return_value = mock_response
        
        rally_client.session = mock_session
        
        query_filter = RallyQueryFilter(workspace_ref="/workspace/12345")
        results = await rally_client.query_work_items(
            "HierarchicalRequirement",
            query_filter
        )
        
        assert len(results) == 2
        assert results[0]["FormattedID"] == "US1234"
        assert results[1]["Name"] == "Another Story"
    
    async def test_batch_create_work_items(self, rally_client):
        """Test batch work item creation"""
        # Mock successful individual creates
        with patch.object(rally_client, 'create_work_item', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = {
                "status": "success",
                "formatted_id": "US1234"
            }
            
            stories = [
                RallyStory(name="Story 1", description="First story"),
                RallyStory(name="Story 2", description="Second story")
            ]
            
            from app.rally_integration.rally_models import RallyBatchOperation
            batch_op = RallyBatchOperation(
                operation_type="create",
                work_items=stories
            )
            
            results = await rally_client.batch_create_work_items(batch_op)
            
            assert len(results) == 2
            assert all(result["status"] == "success" for result in results)
            assert mock_create.call_count == 2
    
    async def test_circuit_breaker_open(self, rally_client):
        """Test circuit breaker prevents requests when open"""
        # Force circuit breaker open
        circuit_breaker = rally_client.circuit_breakers["create"]
        circuit_breaker.state = "OPEN"
        circuit_breaker.failure_count = 10
        circuit_breaker.last_failure_time = datetime.utcnow()
        
        epic = RallyEpic(name="Test Epic", description="Test")
        
        with pytest.raises(ADAMError) as exc_info:
            await rally_client.create_work_item("HierarchicalRequirement", epic)
        
        assert "circuit breaker is open" in exc_info.value.message
    
    async def test_health_check_success(self, rally_client):
        """Test successful health check"""
        mock_session = AsyncMock()
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.json.return_value = {"QueryResult": {"Results": []}}
        mock_session.get.return_value = mock_response
        
        rally_client.session = mock_session
        
        health = await rally_client.health_check()
        
        assert health["status"] == "healthy"
        assert "response_time_ms" in health
    
    async def test_health_check_failure(self, rally_client):
        """Test health check failure"""
        mock_session = AsyncMock()
        mock_session.get.side_effect = aiohttp.ClientError("Connection failed")
        
        rally_client.session = mock_session
        
        health = await rally_client.health_check()
        
        assert health["status"] == "unhealthy"
        assert "error" in health
    
    async def test_retry_mechanism(self, rally_client):
        """Test request retry mechanism"""
        mock_session = AsyncMock()
        
        # First call fails, second succeeds
        mock_response_fail = AsyncMock()
        mock_response_fail.status = 500
        mock_response_fail.text.return_value = "Server Error"
        
        mock_response_success = AsyncMock()
        mock_response_success.status = 200
        mock_response_success.json.return_value = {
            "CreateResult": {
                "Object": {
                    "FormattedID": "US1234",
                    "ObjectID": "123456",
                    "_ref": "/hierarchicalrequirement/123456"
                }
            }
        }
        
        mock_session.post.side_effect = [mock_response_fail, mock_response_success]
        rally_client.session = mock_session
        
        # Mock sleep to speed up test
        with patch('asyncio.sleep', new_callable=AsyncMock):
            epic = RallyEpic(name="Test Epic", description="Test")
            result = await rally_client.create_work_item("HierarchicalRequirement", epic)
        
        assert result["status"] == "success"
        assert mock_session.post.call_count == 2
    
    def test_audit_logging_configuration(self, rally_client):
        """Test audit logging is properly configured"""
        assert rally_client.audit_logger is not None
        assert rally_client.config.audit_logging_enabled is True
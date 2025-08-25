# ADAM Rally Integration Module

Enterprise-grade Rally integration for ADAM Virtual Teammate System at Hartford Insurance.

## Overview

This module enables ADAM to automatically create and manage Rally artifacts for Hartford Insurance development projects. It provides comprehensive workflow automation for:

- **New Project Creation**: EPIC → Features → Stories → Tasks
- **Enhancement Projects**: Add new features to existing EPICs  
- **Status Management**: Update work item states as ADAM completes work
- **GitHub Integration**: Link pull requests to Rally stories

## Architecture

```
ADAM Core System
     ↓
Rally Integration Module
     ↓
┌─────────────────────┐
│   Rally Workflows   │  ← High-level workflow orchestration
├─────────────────────┤
│   Rally Client      │  ← Low-level API client with retry/rate limiting
├─────────────────────┤
│   Rally Models      │  ← Data structures and validation
└─────────────────────┘
     ↓
Hartford Rally Instance
```

## Key Features

### 🚀 Enterprise-Grade Client
- Async operations with connection pooling
- Automatic rate limiting and retry logic
- Circuit breaker pattern for fault tolerance
- Comprehensive audit logging for compliance

### 📋 Workflow Automation
- Complete project structure creation
- Enhancement of existing projects
- Batch operations for efficiency
- Hartford-specific templates and standards

### 🔒 Security & Compliance
- GCP Secret Manager integration
- No hardcoded credentials
- Complete audit trail
- Hartford security standards compliance

### ⚡ Performance Optimized
- Concurrent request processing
- Intelligent batching
- Connection pooling
- Rate limit compliance

## Usage Examples

### Create New Project Structure

```python
from app.rally_integration import get_adam_rally_integration

# Get configured Rally integration
rally = get_adam_rally_integration("hartford-adam-prod")

# Sample requirements from ADAM analysis
requirements = {
    "project_overview": {
        "name": "Customer Portal API Enhancement",
        "description": "New API endpoints for mobile app",
        "business_value": "Improve customer mobile experience"
    },
    "functional_requirements": [
        {
            "requirement": "Implement customer profile API",
            "category": "api_development",
            "description": "REST API for customer profile data",
            "acceptance_criteria": [
                "GET /api/customer/profile returns data",
                "PUT /api/customer/profile updates info"
            ],
            "story_points": 5
        }
    ]
}

# Create complete Rally structure
result = await rally.create_new_project_structure(requirements)

if result.status == "success":
    print(f"Created {result.data['project_summary']['total_stories']} stories")
    print(f"Epic URL: {result.data['rally_urls']['epic_url']}")
```

### Update Story Status

```python
# Update Rally story when ADAM completes work
result = await rally.update_story_status(
    story_id="US1234",
    new_status=RallyStatus.COMPLETED,
    completion_notes="Implementation completed by ADAM"
)
```

### Link GitHub PR

```python
# Link GitHub PR to Rally story
result = await rally.link_github_pr(
    story_id="US1234", 
    pr_url="https://github.com/hartford/repo/pull/42",
    pr_title="Implement customer profile API - US1234"
)
```

## Configuration

### Environment Setup

Set environment variables:

```bash
# Required
export ADAM_RALLY_ENVIRONMENT=production
export ADAM_GCP_PROJECT_ID=hartford-adam-prod

# Optional (loaded from Secret Manager if not provided)
export ADAM_RALLY_WORKSPACE_OID=12345
export ADAM_RALLY_PROJECT_OID=67890
export ADAM_RALLY_API_KEY=your_api_key
export ADAM_RALLY_USERNAME=your_username
```

### Secret Manager Setup

Store secrets in GCP Secret Manager:

1. **rally-api-credentials**:
   ```json
   {
     "api_key": "your_rally_api_key",
     "username": "your_rally_username"
   }
   ```

2. **rally-instance-config**:
   ```json
   {
     "workspace_oid": "12345",
     "project_oid": "67890"
   }
   ```

### Environment Configurations

#### Development
```python
from app.rally_integration.config import create_development_config

config = create_development_config()
# Uses mock values, no Secret Manager required
```

#### Production
```python
from app.rally_integration.config import RallyIntegrationConfig, RallyEnvironment

config = RallyIntegrationConfig.for_environment(RallyEnvironment.PRODUCTION)
# Uses GCP Secret Manager, full audit logging, security validation
```

## Data Models

### Work Item Hierarchy

```python
RallyEpic           # Project-level EPIC
├── RallyFeature    # Major functional areas
    ├── RallyStory  # Specific user requirements  
        └── RallyTask # Implementation steps
```

### Custom Hartford Fields

All ADAM-generated items include Hartford-specific fields:

- `c_ADAMGenerated`: Boolean flag for ADAM-created items
- `c_ADAMWorkflowID`: Links to ADAM workflow for traceability
- `c_ADAMVersion`: ADAM version that created the item
- `c_GitHubPRLink`: Associated GitHub PR URL
- `c_CodeReviewStatus`: Code review status

## Error Handling

The module provides comprehensive error handling:

```python
from app.adam_core.models import ADAMError

try:
    result = await rally.create_new_project_structure(requirements)
except ADAMError as e:
    print(f"Rally error: {e.message}")
    print(f"Error code: {e.error_code}")
    print(f"Recoverable: {e.recoverable}")
    print(f"Suggested actions: {e.suggested_actions}")
```

## Performance Characteristics

### Rate Limiting
- Respects Rally API limits (1000 req/min, 50K req/hour)
- Automatic backoff and retry
- Circuit breaker protection

### Concurrency
- Configurable concurrent request limit
- Async/await throughout
- Connection pooling

### Batch Processing
- Intelligent batching for bulk operations
- Configurable batch sizes
- Parallel processing within batches

## Testing

Run tests:

```bash
# Run all Rally integration tests
python -m pytest tests/rally_integration/

# Run specific test modules
python -m pytest tests/rally_integration/test_rally_models.py
python -m pytest tests/rally_integration/test_rally_client.py

# Run with coverage
python -m pytest tests/rally_integration/ --cov=app.rally_integration
```

## Monitoring & Observability

### Audit Logging

All operations are logged to GCP Cloud Logging:

```json
{
  "event": "rally_api_request",
  "request_id": "uuid-123",
  "method": "POST", 
  "endpoint": "/hierarchicalrequirement/create",
  "operation_type": "create",
  "user": "adam_service_account",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Metrics

Track key metrics:
- Items created/updated per workflow
- API call counts and latency
- Error rates and circuit breaker states
- Rate limit utilization

### Health Checks

```python
# Check Rally connection health
health = await rally_client.health_check()
print(f"Status: {health['status']}")
print(f"Response time: {health['response_time_ms']}ms")
```

## Hartford Integration Standards

### Naming Conventions
- EPICs: `[Hartford-ADAM] Project Name`
- Features: `Feature: Functional Area`
- Stories: `Story: Specific Requirement`
- Tasks: `Task: Implementation Step`

### Compliance Tags
All items automatically tagged with:
- `Hartford`
- `ADAM-Generated`
- `SOX-Compliant` 
- `Audit-Required`

### Security Classifications
Support for Hartford security levels:
- Public
- Internal
- Confidential
- Restricted

## Troubleshooting

### Common Issues

**1. Authentication Failures**
```
Error: Rally API error 401: Unauthorized
Solution: Verify API key and username in Secret Manager
```

**2. Rate Limiting**
```
Error: Rally rate limit exceeded
Solution: Requests are automatically retried with backoff
```

**3. Circuit Breaker Open**
```
Error: Rally create circuit breaker is open
Solution: Wait for circuit breaker reset (60 seconds default)
```

**4. Batch Validation Errors**
```
Error: Batch size cannot exceed 100 items
Solution: Split large batches into smaller chunks
```

### Debug Mode

Enable debug logging:

```python
import logging
logging.getLogger('adam.rally_integration').setLevel(logging.DEBUG)
logging.getLogger('adam.rally_client').setLevel(logging.DEBUG)
```

## Support

For issues with the Rally integration module:

1. Check logs in GCP Cloud Logging
2. Verify Rally API status
3. Validate configuration and secrets
4. Review circuit breaker and rate limit states

## Version History

- **v1.0.0**: Initial release with core functionality
  - New project creation
  - Enhancement workflows
  - Status management
  - GitHub integration
  - Hartford compliance features
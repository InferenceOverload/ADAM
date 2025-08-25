# ADAM Core Workflow Engine

**ADAM (AI Development Agent Manager)** is Hartford Insurance's virtual teammate system that automates complete software development workflows. The ADAM Core module is the central orchestration engine that coordinates all of ADAM's capabilities.

## 🏗️ Architecture Overview

ADAM Core consists of several integrated components that work together to provide enterprise-grade development workflow automation:

```
┌─────────────────────────────────────────────────────────────────┐
│                     ADAM Orchestrator                          │
│                  (Main Coordination Layer)                     │
└─────────────────────────────────────────────────────────────────┘
                              │
    ┌─────────────────────────┼─────────────────────────┐
    │                         │                         │
┌───▼───┐               ┌─────▼─────┐           ┌───────▼───────┐
│Workflow│               │Requirements│           │   Workflow    │
│Engine │               │ Analyzer   │           │ State Manager │
└───────┘               └───────────┘           └───────────────┘
    │                         │                         │
    ├─────────────────────────┼─────────────────────────┤
    │                         │                         │
┌───▼───┐               ┌─────▼─────┐           ┌───────▼───────┐
│Error  │               │   Audit   │           │   API         │
│Recovery│               │  Logger   │           │  Interface    │
└───────┘               └───────────┘           └───────────────┘
```

## 🧩 Core Components

### 1. ADAMOrchestrator
**Main coordination layer for all ADAM operations**
- Unified interface for workflow processing
- System health monitoring
- User workflow tracking
- Analytics and reporting
- Capability management

### 2. WorkflowEngine
**Central workflow orchestration engine**
- Executes complete development workflows
- Coordinates workflow phases
- Manages concurrent workflows
- Handles workflow state transitions
- Integrates with all ADAM modules

### 3. RequirementsAnalyzer
**Intelligent requirements analysis and project classification**
- Natural language processing of requirements
- Project type classification (NEW vs ENHANCEMENT)
- Complexity assessment
- Hartford compliance validation
- Business value assessment

### 4. WorkflowStateManager
**Comprehensive state management and recovery**
- Workflow checkpointing
- State persistence (Firestore/GCS)
- Recovery from failures
- Workflow history tracking
- Audit trail maintenance

### 5. ErrorRecoveryManager
**Intelligent error handling and resilience**
- Multiple recovery strategies
- Circuit breaker patterns
- Automatic retry mechanisms
- Rollback capabilities
- Manual intervention triggers

### 6. AuditLogger
**Hartford compliance audit logging**
- Complete audit trail
- SOX/PCI compliance
- BigQuery integration
- Long-term retention
- Security event tracking

### 7. APIInterface
**External system communication**
- Rally API integration
- GitHub API integration
- GCP services communication
- Rate limiting
- Circuit breaker protection

### 8. ConfigManager
**Configuration and secret management**
- Environment-specific configuration
- GCP Secret Manager integration
- Hartford security standards
- Runtime configuration updates

## 🔄 Workflow Types

ADAM supports different types of development workflows:

### NEW PROJECT Workflow
1. **Requirements Analysis** → Parse and validate requirements
2. **Project Classification** → Determine project characteristics
3. **Rally Setup** → Create EPIC/Features/Stories/Tasks
4. **Code Generation** → Generate production-ready code
5. **Testing** → Automated testing and validation
6. **PR Creation** → Create pull requests with documentation
7. **Completion** → Final validation and handoff

### ENHANCEMENT PROJECT Workflow
1. **Requirements Analysis** → Parse enhancement requirements
2. **Project Classification** → Assess enhancement scope
3. **GitHub Analysis** → Analyze existing codebase
4. **Rally Setup** → Update project structure
5. **Code Generation** → Generate enhancement code
6. **Testing** → Regression and integration testing
7. **PR Creation** → Create enhancement pull requests
8. **Completion** → Final validation and handoff

### BUG FIX Workflow
1. **Requirements Analysis** → Analyze bug report
2. **GitHub Analysis** → Identify affected code
3. **Code Generation** → Generate fix
4. **Testing** → Regression testing
5. **PR Creation** → Create fix pull request

## 🛡️ Hartford Insurance Integration

ADAM Core is specifically designed for Hartford Insurance requirements:

### Security & Compliance
- **SOX Compliance**: Complete audit trails, financial controls
- **PCI DSS**: Payment card data security standards
- **State Insurance Regulations**: Compliance with insurance regulations
- **Data Encryption**: All sensitive data encrypted at rest and in transit
- **Access Controls**: Role-based access with Hartford SSO integration

### Business Context
- **Department Integration**: Maps to Hartford organizational structure
- **Priority Levels**: Critical, High, Medium, Low priority handling
- **Security Classifications**: Public, Internal, Confidential, Restricted
- **Performance SLAs**: < 2 second response time, 99.9% availability

### Technology Stack
- **GCP Integration**: Native Google Cloud Platform deployment
- **Hartford APIs**: Integration with existing Hartford systems
- **Enterprise Patterns**: Circuit breakers, retry logic, graceful degradation

## 🚀 Usage Examples

### Basic Workflow Processing
```python
from adam_core import ADAMOrchestrator

# Initialize ADAM
adam = ADAMOrchestrator("hartford-gcp-project")

# Process development request
response = await adam.process_request(
    requirements="Create a new REST API for customer claims processing...",
    user_id="developer@hartford.com",
    priority=Priority.HIGH,
    security_level=SecurityLevel.INTERNAL,
    department="Claims Technology"
)

print(f"Workflow {response.workflow_id} status: {response.status}")
```

### Monitoring Workflows
```python
# Check workflow status
status = await adam.get_workflow_status(workflow_id, user_id)
print(f"Current phase: {status.current_phase}")
print(f"Progress: {status.progress_percentage}%")

# Get user's workflows
workflows = await adam.get_user_workflows(user_id)
for wf in workflows:
    print(f"{wf['workflow_id']}: {wf['status']}")
```

### System Health Monitoring
```python
# Get system status
system_status = await adam.get_system_status()
print(f"System health: {system_status.status}")
print(f"Active workflows: {system_status.active_workflows}")

# Get analytics
analytics = adam.get_analytics(days=30)
print(f"Success rate: {analytics['success_rate']:.1%}")
```

## 📊 Monitoring & Analytics

ADAM Core provides comprehensive monitoring:

### System Metrics
- Active workflow count
- Total requests processed
- Success/failure rates
- Average execution times
- Error counts and trends

### Performance Metrics
- API response times
- Workflow throughput
- Resource utilization
- Circuit breaker status

### Business Metrics
- Workflows by department
- Workflows by priority
- Workflow type distribution
- User activity patterns

## 🔧 Configuration

ADAM Core uses JSON configuration with environment overrides:

```json
{
  "mode": "production",
  "gcp_project_id": "hartford-adam-prod",
  "hartford_integration": {
    "rally_instance": "https://rally1.rallydev.com",
    "github_org": "hartford-insurance",
    "secret_manager_project": "hartford-adam-secrets"
  },
  "workflow_settings": {
    "max_concurrent_workflows": 10,
    "default_timeout_minutes": 180,
    "enable_rollback": true
  },
  "capabilities": {
    "rally_integration": true,
    "github_analysis": true,
    "code_generation": true,
    "deployment_support": false
  }
}
```

## 🏃‍♂️ Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**
   ```bash
   export GCP_PROJECT_ID=your-project-id
   export ADAM_MODE=development
   ```

3. **Run Demo**
   ```bash
   python -m adam_core.demo
   ```

## 🔐 Security Considerations

- All secrets stored in GCP Secret Manager
- Complete audit logging for compliance
- Encrypted communication with external APIs
- Role-based access controls
- Data classification and handling
- Security event monitoring

## 📈 Scalability

ADAM Core is designed for enterprise scale:

- **Concurrent Workflows**: Configurable concurrent workflow limits
- **State Management**: Distributed state storage
- **API Rate Limiting**: Intelligent rate limiting with backoff
- **Circuit Breakers**: Automatic failure detection and recovery
- **Horizontal Scaling**: Stateless design for multi-instance deployment

## 🤝 Contributing

ADAM Core follows Hartford's development standards:

1. All changes require security review
2. Comprehensive test coverage required
3. Audit logging for all operations
4. Documentation updates required
5. Performance impact assessment

## 📄 License

Copyright 2024 Hartford Insurance Company. All rights reserved.

---

**ADAM - Making Hartford's Development Teams More Productive Through Intelligent Automation**
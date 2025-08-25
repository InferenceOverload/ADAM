# Build ADAM Rally Integration Module

Use the rally-module-developer subagent to build ADAM's Rally integration capabilities.

## Command Usage
Build the complete Rally integration module for ADAM: $ARGUMENTS

## Execution Instructions

Use the rally-module-developer subagent to:

### 1. Create Module Structure
Build the complete `app/rally_integration/` module with:
- `rally_client.py` - Rally API client with Hartford authentication
- `rally_workflows.py` - EPIC/Feature/Story/Task creation workflows  
- `__init__.py` - Module interface and configuration

### 2. Implementation Requirements
- **Production-ready code** with comprehensive error handling
- **GCP Secret Manager integration** for secure credential management
- **Hartford Rally standards** including custom fields and naming conventions
- **Comprehensive test suite** with mocked Rally API responses
- **Audit logging** for compliance and debugging

### 3. Key Capabilities to Build
- Create complete Rally hierarchy (EPIC → Features → Stories → Tasks)
- Handle both NEW projects and ENHANCEMENT projects
- Update Rally story status when ADAM completes work
- Link GitHub PRs to Rally stories for traceability
- Support Hartford's Rally workspace and project structure

### 4. Integration Points
- Integrate with ADAM's core workflow engine
- Support CrewAI tool integration
- Enable configuration through `adam_config.json`
- Provide clear API for other ADAM modules

## Success Criteria
- [ ] Rally module creates EPICs, Features, Stories, Tasks successfully
- [ ] Secure credential management through GCP Secret Manager
- [ ] Comprehensive error handling and retry logic
- [ ] Full test coverage with mocked Rally API
- [ ] Hartford compliance and audit logging
- [ ] Integration with existing ADAM architecture

Execute this build systematically, ensuring production-ready code that meets Hartford Insurance enterprise standards.
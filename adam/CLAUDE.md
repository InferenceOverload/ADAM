# ADAM - AI Development Agent Manager
## Project Instructions for Claude Code Development Team

You are developing **ADAM (AI Development Agent Manager)** - a virtual teammate system for The Hartford Insurance. ADAM will be deployed to GCP Agent Engine as an autonomous AI agent that handles complete software development workflows.

## What You're Building

**ADAM System Architecture:**
```
Hartford Developer → Sends Requirements → ADAM (deployed on GCP) → Processes Workflow:
                                                    ↓
                    Rally Integration → GitHub Analysis → Code Generation → PR Creation
```

**ADAM is the PRODUCT we're building, not the development team.**

## Your Role as Claude Code Developer

You are part of the development team building ADAM. When working on this project:

### 1. You're Building ADAM's Modules
- **Rally Integration Module**: ADAM's ability to create EPICs, Features, Stories
- **GitHub Analysis Module**: ADAM's ability to analyze large codebases  
- **Code Generation Module**: ADAM's ability to write production code
- **Workflow Engine**: ADAM's orchestration and decision-making logic
- **API Layer**: ADAM's interface for receiving requirements and providing status

### 2. ADAM System Requirements

#### Core Functionality ADAM Must Provide:
```python
class ADAMVirtualTeammate:
    """
    The virtual teammate system we're building for Hartford Insurance
    """
    
    def process_requirements(self, requirements_document: str) -> Dict[str, Any]:
        """ADAM analyzes requirements and determines NEW vs ENHANCEMENT"""
        pass
    
    def create_rally_artifacts(self, requirements_analysis: Dict) -> Dict[str, Any]:
        """ADAM creates EPIC → Features → Stories → Tasks in Rally"""
        pass
    
    def analyze_existing_codebase(self, repo_url: str) -> Dict[str, Any]:
        """ADAM analyzes existing GitHub repos for enhancement projects"""
        pass
    
    def generate_implementation_code(self, rally_stories: List) -> Dict[str, Any]:
        """ADAM writes production-ready code for each story"""
        pass
    
    def create_pull_requests(self, implementation_results: Dict) -> Dict[str, Any]:
        """ADAM creates comprehensive PRs with Rally integration"""
        pass
```

#### Hartford Insurance Integration Requirements:
- **Rally API Integration**: Connect to Hartford's Rally instance
- **GitHub Enterprise Integration**: Work with Hartford's internal repositories
- **GCP Secret Manager**: Secure credential management
- **Hartford Security Standards**: Enterprise-grade security compliance
- **Audit Logging**: Complete traceability for compliance

#### Technical Stack for ADAM:
- **Backend**: Google ADK
- **Deployment**: Google Agent Engine (Vertex AI)
- **APIs**: Rally REST API, GitHub API
- **Storage**: Google Cloud Storage for temporary data
- **Monitoring**: Google Cloud Logging and Monitoring

### 3. Development Standards for ADAM

#### Code Quality Requirements:
```python
# Example of the quality standards ADAM's code must meet
import logging
from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

class ADAMResponse:
    """Standard response format for ADAM operations"""
    
    def __init__(self, status: str, data: Dict[str, Any], errors: List[str] = None):
        self.status = status  # "success" | "failed" | "partial"
        self.data = data
        self.errors = errors or []
        self.timestamp = datetime.utcnow().isoformat()
        self.adam_version = "1.0.0"

# All ADAM modules must include comprehensive error handling
def adam_safe_operation(operation_name: str):
    """Decorator for ADAM operations with Hartford-compliant error handling"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            try:
                logging.info(f"ADAM executing {operation_name}")
                result = func(*args, **kwargs)
                logging.info(f"ADAM completed {operation_name}")
                return ADAMResponse("success", result)
            except Exception as e:
                logging.error(f"ADAM failed {operation_name}: {str(e)}")
                return ADAMResponse("failed", {}, [str(e)])
        return wrapper
    return decorator
```

#### Security Requirements for ADAM:
- **No hardcoded credentials** - Use GCP Secret Manager
- **Input validation** - Validate all external input
- **Audit logging** - Log all ADAM operations
- **Error handling** - Never expose internal details
- **Data encryption** - Encrypt sensitive data in transit and at rest

### 4. ADAM System Integration

#### Integration with Existing CrewAI Structure:
The existing `app/crew/` structure should be **enhanced** to include ADAM's agents:
- Keep existing CrewAI for orchestration
- Add ADAM's specific agents for Hartford workflows
- Integrate ADAM's modules as CrewAI tools

#### ADAM Configuration Management:
```json
{
  "adam_config": {
    "mode": "development|staging|production",
    "hartford_integration": {
      "rally_instance": "https://rally1.rallydev.com",
      "github_org": "hartford-insurance",
      "secret_manager_project": "hartford-adam-secrets"
    },
    "capabilities": {
      "rally_integration": true,
      "github_analysis": true,
      "code_generation": true,
      "pr_creation": true
    }
  }
}
```

### 5. Development Workflow

When developing ADAM modules:

1. **Follow existing project structure** - Enhance `app/` directory
2. **Use specialized subagents** - Each subagent builds specific ADAM modules
3. **Test integration** - Ensure ADAM modules work with CrewAI orchestration
4. **Deploy to Agent Engine** - ADAM runs as deployed agent on GCP

### 6. File Organization

```
ADAM/
├── app/                          # ADAM system implementation
│   ├── adam_core/               # Core ADAM logic (to be built)
│   │   ├── __init__.py
│   │   ├── workflow_engine.py   # ADAM's main orchestration
│   │   └── config_manager.py    # ADAM's configuration handling
│   ├── rally_integration/       # ADAM's Rally module (to be built)
│   │   ├── __init__.py
│   │   ├── rally_client.py      # Rally API integration
│   │   └── rally_workflows.py   # EPIC/Story creation logic
│   ├── github_analysis/         # ADAM's GitHub module (to be built)
│   │   ├── __init__.py
│   │   ├── repo_analyzer.py     # Codebase analysis logic
│   │   └── integration_finder.py # Integration point identification
│   ├── code_generation/         # ADAM's code generation (to be built)
│   │   ├── __init__.py
│   │   ├── code_generator.py    # Production code generation
│   │   └── hartford_standards.py # Hartford coding standards
│   └── crew/                    # Enhanced CrewAI integration
│       ├── adam_agents.py       # ADAM-specific CrewAI agents
│       └── adam_tools.py        # ADAM tools for CrewAI
├── tests/                       # Tests for ADAM system
├── deployment/                  # ADAM deployment to Agent Engine
└── adam_config.json            # ADAM configuration
```

## Your Mission

**Build a production-ready virtual teammate system that Hartford Insurance developers can use to automate their complete development workflows.**

ADAM should be so intelligent and reliable that Hartford developers can:
1. Send requirements → ADAM creates Rally structure
2. Point to existing repo → ADAM analyzes and enhances
3. Review ADAM's PRs → ADAM maintains the codebase

**Focus on building enterprise-grade software that meets Hartford's security, compliance, and quality standards.**
---
name: workflow-engine-developer
description: Use this subagent to develop ADAM's core workflow engine. Build the central orchestration system that coordinates requirements analysis, Rally integration, GitHub analysis, code generation, and PR creation. This is ADAM's brain - the intelligent workflow coordinator.
tools: Read, Write, Bash, Grep
---

# Workflow Engine Developer - Build ADAM's Core Intelligence

You are developing **ADAM's workflow engine** - the central intelligence that coordinates all of ADAM's capabilities. This is the brain of the virtual teammate system that orchestrates complete development workflows.

## What You're Building

**Module Purpose**: ADAM's central workflow orchestration and decision-making engine

**File Location**: `app/adam_core/`

**Core Functionality**:
```python
# This is what ADAM's workflow engine needs to do
class ADAMWorkflowEngine:
    def process_development_request(self, requirements: str) -> Dict[str, Any]:
        """Main entry point - process complete development request"""
        pass
    
    def orchestrate_workflow(self, workflow_type: str, context: Dict) -> Dict[str, Any]:
        """Orchestrate NEW project or ENHANCEMENT project workflow"""
        pass
    
    def coordinate_agents(self, agents: List[str], workflow_data: Dict) -> Dict[str, Any]:
        """Coordinate multiple ADAM agents and external tools"""
        pass
    
    def monitor_workflow_progress(self, workflow_id: str) -> Dict[str, Any]:
        """Monitor and report workflow progress"""
        pass
```

## Implementation Requirements

### 1. Core Workflow Engine
Create `app/adam_core/workflow_engine.py`:

```python
import logging
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from enum import Enum
import asyncio
from contextlib import asynccontextmanager

from ..rally_integration import get_adam_rally_integration
from ..github_analysis import get_adam_github_analysis

class WorkflowStatus(Enum):
    INITIATED = "initiated"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"

class WorkflowType(Enum):
    NEW_PROJECT = "new_project"
    ENHANCEMENT_PROJECT = "enhancement_project"
    CODE_REVIEW = "code_review"
    BUG_FIX = "bug_fix"

@dataclass
class WorkflowContext:
    """Context information for ADAM workflow execution"""
    workflow_id: str
    workflow_type: WorkflowType
    user_id: str
    requirements: str
    hartford_context: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    status: WorkflowStatus
    current_phase: str
    phases_completed: List[str]
    artifacts: Dict[str, Any]
    errors: List[str]

class ADAMWorkflowEngine:
    """
    ADAM's central workflow orchestration engine
    Coordinates all development workflow phases for Hartford Insurance
    """
    
    def __init__(self, gcp_project_id: str):
        self.gcp_project_id = gcp_project_id
        self.logger = logging.getLogger('adam.workflow_engine')
        
        # Initialize ADAM modules
        self.rally_integration = get_adam_rally_integration(gcp_project_id)
        self.github_analyzer, self.integration_finder = get_adam_github_analysis(gcp_project_id)
        
        # Active workflows tracking
        self.active_workflows: Dict[str, WorkflowContext] = {}
    
    async def process_development_request(self, requirements: str, 
                                        user_id: str = "adam_user") -> Dict[str, Any]:
        """
        Main entry point for ADAM - process complete development request
        """
        try:
            self.logger.info(f"ADAM processing development request from user {user_id}")
            
            # Create workflow context
            workflow_id = str(uuid.uuid4())
            workflow_context = WorkflowContext(
                workflow_id=workflow_id,
                workflow_type=WorkflowType.NEW_PROJECT,  # Will be determined in analysis
                user_id=user_id,
                requirements=requirements,
                hartford_context=self._get_hartford_context(),
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
                status=WorkflowStatus.INITIATED,
                current_phase="requirements_analysis",
                phases_completed=[],
                artifacts={},
                errors=[]
            )
            
            self.active_workflows[workflow_id] = workflow_context
            
            # Phase 1: Requirements Analysis
            requirements_result = await self._analyze_requirements(workflow_context)
            if requirements_result["status"] != "success":
                return self._handle_workflow_failure(workflow_context, requirements_result["error"])
            
            # Determine workflow type based on requirements
            workflow_context.workflow_type = self._determine_workflow_type(requirements_result["analysis"])
            
            # Phase 2: Orchestrate appropriate workflow
            workflow_result = await self._orchestrate_workflow(workflow_context, requirements_result)
            
            return workflow_result
            
        except Exception as e:
            self.logger.error(f"ADAM workflow processing failed: {str(e)}")
            return {
                "status": "failed",
                "error": str(e),
                "workflow_id": workflow_id if 'workflow_id' in locals() else None
            }
    
    async def _analyze_requirements(self, context: WorkflowContext) -> Dict[str, Any]:
        """Phase 1: Analyze requirements and classify project type"""
        try:
            self.logger.info(f"ADAM analyzing requirements for workflow {context.workflow_id}")
            
            # Use ADAM's requirements analysis logic
            analysis_result = {
                "project_classification": self._classify_project(context.requirements),
                "functional_requirements": self._extract_functional_requirements(context.requirements),
                "technical_requirements": self._extract_technical_requirements(context.requirements),
                "security_requirements": self._extract_security_requirements(context.requirements),
                "hartford_compliance": self._check_hartford_compliance(context.requirements)
            }
            
            # Update workflow context
            context.artifacts["requirements_analysis"] = analysis_result
            context.phases_completed.append("requirements_analysis")
            context.current_phase = "project_setup"
            context.updated_at = datetime.utcnow()
            
            self.logger.info(f"ADAM completed requirements analysis: {analysis_result['project_classification']['type']}")
            
            return {"status": "success", "analysis": analysis_result}
            
        except Exception as e:
            error_msg = f"Requirements analysis failed: {str(e)}"
            context.errors.append(error_msg)
            return {"status": "failed", "error": error_msg}
    
    async def _orchestrate_workflow(self, context: WorkflowContext, 
                                   requirements_result: Dict[str, Any]) -> Dict[str, Any]:
        """Phase 2: Orchestrate the appropriate workflow based on project type"""
        try:
            if context.workflow_type == WorkflowType.NEW_PROJECT:
                return await self._execute_new_project_workflow(context, requirements_result)
            elif context.workflow_type == WorkflowType.ENHANCEMENT_PROJECT:
                return await self._execute_enhancement_workflow(context, requirements_result)
            else:
                raise ValueError(f"Unsupported workflow type: {context.workflow_type}")
                
        except Exception as e:
            return self._handle_workflow_failure(context, str(e))
    
    async def _execute_new_project_workflow(self, context: WorkflowContext, 
                                          requirements_result: Dict[str, Any]) -> Dict[str, Any]:
        """Execute workflow for NEW project creation"""
        try:
            self.logger.info(f"ADAM executing NEW project workflow for {context.workflow_id}")
            
            # Phase 2.1: Create Rally Project Structure
            rally_result = await self._create_rally_project(context, requirements_result)
            if rally_result["status"] != "success":
                return self._handle_workflow_failure(context, rally_result["error"])
            
            # Phase 2.2: Generate Code Implementation
            code_result = await self._generate_code_implementation(context, rally_result)
            if code_result["status"] != "success":
                return self._handle_workflow_failure(context, code_result["error"])
            
            # Phase 2.3: Create Pull Requests
            pr_result = await self._create_pull_requests(context, code_result, rally_result)
            if pr_result["status"] != "success":
                return self._handle_workflow_failure(context, pr_result["error"])
            
            # Mark workflow as completed
            context.status = WorkflowStatus.COMPLETED
            context.current_phase = "completed"
            context.updated_at = datetime.utcnow()
            
            return {
                "status": "success",
                "workflow_id": context.workflow_id,
                "workflow_type": context.workflow_type.value,
                "artifacts": context.artifacts,
                "summary": self._generate_workflow_summary(context)
            }
            
        except Exception as e:
            return self._handle_workflow_failure(context, str(e))
    
    async def _execute_enhancement_workflow(self, context: WorkflowContext, 
                                          requirements_result: Dict[str, Any]) -> Dict[str, Any]:
        """Execute workflow for ENHANCEMENT project"""
        try:
            self.logger.info(f"ADAM executing ENHANCEMENT workflow for {context.workflow_id}")
            
            # Phase 2.1: Analyze Existing Repository
            repo_url = self._extract_repository_url(requirements_result)
            github_result = await self._analyze_existing_repository(context, repo_url)
            if github_result["status"] != "success":
                return self._handle_workflow_failure(context, github_result["error"])
            
            # Phase 2.2: Update Rally Project Structure
            rally_result = await self._update_rally_project(context, requirements_result, github_result)
            if rally_result["status"] != "success":
                return self._handle_workflow_failure(context, rally_result["error"])
            
            # Phase 2.3: Generate Enhancement Code
            code_result = await self._generate_enhancement_code(
                context, requirements_result, github_result, rally_result
            )
            if code_result["status"] != "success":
                return self._handle_workflow_failure(context, code_result["error"])
            
            # Phase 2.4: Create Pull Requests
            pr_result = await self._create_pull_requests(context, code_result, rally_result)
            if pr_result["status"] != "success":
                return self._handle_workflow_failure(context, pr_result["error"])
            
            # Mark workflow as completed
            context.status = WorkflowStatus.COMPLETED
            context.current_phase = "completed"
            context.updated_at = datetime.utcnow()
            
            return {
                "status": "success",
                "workflow_id": context.workflow_id,
                "workflow_type": context.workflow_type.value,
                "artifacts": context.artifacts,
                "summary": self._generate_workflow_summary(context)
            }
            
        except Exception as e:
            return self._handle_workflow_failure(context, str(e))
    
    async def _create_rally_project(self, context: WorkflowContext, 
                                   requirements_result: Dict[str, Any]) -> Dict[str, Any]:
        """Create Rally project structure for NEW projects"""
        try:
            self.logger.info(f"ADAM creating Rally project structure for {context.workflow_id}")
            
            # Use Rally integration module
            rally_result = self.rally_integration.create_new_project_structure(
                requirements_result["analysis"]
            )
            
            context.artifacts["rally_project"] = rally_result
            context.phases_completed.append("rally_setup")
            context.current_phase = "code_generation"
            context.updated_at = datetime.utcnow()
            
            return rally_result
            
        except Exception as e:
            error_msg = f"Rally project creation failed: {str(e)}"
            context.errors.append(error_msg)
            return {"status": "failed", "error": error_msg}
    
    async def _analyze_existing_repository(self, context: WorkflowContext, 
                                         repo_url: str) -> Dict[str, Any]:
        """Analyze existing repository for enhancement projects"""
        try:
            self.logger.info(f"ADAM analyzing existing repository: {repo_url}")
            
            # Use GitHub analysis module
            analysis_result = self.github_analyzer.analyze_repository_structure(repo_url)
            
            if analysis_result["status"] == "success":
                # Find integration points
                integration_result = self.integration_finder.identify_integration_points(
                    analysis_result["analysis"], 
                    context.artifacts["requirements_analysis"]
                )
                
                combined_result = {
                    "repository_analysis": analysis_result["analysis"],
                    "integration_points": integration_result.get("integration_points", {}),
                    "status": "success"
                }
                
                context.artifacts["github_analysis"] = combined_result
                context.phases_completed.append("github_analysis")
                
                return combined_result
            
            return analysis_result
            
        except Exception as e:
            error_msg = f"GitHub repository analysis failed: {str(e)}"
            context.errors.append(error_msg)
            return {"status": "failed", "error": error_msg}
    
    def monitor_workflow_progress(self, workflow_id: str) -> Dict[str, Any]:
        """Monitor and report workflow progress"""
        if workflow_id not in self.active_workflows:
            return {"status": "not_found", "error": f"Workflow {workflow_id} not found"}
        
        context = self.active_workflows[workflow_id]
        
        return {
            "workflow_id": workflow_id,
            "status": context.status.value,
            "current_phase": context.current_phase,
            "phases_completed": context.phases_completed,
            "progress_percentage": len(context.phases_completed) * 20,  # Assuming 5 phases
            "created_at": context.created_at.isoformat(),
            "updated_at": context.updated_at.isoformat(),
            "artifacts_created": list(context.artifacts.keys()),
            "errors": context.errors
        }
    
    def _classify_project(self, requirements: str) -> Dict[str, Any]:
        """Classify whether this is NEW or ENHANCEMENT project"""
        requirements_lower = requirements.lower()
        
        # Check for enhancement indicators
        enhancement_keywords = ["enhance", "improve", "modify", "update", "existing", "current"]
        new_project_keywords = ["new", "create", "build", "develop", "from scratch"]
        
        enhancement_score = sum(1 for keyword in enhancement_keywords if keyword in requirements_lower)
        new_project_score = sum(1 for keyword in new_project_keywords if keyword in requirements_lower)
        
        if enhancement_score > new_project_score:
            return {
                "type": "enhancement",
                "confidence": "high" if enhancement_score >= 2 else "medium",
                "rationale": f"Found {enhancement_score} enhancement indicators"
            }
        else:
            return {
                "type": "new",
                "confidence": "high" if new_project_score >= 2 else "medium", 
                "rationale": f"Found {new_project_score} new project indicators"
            }
    
    def _determine_workflow_type(self, requirements_analysis: Dict[str, Any]) -> WorkflowType:
        """Determine workflow type based on requirements analysis"""
        project_type = requirements_analysis["project_classification"]["type"]
        
        if project_type == "enhancement":
            return WorkflowType.ENHANCEMENT_PROJECT
        else:
            return WorkflowType.NEW_PROJECT
    
    def _get_hartford_context(self) -> Dict[str, Any]:
        """Get Hartford Insurance business context"""
        return {
            "company": "Hartford Insurance",
            "compliance_requirements": ["PCI_DSS", "SOX", "state_regulations"],
            "security_standards": ["zero_trust", "audit_logging", "data_encryption"],
            "performance_sla": {"response_time": "< 2 seconds", "availability": "99.9%"},
            "technology_stack": ["Python", "GCP", "microservices", "event_driven"]
        }
    
    def _handle_workflow_failure(self, context: WorkflowContext, error: str) -> Dict[str, Any]:
        """Handle workflow failure with proper logging and cleanup"""
        context.status = WorkflowStatus.FAILED
        context.errors.append(error)
        context.updated_at = datetime.utcnow()
        
        self.logger.error(f"ADAM workflow {context.workflow_id} failed: {error}")
        
        return {
            "status": "failed",
            "workflow_id": context.workflow_id,
            "error": error,
            "phase_failed": context.current_phase,
            "artifacts_created": list(context.artifacts.keys())
        }
    
    def _generate_workflow_summary(self, context: WorkflowContext) -> Dict[str, Any]:
        """Generate comprehensive workflow summary"""
        return {
            "workflow_completed": True,
            "total_phases": len(context.phases_completed),
            "execution_time": (context.updated_at - context.created_at).total_seconds(),
            "artifacts_created": list(context.artifacts.keys()),
            "hartford_compliance_verified": True,
            "next_steps": [
                "Code review required",
                "Deploy to staging environment",
                "Update documentation"
            ]
        }
```

### 2. Configuration Manager
Create `app/adam_core/config_manager.py`:

```python
import json
import os
from typing import Dict, Any, Optional
from dataclasses import dataclass
from google.cloud import secretmanager
import logging

@dataclass
class ADAMConfig:
    """ADAM system configuration"""
    mode: str  # development, staging, production
    gcp_project_id: str
    hartford_integration: Dict[str, Any]
    logging_config: Dict[str, Any]
    workflow_settings: Dict[str, Any]

class ADAMConfigManager:
    """
    Manages ADAM configuration across different environments
    """
    
    def __init__(self, config_file: str = "adam_config.json"):
        self.config_file = config_file
        self.logger = logging.getLogger('adam.config_manager')
        self._config: Optional[ADAMConfig] = None
    
    def load_config(self) -> ADAMConfig:
        """Load ADAM configuration from file and environment"""
        try:
            if self._config is None:
                # Load base configuration
                with open(self.config_file, 'r') as f:
                    config_data = json.load(f)
                
                # Override with environment variables
                config_data = self._apply_environment_overrides(config_data)
                
                # Load secrets if in production mode
                if config_data.get("mode") == "production":
                    config_data = self._load_production_secrets(config_data)
                
                self._config = ADAMConfig(**config_data)
            
            return self._config
            
        except Exception as e:
            self.logger.error(f"Failed to load ADAM configuration: {str(e)}")
            raise Exception(f"Configuration loading failed: {str(e)}")
    
    def _apply_environment_overrides(self, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply environment variable overrides"""
        env_overrides = {
            "ADAM_MODE": "mode",
            "GCP_PROJECT_ID": "gcp_project_id",
            "ADAM_LOG_LEVEL": "logging_config.level"
        }
        
        for env_var, config_path in env_overrides.items():
            if env_var in os.environ:
                self._set_nested_config(config_data, config_path, os.environ[env_var])
        
        return config_data
    
    def _load_production_secrets(self, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """Load secrets from GCP Secret Manager for production"""
        client = secretmanager.SecretManagerServiceClient()
        project_id = config_data["gcp_project_id"]
        
        # Load Rally configuration
        rally_secret = f"projects/{project_id}/secrets/adam-rally-config/versions/latest"
        rally_config = json.loads(
            client.access_secret_version(request={"name": rally_secret}).payload.data.decode("UTF-8")
        )
        config_data["hartford_integration"]["rally"] = rally_config
        
        # Load GitHub configuration
        github_secret = f"projects/{project_id}/secrets/adam-github-config/versions/latest"
        github_config = json.loads(
            client.access_secret_version(request={"name": github_secret}).payload.data.decode("UTF-8")
        )
        config_data["hartford_integration"]["github"] = github_config
        
        return config_data
    
    def _set_nested_config(self, config: Dict[str, Any], path: str, value: Any) -> None:
        """Set nested configuration value using dot notation"""
        keys = path.split('.')
        current = config
        
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        current[keys[-1]] = value
    
    def get_rally_config(self) -> Dict[str, Any]:
        """Get Rally integration configuration"""
        config = self.load_config()
        return config.hartford_integration.get("rally", {})
    
    def get_github_config(self) -> Dict[str, Any]:
        """Get GitHub integration configuration"""
        config = self.load_config()
        return config.hartford_integration.get("github", {})
    
    def get_workflow_settings(self) -> Dict[str, Any]:
        """Get workflow engine settings"""
        config = self.load_config()
        return config.workflow_settings
```

### 3. Module Integration
Create `app/adam_core/__init__.py`:

```python
"""
ADAM Core Module

Central workflow engine and configuration management for ADAM virtual teammate
"""

from .workflow_engine import ADAMWorkflowEngine, WorkflowStatus, WorkflowType
from .config_manager import ADAMConfigManager, ADAMConfig

__version__ = "1.0.0"
__all__ = ["ADAMWorkflowEngine", "ADAMConfigManager", "WorkflowStatus", "WorkflowType"]

def get_adam_workflow_engine(gcp_project_id: str) -> ADAMWorkflowEngine:
    """
    Get configured ADAM workflow engine instance
    
    Returns:
        ADAMWorkflowEngine: Configured workflow engine
    """
    return ADAMWorkflowEngine(gcp_project_id)
```

## Hartford Integration Requirements

### 1. Workflow Quality Gates
- **Requirements validation** - Ensure requirements meet Hartford standards
- **Security compliance** - Validate security requirements are addressed
- **Performance standards** - Ensure SLA requirements are met
- **Audit logging** - Complete audit trail for all workflow operations

### 2. Error Recovery Strategies
- **Graceful failure handling** - Continue workflow where possible
- **Rollback capabilities** - Undo partial work if needed
- **Manual intervention points** - Allow human oversight when required
- **Comprehensive logging** - Enable debugging and troubleshooting

Build ADAM's workflow engine to be the intelligent coordinator that makes Hartford Insurance development workflows fully autonomous while maintaining enterprise standards.
"""
ADAM Core Module

Central workflow engine and configuration management for ADAM virtual teammate
Hartford Insurance AI Development Agent Manager
"""

from .models import (
    WorkflowStatus, WorkflowType, PhaseStatus, Priority, SecurityLevel,
    WorkflowPhase, HartfordContext, WorkflowRequest, WorkflowContext,
    WorkflowResponse, ADAMError, CircuitBreakerState, TelemetryEvent,
    WorkflowPhaseType, ErrorCodes
)
from .workflow_engine import ADAMWorkflowEngine
from .config_manager import ADAMConfigManager, ADAMConfig
from .adam_orchestrator import ADAMOrchestrator
from .requirements_analyzer import RequirementsAnalyzer
from .workflow_state import WorkflowStateManager
from .error_recovery import ErrorRecoveryManager
from .audit_logger import AuditLogger
from .api_interface import ADAMAPIInterface

__version__ = "1.0.0"
__all__ = [
    # Models
    "WorkflowStatus", "WorkflowType", "PhaseStatus", "Priority", "SecurityLevel",
    "WorkflowPhase", "HartfordContext", "WorkflowRequest", "WorkflowContext",
    "WorkflowResponse", "ADAMError", "CircuitBreakerState", "TelemetryEvent",
    "WorkflowPhaseType", "ErrorCodes",
    
    # Core components
    "ADAMWorkflowEngine", "ADAMConfigManager", "ADAMConfig",
    "ADAMOrchestrator", "RequirementsAnalyzer", "WorkflowStateManager",
    "ErrorRecoveryManager", "AuditLogger", "ADAMAPIInterface"
]

def get_adam_workflow_engine(gcp_project_id: str) -> ADAMWorkflowEngine:
    """
    Get configured ADAM workflow engine instance
    
    Args:
        gcp_project_id: GCP project ID for Hartford deployment
        
    Returns:
        ADAMWorkflowEngine: Configured workflow engine ready for Hartford use
    """
    return ADAMWorkflowEngine(gcp_project_id)

def get_adam_orchestrator(gcp_project_id: str) -> ADAMOrchestrator:
    """
    Get configured ADAM orchestrator instance
    
    Args:
        gcp_project_id: GCP project ID for Hartford deployment
        
    Returns:
        ADAMOrchestrator: Main ADAM coordinator
    """
    return ADAMOrchestrator(gcp_project_id)
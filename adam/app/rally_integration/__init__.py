"""
ADAM Rally Integration Module

This module enables ADAM (AI Development Agent Manager) to interact with
Hartford Insurance's Rally instance for project management automation.

Key Features:
- Enterprise-grade Rally API client with connection pooling
- Automated EPIC → Features → Stories → Tasks creation
- Rally workflow management for Hartford Insurance
- Comprehensive audit logging and error handling
- Async operations for performance optimization
- Security compliance with Hartford standards

Version: 1.0.0
"""

from .rally_client import ADAMRallyClient, RallyConfig
from .rally_workflows import ADAMRallyWorkflows  
from .rally_models import (
    RallyEpic, 
    RallyFeature, 
    RallyStory, 
    RallyTask,
    RallyWorkItem,
    RallyStatus,
    RallyPriority,
    RallyState
)

__version__ = "1.0.0"
__author__ = "Hartford Insurance ADAM Development Team"

__all__ = [
    "ADAMRallyClient",
    "RallyConfig", 
    "ADAMRallyWorkflows",
    "RallyEpic",
    "RallyFeature", 
    "RallyStory",
    "RallyTask",
    "RallyWorkItem",
    "RallyStatus",
    "RallyPriority", 
    "RallyState"
]


def get_adam_rally_integration(gcp_project_id: str) -> ADAMRallyWorkflows:
    """
    Get configured ADAM Rally integration instance for Hartford Insurance
    
    This is the main entry point for ADAM's Rally integration capabilities.
    Automatically configures the client using GCP Secret Manager for 
    secure credential management.
    
    Args:
        gcp_project_id: GCP project ID for Secret Manager access
        
    Returns:
        ADAMRallyWorkflows: Configured Rally workflows instance
        
    Raises:
        ADAMConfigurationError: If configuration cannot be loaded
        ADAMSecurityError: If credentials cannot be accessed
        
    Example:
        >>> rally_integration = get_adam_rally_integration("hartford-adam-prod")
        >>> result = await rally_integration.create_new_project_structure(requirements)
    """
    try:
        config = RallyConfig.from_secret_manager(gcp_project_id)
        return ADAMRallyWorkflows(config)
    except Exception as e:
        from ..adam_core.models import ADAMError, ErrorCodes
        error = ADAMError(
            error_type="ConfigurationError",
            error_code=ErrorCodes.CONFIG_INVALID,
            message=f"Failed to initialize ADAM Rally integration: {str(e)}",
            recoverable=False,
            suggested_actions=[
                "Verify GCP project ID is correct",
                "Check Secret Manager permissions", 
                "Validate Rally configuration secrets exist"
            ]
        )
        raise RuntimeError(f"ADAM Rally Integration Error: {error.message}")
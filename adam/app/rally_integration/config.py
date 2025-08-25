"""
ADAM Rally Integration Configuration

Configuration management for Hartford Insurance Rally integration
"""

import os
from dataclasses import dataclass
from typing import Dict, Any, Optional
from enum import Enum


class RallyEnvironment(Enum):
    """Rally environment types for Hartford"""
    DEVELOPMENT = "development"
    STAGING = "staging" 
    PRODUCTION = "production"


@dataclass
class HartfordRallySettings:
    """Hartford-specific Rally configuration settings"""
    
    # Hartford organizational settings
    organization_prefix: str = "Hartford-ADAM"
    default_investment_category: str = "Development"
    compliance_tags: list = None
    
    # Hartford project categorization
    project_categories: Dict[str, str] = None
    
    # Hartford workflow states mapping
    workflow_state_mapping: Dict[str, str] = None
    
    # Hartford security requirements
    security_classifications: list = None
    
    def __post_init__(self):
        """Initialize default Hartford settings"""
        if self.compliance_tags is None:
            self.compliance_tags = [
                "Hartford",
                "ADAM-Generated", 
                "SOX-Compliant",
                "Audit-Required"
            ]
        
        if self.project_categories is None:
            self.project_categories = {
                "api_development": "API Development",
                "ui_enhancement": "UI Enhancement", 
                "database_migration": "Database Migration",
                "security_enhancement": "Security Enhancement",
                "performance_optimization": "Performance Optimization",
                "integration_project": "Integration Project",
                "compliance_update": "Compliance Update"
            }
        
        if self.workflow_state_mapping is None:
            self.workflow_state_mapping = {
                "new": "Defined",
                "in_development": "In-Progress",
                "code_review": "Code Review",
                "testing": "Testing", 
                "uat": "User Acceptance Testing",
                "ready_for_deployment": "Deployment Ready",
                "completed": "Completed",
                "accepted": "Accepted"
            }
        
        if self.security_classifications is None:
            self.security_classifications = [
                "Public",
                "Internal", 
                "Confidential",
                "Restricted"
            ]


@dataclass
class RallyIntegrationConfig:
    """Complete Rally integration configuration for ADAM"""
    
    # Environment settings
    environment: RallyEnvironment = RallyEnvironment.DEVELOPMENT
    
    # Rally connection settings  
    rally_base_url: str = "https://rally1.rallydev.com/slm/webservice/v2.0"
    workspace_oid: str = ""
    project_oid: str = ""
    api_key: str = ""
    username: str = ""
    
    # GCP settings
    gcp_project_id: str = ""
    secret_manager_enabled: bool = True
    
    # Performance settings
    max_concurrent_requests: int = 10
    request_timeout_seconds: int = 30
    retry_attempts: int = 3
    
    # Rate limiting
    max_requests_per_minute: int = 1000
    max_requests_per_hour: int = 50000
    
    # Batch processing
    max_batch_size: int = 20
    batch_processing_enabled: bool = True
    
    # Circuit breaker settings
    circuit_breaker_enabled: bool = True
    circuit_breaker_failure_threshold: int = 5
    circuit_breaker_timeout_seconds: int = 60
    
    # Audit and compliance
    audit_logging_enabled: bool = True
    compliance_validation_enabled: bool = True
    security_validation_enabled: bool = True
    
    # Hartford-specific settings
    hartford_settings: HartfordRallySettings = None
    
    def __post_init__(self):
        """Initialize Hartford settings if not provided"""
        if self.hartford_settings is None:
            self.hartford_settings = HartfordRallySettings()
    
    @classmethod
    def for_environment(cls, env: RallyEnvironment) -> 'RallyIntegrationConfig':
        """Create configuration for specific environment"""
        
        config = cls(environment=env)
        
        if env == RallyEnvironment.DEVELOPMENT:
            config.rally_base_url = "https://rally1-sandbox.rallydev.com/slm/webservice/v2.0"
            config.max_concurrent_requests = 5
            config.audit_logging_enabled = False
            config.gcp_project_id = "hartford-adam-dev"
            
        elif env == RallyEnvironment.STAGING:
            config.rally_base_url = "https://rally1-staging.rallydev.com/slm/webservice/v2.0"
            config.max_concurrent_requests = 8
            config.gcp_project_id = "hartford-adam-staging"
            
        elif env == RallyEnvironment.PRODUCTION:
            config.rally_base_url = "https://rally1.rallydev.com/slm/webservice/v2.0"
            config.max_concurrent_requests = 10
            config.audit_logging_enabled = True
            config.compliance_validation_enabled = True
            config.security_validation_enabled = True
            config.gcp_project_id = "hartford-adam-prod"
        
        return config
    
    def validate(self) -> list[str]:
        """Validate configuration settings"""
        errors = []
        
        # Required fields
        if not self.rally_base_url:
            errors.append("Rally base URL is required")
        if not self.workspace_oid and self.environment != RallyEnvironment.DEVELOPMENT:
            errors.append("Workspace OID is required for staging/production")
        if not self.project_oid and self.environment != RallyEnvironment.DEVELOPMENT:
            errors.append("Project OID is required for staging/production")
        if not self.gcp_project_id and self.secret_manager_enabled:
            errors.append("GCP project ID is required when Secret Manager is enabled")
        
        # Security validation
        if not self.rally_base_url.startswith("https://"):
            errors.append("Rally URL must use HTTPS")
        
        # Performance validation
        if self.max_concurrent_requests < 1 or self.max_concurrent_requests > 50:
            errors.append("Max concurrent requests must be between 1 and 50")
        if self.request_timeout_seconds < 5 or self.request_timeout_seconds > 300:
            errors.append("Request timeout must be between 5 and 300 seconds")
        
        # Rate limiting validation
        if self.max_requests_per_minute < 1:
            errors.append("Max requests per minute must be at least 1")
        if self.max_requests_per_hour < self.max_requests_per_minute:
            errors.append("Max requests per hour must be >= max requests per minute")
        
        return errors
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return {
            "environment": self.environment.value,
            "rally_base_url": self.rally_base_url,
            "workspace_oid": self.workspace_oid,
            "project_oid": self.project_oid,
            "gcp_project_id": self.gcp_project_id,
            "max_concurrent_requests": self.max_concurrent_requests,
            "request_timeout_seconds": self.request_timeout_seconds,
            "retry_attempts": self.retry_attempts,
            "audit_logging_enabled": self.audit_logging_enabled,
            "compliance_validation_enabled": self.compliance_validation_enabled,
            "hartford_settings": {
                "organization_prefix": self.hartford_settings.organization_prefix,
                "default_investment_category": self.hartford_settings.default_investment_category,
                "compliance_tags": self.hartford_settings.compliance_tags,
                "project_categories": self.hartford_settings.project_categories
            }
        }


def get_environment_config() -> RallyIntegrationConfig:
    """
    Get Rally configuration based on environment variables
    
    Environment variables:
    - ADAM_RALLY_ENVIRONMENT: development|staging|production
    - ADAM_RALLY_WORKSPACE_OID: Rally workspace OID (optional for dev)
    - ADAM_RALLY_PROJECT_OID: Rally project OID (optional for dev)
    - ADAM_GCP_PROJECT_ID: GCP project ID for Secret Manager
    """
    
    # Determine environment
    env_name = os.getenv("ADAM_RALLY_ENVIRONMENT", "development").lower()
    try:
        environment = RallyEnvironment(env_name)
    except ValueError:
        environment = RallyEnvironment.DEVELOPMENT
    
    # Create base configuration
    config = RallyIntegrationConfig.for_environment(environment)
    
    # Override with environment variables
    if workspace_oid := os.getenv("ADAM_RALLY_WORKSPACE_OID"):
        config.workspace_oid = workspace_oid
    
    if project_oid := os.getenv("ADAM_RALLY_PROJECT_OID"):
        config.project_oid = project_oid
    
    if gcp_project_id := os.getenv("ADAM_GCP_PROJECT_ID"):
        config.gcp_project_id = gcp_project_id
    
    if api_key := os.getenv("ADAM_RALLY_API_KEY"):
        config.api_key = api_key
    
    if username := os.getenv("ADAM_RALLY_USERNAME"):
        config.username = username
    
    # Performance overrides
    if max_concurrent := os.getenv("ADAM_RALLY_MAX_CONCURRENT"):
        try:
            config.max_concurrent_requests = int(max_concurrent)
        except ValueError:
            pass
    
    if timeout := os.getenv("ADAM_RALLY_TIMEOUT"):
        try:
            config.request_timeout_seconds = int(timeout)
        except ValueError:
            pass
    
    return config


def create_development_config() -> RallyIntegrationConfig:
    """Create configuration for local development and testing"""
    config = RallyIntegrationConfig.for_environment(RallyEnvironment.DEVELOPMENT)
    
    # Development-friendly settings
    config.secret_manager_enabled = False  # Use environment variables instead
    config.audit_logging_enabled = False
    config.compliance_validation_enabled = False
    config.circuit_breaker_enabled = False
    config.max_concurrent_requests = 3
    config.retry_attempts = 1
    
    # Mock/test values
    config.workspace_oid = "dev_workspace_123"
    config.project_oid = "dev_project_456"
    config.api_key = "dev_api_key"
    config.username = "adam_dev_user"
    
    return config


# Default configurations for each environment
ENVIRONMENT_CONFIGS = {
    RallyEnvironment.DEVELOPMENT: create_development_config(),
    RallyEnvironment.STAGING: RallyIntegrationConfig.for_environment(RallyEnvironment.STAGING),
    RallyEnvironment.PRODUCTION: RallyIntegrationConfig.for_environment(RallyEnvironment.PRODUCTION)
}
"""
ADAM Configuration Manager

Manages ADAM configuration across different environments for Hartford Insurance
"""

import json
import os
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from google.cloud import secretmanager
from google.oauth2 import service_account
import logging
from .models import SecurityLevel, Priority

@dataclass
class HartfordIntegrationConfig:
    """Hartford-specific integration configuration"""
    rally_instance: str
    rally_workspace: str
    github_org: str
    github_enterprise_url: str
    secret_manager_project: str
    audit_log_project: str
    monitoring_project: str

@dataclass
class WorkflowSettings:
    """ADAM workflow execution settings"""
    max_concurrent_workflows: int = 5
    default_timeout_minutes: int = 120
    checkpoint_interval_minutes: int = 15
    retry_attempts: int = 3
    circuit_breaker_threshold: int = 5
    circuit_breaker_timeout_seconds: int = 300
    enable_rollback: bool = True
    enable_state_recovery: bool = True

@dataclass
class SecuritySettings:
    """Hartford security configuration"""
    default_security_level: SecurityLevel = SecurityLevel.INTERNAL
    encryption_key_project: str = ""
    audit_retention_days: int = 2555  # 7 years for Hartford compliance
    require_security_review: bool = True
    enable_data_classification: bool = True
    pci_compliance_required: bool = True

@dataclass
class LoggingConfig:
    """ADAM logging configuration"""
    level: str = "INFO"
    structured_logging: bool = True
    audit_logging: bool = True
    performance_logging: bool = True
    security_logging: bool = True
    gcp_logging_project: str = ""
    log_retention_days: int = 365

@dataclass
class ADAMConfig:
    """Complete ADAM system configuration"""
    mode: str  # development, staging, production
    gcp_project_id: str
    adam_version: str = "1.0.0"
    
    hartford_integration: HartfordIntegrationConfig = field(default_factory=lambda: HartfordIntegrationConfig(
        rally_instance="https://rally1.rallydev.com",
        rally_workspace="",
        github_org="hartford-insurance",
        github_enterprise_url="",
        secret_manager_project="",
        audit_log_project="",
        monitoring_project=""
    ))
    
    workflow_settings: WorkflowSettings = field(default_factory=WorkflowSettings)
    security_settings: SecuritySettings = field(default_factory=SecuritySettings)
    logging_config: LoggingConfig = field(default_factory=LoggingConfig)
    
    # Feature flags
    capabilities: Dict[str, bool] = field(default_factory=lambda: {
        "rally_integration": True,
        "github_analysis": True,
        "code_generation": True,
        "pr_creation": True,
        "automated_testing": True,
        "deployment_support": False,  # Disabled by default for Hartford security
        "ai_code_review": True
    })

class ADAMConfigManager:
    """
    Manages ADAM configuration across different environments
    Handles Hartford Insurance specific configuration requirements
    """
    
    def __init__(self, config_file: str = "adam_config.json"):
        self.config_file = config_file
        self.logger = logging.getLogger('adam.config_manager')
        self._config: Optional[ADAMConfig] = None
        self._secret_client: Optional[secretmanager.SecretManagerServiceClient] = None
    
    def load_config(self) -> ADAMConfig:
        """
        Load ADAM configuration from file and environment
        Applies Hartford security standards
        """
        try:
            if self._config is None:
                # Load base configuration
                config_data = self._load_base_config()
                
                # Override with environment variables
                config_data = self._apply_environment_overrides(config_data)
                
                # Load secrets if in production mode
                if config_data.get("mode") == "production":
                    config_data = self._load_production_secrets(config_data)
                
                # Validate Hartford compliance requirements
                self._validate_hartford_compliance(config_data)
                
                # Create config object with proper type conversion
                self._config = self._create_config_object(config_data)
                
                self.logger.info(f"ADAM configuration loaded for {self._config.mode} mode")
            
            return self._config
            
        except Exception as e:
            self.logger.error(f"Failed to load ADAM configuration: {str(e)}")
            raise Exception(f"Configuration loading failed: {str(e)}")
    
    def _load_base_config(self) -> Dict[str, Any]:
        """Load base configuration from file"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                return json.load(f)
        else:
            # Return default configuration
            return {
                "mode": "development",
                "gcp_project_id": os.getenv("GCP_PROJECT_ID", ""),
                "hartford_integration": {
                    "rally_instance": "https://rally1.rallydev.com",
                    "rally_workspace": "hartford-development",
                    "github_org": "hartford-insurance",
                    "github_enterprise_url": "https://github.hartford.com",
                    "secret_manager_project": "",
                    "audit_log_project": "",
                    "monitoring_project": ""
                },
                "workflow_settings": {},
                "security_settings": {},
                "logging_config": {}
            }
    
    def _apply_environment_overrides(self, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply environment variable overrides"""
        env_overrides = {
            "ADAM_MODE": "mode",
            "GCP_PROJECT_ID": "gcp_project_id",
            "ADAM_LOG_LEVEL": "logging_config.level",
            "ADAM_MAX_WORKFLOWS": "workflow_settings.max_concurrent_workflows",
            "ADAM_TIMEOUT_MINUTES": "workflow_settings.default_timeout_minutes",
            "RALLY_INSTANCE": "hartford_integration.rally_instance",
            "RALLY_WORKSPACE": "hartford_integration.rally_workspace",
            "GITHUB_ORG": "hartford_integration.github_org",
            "GITHUB_ENTERPRISE_URL": "hartford_integration.github_enterprise_url",
            "SECRET_MANAGER_PROJECT": "hartford_integration.secret_manager_project",
            "AUDIT_LOG_PROJECT": "hartford_integration.audit_log_project"
        }
        
        for env_var, config_path in env_overrides.items():
            if env_var in os.environ:
                self._set_nested_config(config_data, config_path, os.environ[env_var])
        
        return config_data
    
    def _load_production_secrets(self, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """Load secrets from GCP Secret Manager for production"""
        try:
            if not self._secret_client:
                self._secret_client = secretmanager.SecretManagerServiceClient()
            
            project_id = config_data["gcp_project_id"]
            
            # Load Rally configuration secrets
            try:
                rally_secret = f"projects/{project_id}/secrets/adam-rally-config/versions/latest"
                rally_config = json.loads(
                    self._secret_client.access_secret_version(request={"name": rally_secret}).payload.data.decode("UTF-8")
                )
                self._merge_config(config_data, "hartford_integration", rally_config)
                self.logger.info("Rally secrets loaded successfully")
            except Exception as e:
                self.logger.warning(f"Failed to load Rally secrets: {str(e)}")
            
            # Load GitHub configuration secrets
            try:
                github_secret = f"projects/{project_id}/secrets/adam-github-config/versions/latest"
                github_config = json.loads(
                    self._secret_client.access_secret_version(request={"name": github_secret}).payload.data.decode("UTF-8")
                )
                self._merge_config(config_data, "hartford_integration", github_config)
                self.logger.info("GitHub secrets loaded successfully")
            except Exception as e:
                self.logger.warning(f"Failed to load GitHub secrets: {str(e)}")
            
            # Load security settings
            try:
                security_secret = f"projects/{project_id}/secrets/adam-security-config/versions/latest"
                security_config = json.loads(
                    self._secret_client.access_secret_version(request={"name": security_secret}).payload.data.decode("UTF-8")
                )
                self._merge_config(config_data, "security_settings", security_config)
                self.logger.info("Security configuration loaded successfully")
            except Exception as e:
                self.logger.warning(f"Failed to load security configuration: {str(e)}")
            
        except Exception as e:
            self.logger.error(f"Failed to load production secrets: {str(e)}")
            # Don't fail completely - use default configuration
        
        return config_data
    
    def _validate_hartford_compliance(self, config_data: Dict[str, Any]) -> None:
        """Validate configuration meets Hartford compliance requirements"""
        required_fields = [
            "gcp_project_id",
            "hartford_integration.rally_instance",
            "hartford_integration.github_org"
        ]
        
        missing_fields = []
        for field_path in required_fields:
            if not self._get_nested_config(config_data, field_path):
                missing_fields.append(field_path)
        
        if missing_fields:
            raise ValueError(f"Missing required Hartford configuration fields: {missing_fields}")
        
        # Validate security settings for production
        if config_data.get("mode") == "production":
            security_fields = [
                "hartford_integration.secret_manager_project",
                "hartford_integration.audit_log_project"
            ]
            
            missing_security = []
            for field_path in security_fields:
                if not self._get_nested_config(config_data, field_path):
                    missing_security.append(field_path)
            
            if missing_security:
                raise ValueError(f"Missing required production security fields: {missing_security}")
    
    def _create_config_object(self, config_data: Dict[str, Any]) -> ADAMConfig:
        """Create ADAMConfig object from configuration data"""
        
        # Create Hartford integration config
        hartford_data = config_data.get("hartford_integration", {})
        hartford_config = HartfordIntegrationConfig(
            rally_instance=hartford_data.get("rally_instance", ""),
            rally_workspace=hartford_data.get("rally_workspace", ""),
            github_org=hartford_data.get("github_org", ""),
            github_enterprise_url=hartford_data.get("github_enterprise_url", ""),
            secret_manager_project=hartford_data.get("secret_manager_project", ""),
            audit_log_project=hartford_data.get("audit_log_project", ""),
            monitoring_project=hartford_data.get("monitoring_project", "")
        )
        
        # Create workflow settings
        workflow_data = config_data.get("workflow_settings", {})
        workflow_settings = WorkflowSettings(
            max_concurrent_workflows=int(workflow_data.get("max_concurrent_workflows", 5)),
            default_timeout_minutes=int(workflow_data.get("default_timeout_minutes", 120)),
            checkpoint_interval_minutes=int(workflow_data.get("checkpoint_interval_minutes", 15)),
            retry_attempts=int(workflow_data.get("retry_attempts", 3)),
            circuit_breaker_threshold=int(workflow_data.get("circuit_breaker_threshold", 5)),
            circuit_breaker_timeout_seconds=int(workflow_data.get("circuit_breaker_timeout_seconds", 300)),
            enable_rollback=workflow_data.get("enable_rollback", True),
            enable_state_recovery=workflow_data.get("enable_state_recovery", True)
        )
        
        # Create security settings
        security_data = config_data.get("security_settings", {})
        security_settings = SecuritySettings(
            default_security_level=SecurityLevel(security_data.get("default_security_level", "internal")),
            encryption_key_project=security_data.get("encryption_key_project", ""),
            audit_retention_days=int(security_data.get("audit_retention_days", 2555)),
            require_security_review=security_data.get("require_security_review", True),
            enable_data_classification=security_data.get("enable_data_classification", True),
            pci_compliance_required=security_data.get("pci_compliance_required", True)
        )
        
        # Create logging config
        logging_data = config_data.get("logging_config", {})
        logging_config = LoggingConfig(
            level=logging_data.get("level", "INFO"),
            structured_logging=logging_data.get("structured_logging", True),
            audit_logging=logging_data.get("audit_logging", True),
            performance_logging=logging_data.get("performance_logging", True),
            security_logging=logging_data.get("security_logging", True),
            gcp_logging_project=logging_data.get("gcp_logging_project", ""),
            log_retention_days=int(logging_data.get("log_retention_days", 365))
        )
        
        return ADAMConfig(
            mode=config_data["mode"],
            gcp_project_id=config_data["gcp_project_id"],
            adam_version=config_data.get("adam_version", "1.0.0"),
            hartford_integration=hartford_config,
            workflow_settings=workflow_settings,
            security_settings=security_settings,
            logging_config=logging_config,
            capabilities=config_data.get("capabilities", {
                "rally_integration": True,
                "github_analysis": True,
                "code_generation": True,
                "pr_creation": True,
                "automated_testing": True,
                "deployment_support": False,
                "ai_code_review": True
            })
        )
    
    def _set_nested_config(self, config: Dict[str, Any], path: str, value: Any) -> None:
        """Set nested configuration value using dot notation"""
        keys = path.split('.')
        current = config
        
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        # Convert string values to appropriate types
        if isinstance(value, str) and value.lower() in ["true", "false"]:
            value = value.lower() == "true"
        elif isinstance(value, str) and value.isdigit():
            value = int(value)
        
        current[keys[-1]] = value
    
    def _get_nested_config(self, config: Dict[str, Any], path: str) -> Any:
        """Get nested configuration value using dot notation"""
        keys = path.split('.')
        current = config
        
        for key in keys:
            if not isinstance(current, dict) or key not in current:
                return None
            current = current[key]
        
        return current
    
    def _merge_config(self, base_config: Dict[str, Any], section: str, new_config: Dict[str, Any]) -> None:
        """Merge new configuration into existing section"""
        if section not in base_config:
            base_config[section] = {}
        
        base_config[section].update(new_config)
    
    def get_rally_config(self) -> Dict[str, Any]:
        """Get Rally integration configuration"""
        config = self.load_config()
        return {
            "instance": config.hartford_integration.rally_instance,
            "workspace": config.hartford_integration.rally_workspace,
            "secret_project": config.hartford_integration.secret_manager_project
        }
    
    def get_github_config(self) -> Dict[str, Any]:
        """Get GitHub integration configuration"""
        config = self.load_config()
        return {
            "org": config.hartford_integration.github_org,
            "enterprise_url": config.hartford_integration.github_enterprise_url,
            "secret_project": config.hartford_integration.secret_manager_project
        }
    
    def get_workflow_settings(self) -> WorkflowSettings:
        """Get workflow engine settings"""
        config = self.load_config()
        return config.workflow_settings
    
    def get_security_settings(self) -> SecuritySettings:
        """Get Hartford security settings"""
        config = self.load_config()
        return config.security_settings
    
    def is_capability_enabled(self, capability: str) -> bool:
        """Check if specific ADAM capability is enabled"""
        config = self.load_config()
        return config.capabilities.get(capability, False)
    
    def reload_config(self) -> None:
        """Force reload configuration from sources"""
        self._config = None
        self.load_config()
        self.logger.info("ADAM configuration reloaded")
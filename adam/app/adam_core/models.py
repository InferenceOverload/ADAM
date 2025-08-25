"""
ADAM Core Models

Data structures and types for ADAM's workflow engine
Hartford Insurance Virtual Teammate System
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, Any, List, Optional, Union
import uuid


class WorkflowStatus(Enum):
    """Workflow execution status"""
    INITIATED = "initiated"
    PROCESSING = "processing" 
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"
    CANCELLED = "cancelled"


class WorkflowType(Enum):
    """Types of development workflows ADAM can handle"""
    NEW_PROJECT = "new_project"
    ENHANCEMENT_PROJECT = "enhancement_project"
    CODE_REVIEW = "code_review"
    BUG_FIX = "bug_fix"
    MAINTENANCE = "maintenance"


class PhaseStatus(Enum):
    """Individual phase execution status"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class Priority(Enum):
    """Hartford priority levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class SecurityLevel(Enum):
    """Hartford security classifications"""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"


@dataclass
class WorkflowPhase:
    """Individual phase in ADAM workflow"""
    name: str
    description: str
    status: PhaseStatus = PhaseStatus.PENDING
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    artifacts: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    rollback_actions: List[Dict[str, Any]] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)


@dataclass
class HartfordContext:
    """Hartford Insurance business context"""
    department: str
    compliance_requirements: List[str] = field(default_factory=lambda: ["PCI_DSS", "SOX", "state_regulations"])
    security_standards: List[str] = field(default_factory=lambda: ["zero_trust", "audit_logging", "data_encryption"])
    performance_sla: Dict[str, str] = field(default_factory=lambda: {"response_time": "< 2 seconds", "availability": "99.9%"})
    technology_stack: List[str] = field(default_factory=lambda: ["Python", "GCP", "microservices", "event_driven"])
    security_level: SecurityLevel = SecurityLevel.INTERNAL
    priority: Priority = Priority.MEDIUM


@dataclass
class WorkflowRequest:
    """Request to ADAM for development work"""
    user_id: str
    requirements: str
    hartford_context: HartfordContext
    repository_url: Optional[str] = None
    priority: Priority = Priority.MEDIUM
    security_level: SecurityLevel = SecurityLevel.INTERNAL
    deadline: Optional[datetime] = None
    additional_context: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate request after initialization"""
        if not self.requirements.strip():
            raise ValueError("Requirements cannot be empty")
        if len(self.requirements) < 10:
            raise ValueError("Requirements must be at least 10 characters")


@dataclass
class WorkflowContext:
    """Complete context for workflow execution"""
    workflow_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    workflow_type: Optional[WorkflowType] = None
    request: Optional[WorkflowRequest] = None
    status: WorkflowStatus = WorkflowStatus.INITIATED
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    # Workflow execution
    current_phase: str = "initialization"
    phases: Dict[str, WorkflowPhase] = field(default_factory=dict)
    global_artifacts: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    
    # State management
    checkpoints: List[Dict[str, Any]] = field(default_factory=list)
    rollback_stack: List[Dict[str, Any]] = field(default_factory=list)
    
    # Monitoring
    execution_metrics: Dict[str, Any] = field(default_factory=dict)
    audit_trail: List[Dict[str, Any]] = field(default_factory=list)


@dataclass 
class WorkflowResponse:
    """Standardized response from ADAM operations"""
    status: str  # "success" | "failed" | "partial" | "in_progress"
    workflow_id: str
    message: str = ""
    data: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    adam_version: str = "1.0.0"
    
    # Progress tracking
    progress_percentage: Optional[int] = None
    current_phase: Optional[str] = None
    next_phase: Optional[str] = None
    estimated_completion: Optional[datetime] = None
    
    # Hartford compliance
    compliance_checks: Dict[str, bool] = field(default_factory=dict)
    security_validations: Dict[str, bool] = field(default_factory=dict)
    audit_reference: Optional[str] = None


@dataclass
class ADAMError:
    """Structured error information"""
    error_type: str
    error_code: str
    message: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    phase: Optional[str] = None
    recoverable: bool = True
    suggested_actions: List[str] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CircuitBreakerState:
    """Circuit breaker state for resilience"""
    name: str
    failure_count: int = 0
    last_failure_time: Optional[datetime] = None
    state: str = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
    failure_threshold: int = 5
    timeout_seconds: int = 60
    
    def should_allow_request(self) -> bool:
        """Check if request should be allowed through circuit breaker"""
        if self.state == "CLOSED":
            return True
        elif self.state == "OPEN":
            if self.last_failure_time and \
               (datetime.utcnow() - self.last_failure_time).seconds >= self.timeout_seconds:
                self.state = "HALF_OPEN"
                return True
            return False
        else:  # HALF_OPEN
            return True
    
    def record_success(self):
        """Record successful operation"""
        self.failure_count = 0
        self.state = "CLOSED"
        self.last_failure_time = None
    
    def record_failure(self):
        """Record failed operation"""
        self.failure_count += 1
        self.last_failure_time = datetime.utcnow()
        
        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"


@dataclass
class TelemetryEvent:
    """Telemetry data for monitoring"""
    event_type: str
    workflow_id: str
    phase: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    duration_ms: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Hartford specific
    user_id: Optional[str] = None
    security_level: Optional[str] = None
    compliance_tags: List[str] = field(default_factory=list)


class WorkflowPhaseType:
    """Constants for workflow phases"""
    INITIALIZATION = "initialization"
    REQUIREMENTS_ANALYSIS = "requirements_analysis"
    PROJECT_CLASSIFICATION = "project_classification"
    RALLY_SETUP = "rally_setup"
    GITHUB_ANALYSIS = "github_analysis"
    CODE_GENERATION = "code_generation"
    TESTING = "testing"
    PR_CREATION = "pr_creation"
    DEPLOYMENT = "deployment"
    COMPLETION = "completion"


class ErrorCodes:
    """Standardized error codes for ADAM"""
    # Configuration errors
    CONFIG_MISSING = "ADAM_CONFIG_001"
    CONFIG_INVALID = "ADAM_CONFIG_002"
    SECRETS_UNAVAILABLE = "ADAM_CONFIG_003"
    
    # Workflow errors
    WORKFLOW_INVALID_REQUEST = "ADAM_WF_001"
    WORKFLOW_PHASE_FAILED = "ADAM_WF_002"
    WORKFLOW_ROLLBACK_FAILED = "ADAM_WF_003"
    WORKFLOW_TIMEOUT = "ADAM_WF_004"
    
    # Integration errors
    RALLY_CONNECTION_FAILED = "ADAM_INT_001"
    GITHUB_ACCESS_DENIED = "ADAM_INT_002"
    GCP_SERVICE_ERROR = "ADAM_INT_003"
    
    # Security errors
    AUTHENTICATION_FAILED = "ADAM_SEC_001"
    AUTHORIZATION_DENIED = "ADAM_SEC_002"
    SECURITY_VALIDATION_FAILED = "ADAM_SEC_003"
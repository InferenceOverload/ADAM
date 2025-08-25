"""
ADAM Error Recovery Manager

Intelligent error handling, recovery strategies, and resilience for Hartford Insurance workflows
"""

import logging
import time
import asyncio
from typing import Dict, Any, List, Optional, Callable, Union
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import traceback
import json

from .models import (
    WorkflowContext, WorkflowStatus, PhaseStatus, ADAMError, ErrorCodes,
    CircuitBreakerState, TelemetryEvent
)
from .workflow_state import WorkflowStateManager, CheckpointType

class RecoveryStrategy(Enum):
    """Recovery strategies for different error types"""
    RETRY = "retry"
    ROLLBACK = "rollback"
    SKIP = "skip"
    MANUAL_INTERVENTION = "manual_intervention"
    CIRCUIT_BREAKER = "circuit_breaker"
    CHECKPOINT_RESTORE = "checkpoint_restore"
    GRACEFUL_DEGRADATION = "graceful_degradation"

class ErrorSeverity(Enum):
    """Error severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class RetryConfig:
    """Retry configuration"""
    max_attempts: int = 3
    initial_delay_seconds: float = 1.0
    max_delay_seconds: float = 60.0
    exponential_base: float = 2.0
    jitter: bool = True
    retry_on_exceptions: List[str] = field(default_factory=lambda: [
        "ConnectionError", "TimeoutError", "TemporaryFailure"
    ])

@dataclass
class RecoveryAction:
    """Recovery action definition"""
    action_type: RecoveryStrategy
    description: str
    execute_function: Optional[Callable] = None
    rollback_function: Optional[Callable] = None
    parameters: Dict[str, Any] = field(default_factory=dict)
    prerequisite_checks: List[Callable] = field(default_factory=list)
    success_criteria: List[Callable] = field(default_factory=list)

@dataclass
class ErrorContext:
    """Context information for error recovery"""
    workflow_id: str
    phase: str
    error: Exception
    error_type: str
    severity: ErrorSeverity
    timestamp: datetime
    stack_trace: str
    context_snapshot: Dict[str, Any]
    retry_count: int = 0
    recovery_attempts: List[str] = field(default_factory=list)
    
class ErrorRecoveryManager:
    """
    Intelligent error recovery and resilience manager for ADAM workflows
    Implements Hartford Insurance standard recovery patterns
    """
    
    def __init__(self, gcp_project_id: str, state_manager: WorkflowStateManager):
        self.gcp_project_id = gcp_project_id
        self.state_manager = state_manager
        self.logger = logging.getLogger('adam.error_recovery')
        
        # Circuit breakers for different services
        self._circuit_breakers: Dict[str, CircuitBreakerState] = {}
        
        # Recovery strategies registry
        self._recovery_strategies: Dict[str, List[RecoveryAction]] = {}
        
        # Error patterns and mappings
        self._error_patterns: Dict[str, Dict[str, Any]] = {}
        
        # Retry configurations
        self._retry_configs: Dict[str, RetryConfig] = {}
        
        # Active recovery operations
        self._active_recoveries: Dict[str, ErrorContext] = {}
        
        # Initialize recovery system
        self._initialize_recovery_strategies()
        self._initialize_error_patterns()
        self._initialize_circuit_breakers()
        
        self.logger.info("ADAM Error Recovery Manager initialized")
    
    def _initialize_recovery_strategies(self):
        """Initialize recovery strategies for different error types"""
        
        # Network/Connection errors
        self._recovery_strategies["ConnectionError"] = [
            RecoveryAction(
                action_type=RecoveryStrategy.RETRY,
                description="Retry with exponential backoff",
                parameters={"max_attempts": 5, "base_delay": 2.0}
            ),
            RecoveryAction(
                action_type=RecoveryStrategy.CIRCUIT_BREAKER,
                description="Activate circuit breaker",
                parameters={"service": "external_api"}
            )
        ]
        
        # Authentication/Authorization errors
        self._recovery_strategies["AuthenticationError"] = [
            RecoveryAction(
                action_type=RecoveryStrategy.RETRY,
                description="Refresh authentication tokens",
                parameters={"max_attempts": 2, "refresh_tokens": True}
            ),
            RecoveryAction(
                action_type=RecoveryStrategy.MANUAL_INTERVENTION,
                description="Manual authentication review required",
                parameters={"priority": "high"}
            )
        ]
        
        # Data/Validation errors
        self._recovery_strategies["ValidationError"] = [
            RecoveryAction(
                action_type=RecoveryStrategy.GRACEFUL_DEGRADATION,
                description="Continue with validated subset",
                parameters={"allow_partial_success": True}
            ),
            RecoveryAction(
                action_type=RecoveryStrategy.MANUAL_INTERVENTION,
                description="Data validation review required"
            )
        ]
        
        # System/Resource errors
        self._recovery_strategies["SystemError"] = [
            RecoveryAction(
                action_type=RecoveryStrategy.CHECKPOINT_RESTORE,
                description="Restore from last checkpoint",
                parameters={"restore_to_last_stable": True}
            ),
            RecoveryAction(
                action_type=RecoveryStrategy.ROLLBACK,
                description="Rollback to previous phase",
                parameters={"phases_to_rollback": 1}
            )
        ]
        
        # Critical workflow errors
        self._recovery_strategies["WorkflowError"] = [
            RecoveryAction(
                action_type=RecoveryStrategy.CHECKPOINT_RESTORE,
                description="Restore from checkpoint",
                parameters={"checkpoint_type": "auto_save"}
            ),
            RecoveryAction(
                action_type=RecoveryStrategy.MANUAL_INTERVENTION,
                description="Workflow review required",
                parameters={"priority": "critical", "escalate": True}
            )
        ]
    
    def _initialize_error_patterns(self):
        """Initialize error pattern recognition"""
        
        self._error_patterns = {
            # Network patterns
            "connection_timeout": {
                "patterns": ["timeout", "connection", "unreachable"],
                "severity": ErrorSeverity.MEDIUM,
                "recovery_strategy": "ConnectionError",
                "auto_recoverable": True
            },
            
            # Authentication patterns
            "auth_failure": {
                "patterns": ["unauthorized", "authentication", "invalid token", "403"],
                "severity": ErrorSeverity.HIGH,
                "recovery_strategy": "AuthenticationError",
                "auto_recoverable": False
            },
            
            # Data validation patterns
            "validation_failure": {
                "patterns": ["validation", "invalid", "schema", "format"],
                "severity": ErrorSeverity.MEDIUM,
                "recovery_strategy": "ValidationError",
                "auto_recoverable": True
            },
            
            # System resource patterns
            "resource_exhaustion": {
                "patterns": ["memory", "disk", "quota", "limit exceeded"],
                "severity": ErrorSeverity.HIGH,
                "recovery_strategy": "SystemError",
                "auto_recoverable": False
            },
            
            # Hartford compliance patterns
            "compliance_violation": {
                "patterns": ["compliance", "security", "policy", "sox", "pci"],
                "severity": ErrorSeverity.CRITICAL,
                "recovery_strategy": "WorkflowError",
                "auto_recoverable": False,
                "requires_audit": True
            }
        }
    
    def _initialize_circuit_breakers(self):
        """Initialize circuit breakers for external services"""
        
        services = [
            "rally_api", "github_api", "gcp_services", "secret_manager",
            "firestore", "cloud_storage"
        ]
        
        for service in services:
            self._circuit_breakers[service] = CircuitBreakerState(
                name=service,
                failure_threshold=5,
                timeout_seconds=300,  # 5 minutes
                state="CLOSED"
            )
    
    def _initialize_retry_configs(self):
        """Initialize retry configurations for different operations"""
        
        self._retry_configs = {
            "api_call": RetryConfig(
                max_attempts=3,
                initial_delay_seconds=1.0,
                max_delay_seconds=30.0,
                exponential_base=2.0,
                retry_on_exceptions=["ConnectionError", "TimeoutError", "HTTPError"]
            ),
            "file_operation": RetryConfig(
                max_attempts=5,
                initial_delay_seconds=0.5,
                max_delay_seconds=10.0,
                exponential_base=1.5
            ),
            "database_operation": RetryConfig(
                max_attempts=3,
                initial_delay_seconds=2.0,
                max_delay_seconds=60.0,
                exponential_base=2.0
            )
        }
    
    async def handle_error(self, context: WorkflowContext, error: Exception, 
                          phase: str) -> Dict[str, Any]:
        """
        Main error handling entry point
        
        Args:
            context: Workflow context
            error: Exception that occurred
            phase: Current workflow phase
            
        Returns:
            Recovery result dictionary
        """
        try:
            self.logger.error(f"ADAM error in workflow {context.workflow_id}, phase {phase}: {str(error)}")
            
            # Create error context
            error_context = self._create_error_context(context, error, phase)
            
            # Record error event
            self._record_error_event(context, error_context)
            
            # Classify error
            error_classification = self._classify_error(error)
            
            # Check if error is recoverable
            if not error_classification["auto_recoverable"]:
                return await self._handle_non_recoverable_error(context, error_context)
            
            # Attempt recovery
            recovery_result = await self._attempt_recovery(context, error_context, error_classification)
            
            return recovery_result
            
        except Exception as recovery_error:
            self.logger.critical(f"Error recovery failed: {str(recovery_error)}")
            return {
                "success": False,
                "error": "Recovery system failure",
                "requires_manual_intervention": True,
                "severity": "critical"
            }
    
    async def _attempt_recovery(self, context: WorkflowContext, error_context: ErrorContext,
                              classification: Dict[str, Any]) -> Dict[str, Any]:
        """Attempt recovery using appropriate strategy"""
        
        recovery_strategy = classification["recovery_strategy"]
        strategies = self._recovery_strategies.get(recovery_strategy, [])
        
        if not strategies:
            self.logger.warning(f"No recovery strategies found for {recovery_strategy}")
            return await self._handle_non_recoverable_error(context, error_context)
        
        # Track recovery attempt
        self._active_recoveries[context.workflow_id] = error_context
        
        try:
            for strategy in strategies:
                self.logger.info(f"Attempting recovery: {strategy.description}")
                
                # Check prerequisites
                if not self._check_prerequisites(strategy, context):
                    self.logger.info(f"Prerequisites not met for {strategy.description}")
                    continue
                
                # Execute recovery action
                result = await self._execute_recovery_action(strategy, context, error_context)
                
                if result["success"]:
                    self.logger.info(f"Recovery successful: {strategy.description}")
                    
                    # Create recovery checkpoint
                    self.state_manager.create_checkpoint(
                        context, 
                        CheckpointType.ERROR_RECOVERY,
                        recovery_actions=[{
                            "strategy": strategy.action_type.value,
                            "description": strategy.description,
                            "timestamp": datetime.utcnow().isoformat()
                        }]
                    )
                    
                    # Update workflow status
                    context.status = WorkflowStatus.PROCESSING
                    
                    return {
                        "success": True,
                        "recovery_strategy": strategy.action_type.value,
                        "description": strategy.description,
                        "can_continue": True
                    }
                else:
                    self.logger.warning(f"Recovery failed: {strategy.description}")
                    error_context.recovery_attempts.append(strategy.action_type.value)
            
            # All recovery strategies failed
            return await self._handle_recovery_failure(context, error_context)
            
        finally:
            # Clean up active recovery tracking
            self._active_recoveries.pop(context.workflow_id, None)
    
    async def _execute_recovery_action(self, action: RecoveryAction, 
                                     context: WorkflowContext, 
                                     error_context: ErrorContext) -> Dict[str, Any]:
        """Execute specific recovery action"""
        
        try:
            if action.action_type == RecoveryStrategy.RETRY:
                return await self._execute_retry_recovery(action, context, error_context)
            
            elif action.action_type == RecoveryStrategy.ROLLBACK:
                return await self._execute_rollback_recovery(action, context, error_context)
            
            elif action.action_type == RecoveryStrategy.CHECKPOINT_RESTORE:
                return await self._execute_checkpoint_restore(action, context, error_context)
            
            elif action.action_type == RecoveryStrategy.CIRCUIT_BREAKER:
                return await self._execute_circuit_breaker(action, context, error_context)
            
            elif action.action_type == RecoveryStrategy.GRACEFUL_DEGRADATION:
                return await self._execute_graceful_degradation(action, context, error_context)
            
            elif action.action_type == RecoveryStrategy.MANUAL_INTERVENTION:
                return await self._request_manual_intervention(action, context, error_context)
            
            else:
                return {"success": False, "error": f"Unknown recovery strategy: {action.action_type}"}
                
        except Exception as e:
            self.logger.error(f"Recovery action execution failed: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _execute_retry_recovery(self, action: RecoveryAction, 
                                    context: WorkflowContext, 
                                    error_context: ErrorContext) -> Dict[str, Any]:
        """Execute retry recovery strategy"""
        
        max_attempts = action.parameters.get("max_attempts", 3)
        base_delay = action.parameters.get("base_delay", 1.0)
        
        if error_context.retry_count >= max_attempts:
            return {"success": False, "error": "Maximum retry attempts exceeded"}
        
        # Calculate delay with exponential backoff
        delay = base_delay * (2 ** error_context.retry_count)
        delay = min(delay, 60.0)  # Cap at 60 seconds
        
        # Add jitter
        import random
        delay = delay * (1 + random.random() * 0.1)
        
        self.logger.info(f"Retrying in {delay:.2f} seconds (attempt {error_context.retry_count + 1})")
        
        await asyncio.sleep(delay)
        error_context.retry_count += 1
        
        return {
            "success": True,
            "action": "retry_scheduled",
            "delay_seconds": delay,
            "attempt": error_context.retry_count
        }
    
    async def _execute_rollback_recovery(self, action: RecoveryAction, 
                                       context: WorkflowContext, 
                                       error_context: ErrorContext) -> Dict[str, Any]:
        """Execute rollback recovery strategy"""
        
        phases_to_rollback = action.parameters.get("phases_to_rollback", 1)
        
        try:
            # Create rollback checkpoint before starting
            checkpoint_id = self.state_manager.create_checkpoint(
                context, CheckpointType.ERROR_RECOVERY
            )
            
            # Execute rollback actions from context's rollback stack
            rollback_actions = context.rollback_stack[-phases_to_rollback:]
            
            for rollback_action in reversed(rollback_actions):
                await self._execute_rollback_action(rollback_action, context)
            
            # Remove executed rollback actions from stack
            context.rollback_stack = context.rollback_stack[:-phases_to_rollback]
            
            # Reset workflow phase
            if len(context.rollback_stack) > 0:
                last_action = context.rollback_stack[-1]
                context.current_phase = last_action.get("phase", "initialization")
            else:
                context.current_phase = "initialization"
            
            context.status = WorkflowStatus.PROCESSING
            
            return {
                "success": True,
                "action": "rollback_completed",
                "phases_rolled_back": phases_to_rollback,
                "current_phase": context.current_phase
            }
            
        except Exception as e:
            self.logger.error(f"Rollback recovery failed: {str(e)}")
            return {"success": False, "error": f"Rollback failed: {str(e)}"}
    
    async def _execute_checkpoint_restore(self, action: RecoveryAction, 
                                        context: WorkflowContext, 
                                        error_context: ErrorContext) -> Dict[str, Any]:
        """Execute checkpoint restore recovery strategy"""
        
        try:
            restore_to_last_stable = action.parameters.get("restore_to_last_stable", True)
            checkpoint_type = action.parameters.get("checkpoint_type", None)
            
            # Find appropriate checkpoint to restore
            checkpoints = self.state_manager._get_workflow_checkpoints(context.workflow_id)
            
            if not checkpoints:
                return {"success": False, "error": "No checkpoints available for restore"}
            
            # Filter checkpoints if specific type requested
            if checkpoint_type:
                checkpoints = [cp for cp in checkpoints if cp.checkpoint_type.value == checkpoint_type]
            
            if not checkpoints:
                return {"success": False, "error": f"No {checkpoint_type} checkpoints available"}
            
            # Get latest checkpoint
            latest_checkpoint = max(checkpoints, key=lambda cp: cp.timestamp)
            
            # Restore from checkpoint
            restored_context = self.state_manager.restore_from_checkpoint(
                context.workflow_id, latest_checkpoint.checkpoint_id
            )
            
            if not restored_context:
                return {"success": False, "error": "Checkpoint restore failed"}
            
            # Update current context with restored state
            context.status = restored_context.status
            context.current_phase = restored_context.current_phase
            context.phases = restored_context.phases
            context.global_artifacts = restored_context.global_artifacts
            
            return {
                "success": True,
                "action": "checkpoint_restored",
                "checkpoint_id": latest_checkpoint.checkpoint_id,
                "restored_phase": latest_checkpoint.phase
            }
            
        except Exception as e:
            self.logger.error(f"Checkpoint restore failed: {str(e)}")
            return {"success": False, "error": f"Checkpoint restore failed: {str(e)}"}
    
    async def _execute_circuit_breaker(self, action: RecoveryAction, 
                                     context: WorkflowContext, 
                                     error_context: ErrorContext) -> Dict[str, Any]:
        """Execute circuit breaker recovery strategy"""
        
        service = action.parameters.get("service", "unknown")
        
        if service not in self._circuit_breakers:
            return {"success": False, "error": f"Circuit breaker not found for service: {service}"}
        
        circuit_breaker = self._circuit_breakers[service]
        circuit_breaker.record_failure()
        
        self.logger.warning(f"Circuit breaker activated for {service}")
        
        return {
            "success": True,
            "action": "circuit_breaker_activated",
            "service": service,
            "state": circuit_breaker.state,
            "failure_count": circuit_breaker.failure_count
        }
    
    async def _execute_graceful_degradation(self, action: RecoveryAction, 
                                          context: WorkflowContext, 
                                          error_context: ErrorContext) -> Dict[str, Any]:
        """Execute graceful degradation recovery strategy"""
        
        allow_partial_success = action.parameters.get("allow_partial_success", True)
        
        if not allow_partial_success:
            return {"success": False, "error": "Graceful degradation not allowed"}
        
        # Mark current phase as partially completed
        if error_context.phase in context.phases:
            phase = context.phases[error_context.phase]
            phase.status = PhaseStatus.COMPLETED  # Continue despite errors
            phase.errors.append(f"Completed with degraded functionality: {str(error_context.error)}")
        
        # Add warning to global artifacts
        context.global_artifacts["warnings"] = context.global_artifacts.get("warnings", [])
        context.global_artifacts["warnings"].append({
            "phase": error_context.phase,
            "message": "Phase completed with reduced functionality",
            "error": str(error_context.error),
            "timestamp": datetime.utcnow().isoformat()
        })
        
        return {
            "success": True,
            "action": "graceful_degradation",
            "phase": error_context.phase,
            "warning": "Functionality reduced but workflow continues"
        }
    
    async def _request_manual_intervention(self, action: RecoveryAction, 
                                         context: WorkflowContext, 
                                         error_context: ErrorContext) -> Dict[str, Any]:
        """Request manual intervention"""
        
        priority = action.parameters.get("priority", "medium")
        escalate = action.parameters.get("escalate", False)
        
        # Pause the workflow
        context.status = WorkflowStatus.PAUSED
        
        # Create intervention request
        intervention_request = {
            "workflow_id": context.workflow_id,
            "phase": error_context.phase,
            "error": str(error_context.error),
            "stack_trace": error_context.stack_trace,
            "priority": priority,
            "escalate": escalate,
            "request_timestamp": datetime.utcnow().isoformat(),
            "context_snapshot": error_context.context_snapshot
        }
        
        # Save intervention request to artifacts
        context.global_artifacts["manual_intervention_requests"] = \
            context.global_artifacts.get("manual_intervention_requests", [])
        context.global_artifacts["manual_intervention_requests"].append(intervention_request)
        
        self.logger.warning(f"Manual intervention requested for workflow {context.workflow_id}")
        
        return {
            "success": True,
            "action": "manual_intervention_requested",
            "priority": priority,
            "escalate": escalate,
            "workflow_paused": True
        }
    
    async def _handle_non_recoverable_error(self, context: WorkflowContext, 
                                          error_context: ErrorContext) -> Dict[str, Any]:
        """Handle non-recoverable errors"""
        
        self.logger.critical(f"Non-recoverable error in workflow {context.workflow_id}")
        
        # Mark workflow as failed
        context.status = WorkflowStatus.FAILED
        context.errors.append(f"Critical error in {error_context.phase}: {str(error_context.error)}")
        
        # Create failure checkpoint
        self.state_manager.create_checkpoint(
            context, CheckpointType.ERROR_RECOVERY,
            recovery_actions=[{"action": "workflow_failed", "reason": str(error_context.error)}]
        )
        
        return {
            "success": False,
            "error": "Non-recoverable error",
            "severity": error_context.severity.value,
            "requires_manual_intervention": True,
            "workflow_failed": True
        }
    
    async def _handle_recovery_failure(self, context: WorkflowContext, 
                                     error_context: ErrorContext) -> Dict[str, Any]:
        """Handle recovery failure when all strategies fail"""
        
        self.logger.error(f"All recovery strategies failed for workflow {context.workflow_id}")
        
        # Request manual intervention as last resort
        return await self._request_manual_intervention(
            RecoveryAction(
                action_type=RecoveryStrategy.MANUAL_INTERVENTION,
                description="All automated recovery strategies failed",
                parameters={"priority": "high", "escalate": True}
            ),
            context,
            error_context
        )
    
    def _create_error_context(self, context: WorkflowContext, error: Exception, 
                             phase: str) -> ErrorContext:
        """Create error context for recovery processing"""
        
        error_type = type(error).__name__
        severity = self._determine_error_severity(error, phase)
        stack_trace = traceback.format_exc()
        
        # Create context snapshot for recovery
        context_snapshot = {
            "workflow_id": context.workflow_id,
            "phase": phase,
            "status": context.status.value,
            "current_artifacts": dict(context.global_artifacts),
            "error_timestamp": datetime.utcnow().isoformat()
        }
        
        return ErrorContext(
            workflow_id=context.workflow_id,
            phase=phase,
            error=error,
            error_type=error_type,
            severity=severity,
            timestamp=datetime.utcnow(),
            stack_trace=stack_trace,
            context_snapshot=context_snapshot
        )
    
    def _classify_error(self, error: Exception) -> Dict[str, Any]:
        """Classify error and determine recovery approach"""
        
        error_message = str(error).lower()
        error_type = type(error).__name__
        
        # Check against known patterns
        for pattern_name, pattern_config in self._error_patterns.items():
            if any(pattern in error_message for pattern in pattern_config["patterns"]):
                return pattern_config
        
        # Default classification based on exception type
        if error_type in self._recovery_strategies:
            return {
                "severity": ErrorSeverity.MEDIUM,
                "recovery_strategy": error_type,
                "auto_recoverable": True
            }
        
        # Unknown error - conservative approach
        return {
            "severity": ErrorSeverity.HIGH,
            "recovery_strategy": "WorkflowError",
            "auto_recoverable": False
        }
    
    def _determine_error_severity(self, error: Exception, phase: str) -> ErrorSeverity:
        """Determine error severity based on error and phase"""
        
        error_message = str(error).lower()
        
        # Critical phases that affect whole workflow
        critical_phases = ["initialization", "requirements_analysis", "deployment"]
        
        # Critical error patterns
        if any(pattern in error_message for pattern in ["security", "compliance", "authentication"]):
            return ErrorSeverity.CRITICAL
        
        # High severity for critical phases
        if phase in critical_phases:
            return ErrorSeverity.HIGH
        
        # Check specific error types
        if isinstance(error, (PermissionError, SecurityError)):
            return ErrorSeverity.CRITICAL
        elif isinstance(error, (ConnectionError, TimeoutError)):
            return ErrorSeverity.MEDIUM
        elif isinstance(error, (ValueError, TypeError)):
            return ErrorSeverity.LOW
        
        return ErrorSeverity.MEDIUM
    
    def _check_prerequisites(self, strategy: RecoveryAction, context: WorkflowContext) -> bool:
        """Check if prerequisites are met for recovery strategy"""
        
        if not strategy.prerequisite_checks:
            return True
        
        try:
            for check in strategy.prerequisite_checks:
                if not check(context):
                    return False
            return True
        except Exception as e:
            self.logger.warning(f"Prerequisite check failed: {str(e)}")
            return False
    
    def _record_error_event(self, context: WorkflowContext, error_context: ErrorContext):
        """Record error event for audit and monitoring"""
        
        error_event = {
            "event_type": "error_occurred",
            "workflow_id": context.workflow_id,
            "phase": error_context.phase,
            "error_type": error_context.error_type,
            "severity": error_context.severity.value,
            "timestamp": error_context.timestamp.isoformat(),
            "error_message": str(error_context.error),
            "recoverable": True  # Will be updated based on recovery attempt
        }
        
        context.audit_trail.append(error_event)
        
        # Update execution metrics
        context.execution_metrics["errors"] = context.execution_metrics.get("errors", 0) + 1
        context.execution_metrics[f"errors_{error_context.severity.value}"] = \
            context.execution_metrics.get(f"errors_{error_context.severity.value}", 0) + 1
    
    async def _execute_rollback_action(self, rollback_action: Dict[str, Any], 
                                     context: WorkflowContext):
        """Execute a specific rollback action"""
        
        action_type = rollback_action.get("action_type", "generic")
        
        if action_type == "delete_artifact":
            artifact_name = rollback_action.get("artifact_name")
            if artifact_name in context.global_artifacts:
                del context.global_artifacts[artifact_name]
        
        elif action_type == "reset_phase":
            phase_name = rollback_action.get("phase_name")
            if phase_name in context.phases:
                context.phases[phase_name].status = PhaseStatus.PENDING
                context.phases[phase_name].errors.clear()
        
        elif action_type == "custom_rollback":
            rollback_function = rollback_action.get("rollback_function")
            if rollback_function and callable(rollback_function):
                await rollback_function(context)
        
        self.logger.debug(f"Executed rollback action: {action_type}")
    
    def get_circuit_breaker_status(self, service: str) -> Optional[Dict[str, Any]]:
        """Get circuit breaker status for a service"""
        
        if service not in self._circuit_breakers:
            return None
        
        cb = self._circuit_breakers[service]
        return {
            "service": service,
            "state": cb.state,
            "failure_count": cb.failure_count,
            "last_failure": cb.last_failure_time.isoformat() if cb.last_failure_time else None,
            "allows_requests": cb.should_allow_request()
        }
    
    def reset_circuit_breaker(self, service: str) -> bool:
        """Reset circuit breaker for a service"""
        
        if service not in self._circuit_breakers:
            return False
        
        self._circuit_breakers[service].record_success()
        self.logger.info(f"Circuit breaker reset for service: {service}")
        return True
    
    def get_active_recoveries(self) -> Dict[str, Dict[str, Any]]:
        """Get currently active recovery operations"""
        
        return {
            workflow_id: {
                "phase": error_context.phase,
                "error_type": error_context.error_type,
                "severity": error_context.severity.value,
                "retry_count": error_context.retry_count,
                "recovery_attempts": error_context.recovery_attempts,
                "timestamp": error_context.timestamp.isoformat()
            }
            for workflow_id, error_context in self._active_recoveries.items()
        }
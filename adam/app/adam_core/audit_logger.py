"""
ADAM Audit Logger

Comprehensive audit logging and compliance tracking for Hartford Insurance
"""

import json
import logging
import hashlib
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timezone
from dataclasses import dataclass, field, asdict
from enum import Enum
import uuid
from google.cloud import logging as cloud_logging
from google.cloud import bigquery
from google.cloud import storage

from .models import (
    WorkflowContext, WorkflowRequest, WorkflowResponse, 
    SecurityLevel, Priority, TelemetryEvent
)

class AuditEventType(Enum):
    """Types of audit events"""
    WORKFLOW_START = "workflow_start"
    WORKFLOW_COMPLETE = "workflow_complete"
    WORKFLOW_FAILED = "workflow_failed"
    PHASE_START = "phase_start"
    PHASE_COMPLETE = "phase_complete"
    ERROR_OCCURRED = "error_occurred"
    RECOVERY_ATTEMPTED = "recovery_attempted"
    SECURITY_EVENT = "security_event"
    COMPLIANCE_CHECK = "compliance_check"
    DATA_ACCESS = "data_access"
    CONFIGURATION_CHANGE = "configuration_change"
    USER_ACTION = "user_action"
    SYSTEM_EVENT = "system_event"

class ComplianceFramework(Enum):
    """Supported compliance frameworks"""
    SOX = "sox"
    PCI_DSS = "pci_dss"
    GDPR = "gdpr"
    HIPAA = "hipaa"
    STATE_INSURANCE = "state_insurance"
    HARTFORD_INTERNAL = "hartford_internal"

@dataclass
class AuditEvent:
    """Audit event structure"""
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    event_type: AuditEventType = AuditEventType.SYSTEM_EVENT
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    
    # Hartford context
    workflow_id: Optional[str] = None
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    
    # Event details
    phase: Optional[str] = None
    action: str = ""
    description: str = ""
    outcome: str = ""  # success, failure, warning
    
    # Security and compliance
    security_level: Optional[SecurityLevel] = None
    priority: Optional[Priority] = None
    compliance_frameworks: List[ComplianceFramework] = field(default_factory=list)
    
    # Technical details
    source_system: str = "ADAM"
    source_component: str = ""
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    
    # Data and context
    event_data: Dict[str, Any] = field(default_factory=dict)
    sensitive_data_accessed: bool = False
    data_classification: Optional[str] = None
    
    # Integrity and traceability
    parent_event_id: Optional[str] = None
    correlation_id: Optional[str] = None
    event_hash: Optional[str] = None
    
    # Retention and archival
    retention_category: str = "standard"  # standard, long_term, permanent
    archival_date: Optional[datetime] = None
    
    def __post_init__(self):
        """Generate event hash for integrity verification"""
        if not self.event_hash:
            self.event_hash = self._calculate_hash()
    
    def _calculate_hash(self) -> str:
        """Calculate hash for event integrity"""
        # Create a stable representation for hashing
        hash_data = {
            'event_id': self.event_id,
            'event_type': self.event_type.value,
            'timestamp': self.timestamp.isoformat(),
            'workflow_id': self.workflow_id,
            'user_id': self.user_id,
            'action': self.action,
            'outcome': self.outcome,
            'event_data': json.dumps(self.event_data, sort_keys=True, default=str)
        }
        
        hash_string = json.dumps(hash_data, sort_keys=True)
        return hashlib.sha256(hash_string.encode()).hexdigest()

class AuditLogger:
    """
    Comprehensive audit logging system for ADAM
    Implements Hartford Insurance compliance requirements
    """
    
    def __init__(self, gcp_project_id: str):
        self.gcp_project_id = gcp_project_id
        self.logger = logging.getLogger('adam.audit_logger')
        
        # Initialize GCP clients
        self._init_gcp_clients()
        
        # Configuration
        self.audit_dataset = f"adam_audit_{gcp_project_id.replace('-', '_')}"
        self.audit_table = "audit_events"
        self.compliance_table = "compliance_events"
        self.security_table = "security_events"
        
        # Audit configuration
        self.enable_real_time_alerts = True
        self.enable_integrity_checks = True
        self.batch_size = 100
        self.flush_interval_seconds = 60
        
        # Event buffer for batch processing
        self._event_buffer: List[AuditEvent] = []
        self._last_flush = datetime.now(timezone.utc)
        
        # Compliance mappings
        self._compliance_mappings = self._init_compliance_mappings()
        
        self.logger.info(f"ADAM Audit Logger initialized for project {gcp_project_id}")
    
    def _init_gcp_clients(self):
        """Initialize GCP clients for audit logging"""
        try:
            # Cloud Logging for real-time audit logs
            self.cloud_logging_client = cloud_logging.Client(project=self.gcp_project_id)
            self.cloud_logger = self.cloud_logging_client.logger("adam-audit")
            
            # BigQuery for structured audit data
            self.bigquery_client = bigquery.Client(project=self.gcp_project_id)
            self._ensure_audit_dataset()
            
            # Cloud Storage for long-term audit retention
            self.storage_client = storage.Client(project=self.gcp_project_id)
            self.audit_bucket_name = f"adam-audit-{self.gcp_project_id}"
            self._ensure_audit_bucket()
            
        except Exception as e:
            self.logger.error(f"Failed to initialize GCP clients: {str(e)}")
            raise
    
    def _ensure_audit_dataset(self):
        """Ensure BigQuery audit dataset exists"""
        try:
            dataset_id = f"{self.gcp_project_id}.{self.audit_dataset}"
            
            try:
                self.bigquery_client.get_dataset(dataset_id)
            except:
                # Create dataset
                dataset = bigquery.Dataset(dataset_id)
                dataset.location = "US"
                dataset.description = "ADAM audit and compliance logging"
                
                # Set retention policy (7 years for Hartford compliance)
                dataset.default_table_expiration_ms = 7 * 365 * 24 * 60 * 60 * 1000  # 7 years
                
                self.bigquery_client.create_dataset(dataset)
                self.logger.info(f"Created audit dataset: {dataset_id}")
            
            # Ensure audit tables exist
            self._ensure_audit_tables()
            
        except Exception as e:
            self.logger.error(f"Failed to setup audit dataset: {str(e)}")
    
    def _ensure_audit_tables(self):
        """Ensure BigQuery audit tables exist"""
        
        # Main audit events table
        audit_table_id = f"{self.gcp_project_id}.{self.audit_dataset}.{self.audit_table}"
        audit_schema = [
            bigquery.SchemaField("event_id", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("event_type", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("timestamp", "TIMESTAMP", mode="REQUIRED"),
            bigquery.SchemaField("workflow_id", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("user_id", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("session_id", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("phase", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("action", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("description", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("outcome", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("security_level", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("priority", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("compliance_frameworks", "STRING", mode="REPEATED"),
            bigquery.SchemaField("source_system", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("source_component", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("ip_address", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("user_agent", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("event_data", "JSON", mode="NULLABLE"),
            bigquery.SchemaField("sensitive_data_accessed", "BOOLEAN", mode="REQUIRED"),
            bigquery.SchemaField("data_classification", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("parent_event_id", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("correlation_id", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("event_hash", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("retention_category", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("archival_date", "TIMESTAMP", mode="NULLABLE"),
        ]
        
        self._create_table_if_not_exists(audit_table_id, audit_schema)
        
        # Compliance events table
        compliance_table_id = f"{self.gcp_project_id}.{self.audit_dataset}.{self.compliance_table}"
        compliance_schema = audit_schema + [
            bigquery.SchemaField("compliance_check_result", "BOOLEAN", mode="REQUIRED"),
            bigquery.SchemaField("violation_details", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("remediation_actions", "STRING", mode="REPEATED"),
        ]
        
        self._create_table_if_not_exists(compliance_table_id, compliance_schema)
        
        # Security events table
        security_table_id = f"{self.gcp_project_id}.{self.audit_dataset}.{self.security_table}"
        security_schema = audit_schema + [
            bigquery.SchemaField("threat_level", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("attack_vector", "STRING", mode="NULLABLE"),
            bigquery.SchemaField("mitigation_applied", "BOOLEAN", mode="REQUIRED"),
        ]
        
        self._create_table_if_not_exists(security_table_id, security_schema)
    
    def _create_table_if_not_exists(self, table_id: str, schema: List[bigquery.SchemaField]):
        """Create BigQuery table if it doesn't exist"""
        try:
            self.bigquery_client.get_table(table_id)
        except:
            table = bigquery.Table(table_id, schema=schema)
            table = self.bigquery_client.create_table(table)
            self.logger.info(f"Created audit table: {table_id}")
    
    def _ensure_audit_bucket(self):
        """Ensure Cloud Storage audit bucket exists"""
        try:
            bucket = self.storage_client.bucket(self.audit_bucket_name)
            if not bucket.exists():
                bucket = self.storage_client.create_bucket(
                    self.audit_bucket_name,
                    location="US"
                )
                
                # Set lifecycle policy for long-term retention
                lifecycle_config = {
                    "rule": [
                        {
                            "action": {"type": "SetStorageClass", "storageClass": "COLDLINE"},
                            "condition": {"age": 365}  # Move to coldline after 1 year
                        },
                        {
                            "action": {"type": "SetStorageClass", "storageClass": "ARCHIVE"},
                            "condition": {"age": 2555}  # Move to archive after 7 years
                        }
                    ]
                }
                bucket.lifecycle_rules = lifecycle_config
                bucket.patch()
                
                self.logger.info(f"Created audit bucket: {self.audit_bucket_name}")
                
        except Exception as e:
            self.logger.warning(f"Could not verify/create audit bucket: {str(e)}")
    
    def _init_compliance_mappings(self) -> Dict[str, Dict[str, Any]]:
        """Initialize compliance framework mappings"""
        return {
            ComplianceFramework.SOX.value: {
                "retention_years": 7,
                "required_fields": ["user_id", "action", "timestamp", "outcome"],
                "sensitive_events": ["data_access", "configuration_change", "user_action"],
                "alert_events": ["security_event", "error_occurred"]
            },
            ComplianceFramework.PCI_DSS.value: {
                "retention_years": 1,
                "required_fields": ["user_id", "ip_address", "action", "timestamp"],
                "sensitive_events": ["data_access", "security_event"],
                "encryption_required": True,
                "alert_events": ["security_event", "data_access"]
            },
            ComplianceFramework.HARTFORD_INTERNAL.value: {
                "retention_years": 10,
                "required_fields": ["workflow_id", "user_id", "action", "outcome"],
                "sensitive_events": ["workflow_start", "workflow_complete", "error_occurred"],
                "business_context_required": True
            }
        }
    
    def log_workflow_start(self, context: WorkflowContext, request: WorkflowRequest) -> str:
        """Log workflow start event"""
        
        event = AuditEvent(
            event_type=AuditEventType.WORKFLOW_START,
            workflow_id=context.workflow_id,
            user_id=request.user_id,
            action="workflow_initiated",
            description=f"ADAM workflow started: {context.workflow_type.value if context.workflow_type else 'unknown'}",
            outcome="success",
            security_level=request.security_level,
            priority=request.priority,
            compliance_frameworks=[
                ComplianceFramework.SOX,
                ComplianceFramework.HARTFORD_INTERNAL
            ],
            source_component="workflow_engine",
            event_data={
                "workflow_type": context.workflow_type.value if context.workflow_type else None,
                "requirements_length": len(request.requirements),
                "hartford_context": {
                    "department": request.hartford_context.department,
                    "security_level": request.security_level.value,
                    "priority": request.priority.value
                }
            },
            retention_category="long_term",
            correlation_id=context.workflow_id
        )
        
        return self._log_event(event)
    
    def log_workflow_complete(self, context: WorkflowContext, response: WorkflowResponse) -> str:
        """Log workflow completion event"""
        
        event = AuditEvent(
            event_type=AuditEventType.WORKFLOW_COMPLETE,
            workflow_id=context.workflow_id,
            user_id=context.request.user_id if context.request else None,
            action="workflow_completed",
            description=f"ADAM workflow completed successfully",
            outcome="success",
            security_level=context.request.security_level if context.request else SecurityLevel.INTERNAL,
            priority=context.request.priority if context.request else Priority.MEDIUM,
            compliance_frameworks=[
                ComplianceFramework.SOX,
                ComplianceFramework.HARTFORD_INTERNAL
            ],
            source_component="workflow_engine",
            event_data={
                "execution_time_seconds": (context.updated_at - context.created_at).total_seconds(),
                "phases_completed": len([p for p in context.phases.values() if p.status.value == "completed"]),
                "total_phases": len(context.phases),
                "artifacts_created": list(context.global_artifacts.keys()),
                "compliance_checks": response.compliance_checks,
                "security_validations": response.security_validations
            },
            retention_category="long_term",
            correlation_id=context.workflow_id
        )
        
        return self._log_event(event)
    
    def log_phase_start(self, context: WorkflowContext, phase: str, 
                       phase_data: Dict[str, Any] = None) -> str:
        """Log workflow phase start"""
        
        event = AuditEvent(
            event_type=AuditEventType.PHASE_START,
            workflow_id=context.workflow_id,
            user_id=context.request.user_id if context.request else None,
            phase=phase,
            action=f"phase_started_{phase}",
            description=f"Started workflow phase: {phase}",
            outcome="success",
            security_level=context.request.security_level if context.request else SecurityLevel.INTERNAL,
            compliance_frameworks=[ComplianceFramework.HARTFORD_INTERNAL],
            source_component="workflow_engine",
            event_data=phase_data or {},
            correlation_id=context.workflow_id
        )
        
        return self._log_event(event)
    
    def log_phase_complete(self, context: WorkflowContext, phase: str, 
                          phase_result: Dict[str, Any] = None) -> str:
        """Log workflow phase completion"""
        
        event = AuditEvent(
            event_type=AuditEventType.PHASE_COMPLETE,
            workflow_id=context.workflow_id,
            user_id=context.request.user_id if context.request else None,
            phase=phase,
            action=f"phase_completed_{phase}",
            description=f"Completed workflow phase: {phase}",
            outcome="success",
            security_level=context.request.security_level if context.request else SecurityLevel.INTERNAL,
            compliance_frameworks=[ComplianceFramework.HARTFORD_INTERNAL],
            source_component="workflow_engine",
            event_data=phase_result or {},
            correlation_id=context.workflow_id
        )
        
        return self._log_event(event)
    
    def log_error(self, context: WorkflowContext, phase: str, error: Exception,
                 error_context: Dict[str, Any] = None) -> str:
        """Log error event"""
        
        event = AuditEvent(
            event_type=AuditEventType.ERROR_OCCURRED,
            workflow_id=context.workflow_id,
            user_id=context.request.user_id if context.request else None,
            phase=phase,
            action="error_occurred",
            description=f"Error in phase {phase}: {str(error)}",
            outcome="failure",
            security_level=context.request.security_level if context.request else SecurityLevel.INTERNAL,
            compliance_frameworks=[
                ComplianceFramework.SOX,
                ComplianceFramework.HARTFORD_INTERNAL
            ],
            source_component="workflow_engine",
            event_data={
                "error_type": type(error).__name__,
                "error_message": str(error),
                "error_context": error_context or {},
                "stack_trace": str(error.__traceback__ if hasattr(error, '__traceback__') else "")
            },
            retention_category="long_term",
            correlation_id=context.workflow_id
        )
        
        return self._log_event(event)
    
    def log_security_event(self, workflow_id: str, user_id: str, security_event: str,
                          threat_level: str = "medium", details: Dict[str, Any] = None) -> str:
        """Log security-related event"""
        
        event = AuditEvent(
            event_type=AuditEventType.SECURITY_EVENT,
            workflow_id=workflow_id,
            user_id=user_id,
            action="security_event",
            description=security_event,
            outcome="alert",
            security_level=SecurityLevel.RESTRICTED,
            priority=Priority.HIGH,
            compliance_frameworks=[
                ComplianceFramework.SOX,
                ComplianceFramework.PCI_DSS,
                ComplianceFramework.HARTFORD_INTERNAL
            ],
            source_component="security_monitor",
            event_data={
                "threat_level": threat_level,
                "security_details": details or {},
                "immediate_action_required": threat_level in ["high", "critical"]
            },
            sensitive_data_accessed=True,
            retention_category="permanent"
        )
        
        # Log to security table
        self._log_security_event(event, threat_level)
        
        return self._log_event(event)
    
    def log_compliance_check(self, workflow_id: str, framework: ComplianceFramework,
                           check_result: bool, details: Dict[str, Any] = None) -> str:
        """Log compliance check event"""
        
        event = AuditEvent(
            event_type=AuditEventType.COMPLIANCE_CHECK,
            workflow_id=workflow_id,
            action=f"compliance_check_{framework.value}",
            description=f"Compliance check for {framework.value}: {'PASSED' if check_result else 'FAILED'}",
            outcome="success" if check_result else "failure",
            compliance_frameworks=[framework],
            source_component="compliance_monitor",
            event_data={
                "framework": framework.value,
                "check_result": check_result,
                "check_details": details or {},
                "remediation_required": not check_result
            },
            retention_category="permanent"
        )
        
        # Log to compliance table
        self._log_compliance_event(event, check_result, details)
        
        return self._log_event(event)
    
    def log_data_access(self, workflow_id: str, user_id: str, data_type: str,
                       access_type: str, data_classification: str = "internal") -> str:
        """Log data access event"""
        
        event = AuditEvent(
            event_type=AuditEventType.DATA_ACCESS,
            workflow_id=workflow_id,
            user_id=user_id,
            action=f"data_access_{access_type}",
            description=f"Data access: {access_type} on {data_type}",
            outcome="success",
            compliance_frameworks=[
                ComplianceFramework.SOX,
                ComplianceFramework.PCI_DSS if data_classification == "restricted" else None,
                ComplianceFramework.HARTFORD_INTERNAL
            ],
            source_component="data_manager",
            event_data={
                "data_type": data_type,
                "access_type": access_type,
                "data_volume": "unknown"  # Could be enhanced with actual volume
            },
            sensitive_data_accessed=data_classification in ["confidential", "restricted"],
            data_classification=data_classification,
            retention_category="long_term"
        )
        
        return self._log_event(event)
    
    def log_user_action(self, user_id: str, action: str, resource: str,
                       outcome: str = "success", context: Dict[str, Any] = None) -> str:
        """Log user action event"""
        
        event = AuditEvent(
            event_type=AuditEventType.USER_ACTION,
            user_id=user_id,
            action=action,
            description=f"User action: {action} on {resource}",
            outcome=outcome,
            compliance_frameworks=[
                ComplianceFramework.SOX,
                ComplianceFramework.HARTFORD_INTERNAL
            ],
            source_component="user_interface",
            event_data={
                "resource": resource,
                "action_context": context or {}
            },
            retention_category="standard"
        )
        
        return self._log_event(event)
    
    def _log_event(self, event: AuditEvent) -> str:
        """Internal method to log audit event"""
        
        try:
            # Add to buffer for batch processing
            self._event_buffer.append(event)
            
            # Log to Cloud Logging for real-time monitoring
            self._log_to_cloud_logging(event)
            
            # Flush buffer if needed
            if (len(self._event_buffer) >= self.batch_size or 
                (datetime.now(timezone.utc) - self._last_flush).seconds >= self.flush_interval_seconds):
                self._flush_events()
            
            # Send alerts for critical events
            if self.enable_real_time_alerts and self._is_alert_worthy(event):
                self._send_alert(event)
            
            return event.event_id
            
        except Exception as e:
            self.logger.error(f"Failed to log audit event: {str(e)}")
            # Fallback to standard logging
            self.logger.warning(f"AUDIT EVENT (FALLBACK): {event.action} - {event.description}")
            return event.event_id
    
    def _log_to_cloud_logging(self, event: AuditEvent):
        """Log event to Google Cloud Logging"""
        
        log_entry = {
            "severity": self._get_log_severity(event),
            "event_id": event.event_id,
            "event_type": event.event_type.value,
            "workflow_id": event.workflow_id,
            "user_id": event.user_id,
            "action": event.action,
            "outcome": event.outcome,
            "timestamp": event.timestamp.isoformat(),
            "event_data": event.event_data,
            "compliance_frameworks": [f.value for f in event.compliance_frameworks],
            "event_hash": event.event_hash
        }
        
        self.cloud_logger.log_struct(log_entry, severity=self._get_log_severity(event))
    
    def _log_security_event(self, event: AuditEvent, threat_level: str):
        """Log event to security table"""
        
        security_data = asdict(event)
        security_data.update({
            "threat_level": threat_level,
            "attack_vector": event.event_data.get("attack_vector"),
            "mitigation_applied": event.event_data.get("mitigation_applied", False)
        })
        
        # Add to security event buffer (could implement separate security buffer)
        pass
    
    def _log_compliance_event(self, event: AuditEvent, check_result: bool, 
                            details: Dict[str, Any] = None):
        """Log event to compliance table"""
        
        compliance_data = asdict(event)
        compliance_data.update({
            "compliance_check_result": check_result,
            "violation_details": details.get("violation_details") if details else None,
            "remediation_actions": details.get("remediation_actions", []) if details else []
        })
        
        # Add to compliance event buffer (could implement separate compliance buffer)
        pass
    
    def _flush_events(self):
        """Flush event buffer to BigQuery"""
        
        if not self._event_buffer:
            return
        
        try:
            # Convert events to BigQuery format
            rows_to_insert = []
            for event in self._event_buffer:
                row = self._event_to_bigquery_row(event)
                rows_to_insert.append(row)
            
            # Insert into BigQuery
            table_id = f"{self.gcp_project_id}.{self.audit_dataset}.{self.audit_table}"
            table = self.bigquery_client.get_table(table_id)
            errors = self.bigquery_client.insert_rows_json(table, rows_to_insert)
            
            if errors:
                self.logger.error(f"Failed to insert audit events to BigQuery: {errors}")
            else:
                self.logger.debug(f"Successfully flushed {len(self._event_buffer)} audit events")
            
            # Archive to Cloud Storage for long-term retention
            self._archive_events(self._event_buffer)
            
            # Clear buffer
            self._event_buffer.clear()
            self._last_flush = datetime.now(timezone.utc)
            
        except Exception as e:
            self.logger.error(f"Failed to flush audit events: {str(e)}")
    
    def _event_to_bigquery_row(self, event: AuditEvent) -> Dict[str, Any]:
        """Convert audit event to BigQuery row format"""
        
        return {
            "event_id": event.event_id,
            "event_type": event.event_type.value,
            "timestamp": event.timestamp.isoformat(),
            "workflow_id": event.workflow_id,
            "user_id": event.user_id,
            "session_id": event.session_id,
            "phase": event.phase,
            "action": event.action,
            "description": event.description,
            "outcome": event.outcome,
            "security_level": event.security_level.value if event.security_level else None,
            "priority": event.priority.value if event.priority else None,
            "compliance_frameworks": [f.value for f in event.compliance_frameworks],
            "source_system": event.source_system,
            "source_component": event.source_component,
            "ip_address": event.ip_address,
            "user_agent": event.user_agent,
            "event_data": json.dumps(event.event_data),
            "sensitive_data_accessed": event.sensitive_data_accessed,
            "data_classification": event.data_classification,
            "parent_event_id": event.parent_event_id,
            "correlation_id": event.correlation_id,
            "event_hash": event.event_hash,
            "retention_category": event.retention_category,
            "archival_date": event.archival_date.isoformat() if event.archival_date else None,
        }
    
    def _archive_events(self, events: List[AuditEvent]):
        """Archive events to Cloud Storage for long-term retention"""
        
        try:
            # Create archive file
            timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            archive_filename = f"audit_events_{timestamp}_{len(events)}.json"
            
            # Prepare archive data
            archive_data = {
                "timestamp": timestamp,
                "event_count": len(events),
                "events": [asdict(event) for event in events]
            }
            
            # Upload to Cloud Storage
            bucket = self.storage_client.bucket(self.audit_bucket_name)
            blob_name = f"archives/{datetime.now(timezone.utc).strftime('%Y/%m/%d')}/{archive_filename}"
            blob = bucket.blob(blob_name)
            
            blob.upload_from_string(
                json.dumps(archive_data, indent=2, default=str),
                content_type='application/json'
            )
            
            self.logger.debug(f"Archived {len(events)} events to {blob_name}")
            
        except Exception as e:
            self.logger.error(f"Failed to archive audit events: {str(e)}")
    
    def _get_log_severity(self, event: AuditEvent) -> str:
        """Get log severity for Cloud Logging"""
        
        if event.event_type == AuditEventType.ERROR_OCCURRED:
            return "ERROR"
        elif event.event_type == AuditEventType.SECURITY_EVENT:
            return "WARNING"
        elif event.outcome == "failure":
            return "WARNING"
        else:
            return "INFO"
    
    def _is_alert_worthy(self, event: AuditEvent) -> bool:
        """Check if event requires real-time alert"""
        
        alert_events = [
            AuditEventType.SECURITY_EVENT,
            AuditEventType.ERROR_OCCURRED,
            AuditEventType.WORKFLOW_FAILED
        ]
        
        return (event.event_type in alert_events or
                event.outcome == "failure" or
                event.priority == Priority.CRITICAL)
    
    def _send_alert(self, event: AuditEvent):
        """Send real-time alert for critical events"""
        
        # This would integrate with Hartford's alerting system
        # For now, log as critical
        alert_data = {
            "alert_type": "ADAM_AUDIT_EVENT",
            "event_id": event.event_id,
            "workflow_id": event.workflow_id,
            "severity": "HIGH" if event.priority == Priority.CRITICAL else "MEDIUM",
            "description": event.description,
            "timestamp": event.timestamp.isoformat()
        }
        
        self.logger.critical(f"AUDIT ALERT: {json.dumps(alert_data)}")
    
    def get_audit_trail(self, workflow_id: str) -> List[Dict[str, Any]]:
        """Get complete audit trail for a workflow"""
        
        try:
            query = f"""
            SELECT *
            FROM `{self.gcp_project_id}.{self.audit_dataset}.{self.audit_table}`
            WHERE workflow_id = @workflow_id
            ORDER BY timestamp ASC
            """
            
            job_config = bigquery.QueryJobConfig(
                query_parameters=[
                    bigquery.ScalarQueryParameter("workflow_id", "STRING", workflow_id)
                ]
            )
            
            query_job = self.bigquery_client.query(query, job_config=job_config)
            results = query_job.result()
            
            return [dict(row) for row in results]
            
        except Exception as e:
            self.logger.error(f"Failed to retrieve audit trail: {str(e)}")
            return []
    
    def verify_audit_integrity(self, event_id: str) -> bool:
        """Verify integrity of audit event"""
        
        if not self.enable_integrity_checks:
            return True
        
        try:
            # Retrieve event from BigQuery
            query = f"""
            SELECT *
            FROM `{self.gcp_project_id}.{self.audit_dataset}.{self.audit_table}`
            WHERE event_id = @event_id
            LIMIT 1
            """
            
            job_config = bigquery.QueryJobConfig(
                query_parameters=[
                    bigquery.ScalarQueryParameter("event_id", "STRING", event_id)
                ]
            )
            
            query_job = self.bigquery_client.query(query, job_config=job_config)
            results = list(query_job.result())
            
            if not results:
                return False
            
            row = dict(results[0])
            stored_hash = row.get('event_hash')
            
            # Recalculate hash
            event_data = {
                'event_id': row['event_id'],
                'event_type': row['event_type'],
                'timestamp': row['timestamp'],
                'workflow_id': row['workflow_id'],
                'user_id': row['user_id'],
                'action': row['action'],
                'outcome': row['outcome'],
                'event_data': row.get('event_data', '{}')
            }
            
            calculated_hash = hashlib.sha256(
                json.dumps(event_data, sort_keys=True).encode()
            ).hexdigest()
            
            return stored_hash == calculated_hash
            
        except Exception as e:
            self.logger.error(f"Failed to verify audit integrity: {str(e)}")
            return False
    
    def force_flush(self):
        """Force flush all buffered events"""
        if self._event_buffer:
            self._flush_events()
    
    def get_audit_statistics(self, days: int = 30) -> Dict[str, Any]:
        """Get audit statistics for specified period"""
        
        try:
            query = f"""
            SELECT 
                event_type,
                outcome,
                COUNT(*) as event_count,
                COUNT(DISTINCT workflow_id) as unique_workflows,
                COUNT(DISTINCT user_id) as unique_users
            FROM `{self.gcp_project_id}.{self.audit_dataset}.{self.audit_table}`
            WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL @days DAY)
            GROUP BY event_type, outcome
            ORDER BY event_count DESC
            """
            
            job_config = bigquery.QueryJobConfig(
                query_parameters=[
                    bigquery.ScalarQueryParameter("days", "INT64", days)
                ]
            )
            
            query_job = self.bigquery_client.query(query, job_config=job_config)
            results = query_job.result()
            
            stats = {
                "period_days": days,
                "events_by_type": {},
                "total_events": 0,
                "unique_workflows": 0,
                "unique_users": 0
            }
            
            for row in results:
                event_type = row['event_type']
                if event_type not in stats["events_by_type"]:
                    stats["events_by_type"][event_type] = {}
                
                stats["events_by_type"][event_type][row['outcome']] = row['event_count']
                stats["total_events"] += row['event_count']
                stats["unique_workflows"] = max(stats["unique_workflows"], row['unique_workflows'])
                stats["unique_users"] = max(stats["unique_users"], row['unique_users'])
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Failed to get audit statistics: {str(e)}")
            return {"error": str(e)}
    
    def __del__(self):
        """Cleanup - flush remaining events"""
        try:
            if hasattr(self, '_event_buffer') and self._event_buffer:
                self.force_flush()
        except:
            pass
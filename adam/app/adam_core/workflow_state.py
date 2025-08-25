"""
ADAM Workflow State Manager

Maintains workflow state, checkpoints, and recovery for Hartford Insurance
"""

import json
import pickle
import logging
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import hashlib
import gzip
from google.cloud import storage
from google.cloud import firestore

from .models import (
    WorkflowContext, WorkflowStatus, WorkflowPhase, PhaseStatus,
    ADAMError, ErrorCodes, TelemetryEvent
)

class CheckpointType(Enum):
    """Types of workflow checkpoints"""
    PHASE_START = "phase_start"
    PHASE_COMPLETE = "phase_complete"
    MANUAL = "manual"
    AUTO_SAVE = "auto_save"
    ERROR_RECOVERY = "error_recovery"

class StateStorageType(Enum):
    """State storage backend types"""
    FIRESTORE = "firestore"
    GCS = "gcs"
    MEMORY = "memory"

@dataclass
class WorkflowCheckpoint:
    """Workflow checkpoint data"""
    checkpoint_id: str
    workflow_id: str
    checkpoint_type: CheckpointType
    timestamp: datetime
    phase: str
    state_snapshot: Dict[str, Any]
    artifacts_snapshot: Dict[str, Any]
    context_hash: str
    recovery_actions: List[Dict[str, Any]]
    size_bytes: int
    
class WorkflowStateManager:
    """
    Manages workflow state, checkpoints, and recovery for ADAM
    Provides Hartford Insurance compliant state management
    """
    
    def __init__(self, gcp_project_id: str, storage_type: StateStorageType = StateStorageType.FIRESTORE):
        self.gcp_project_id = gcp_project_id
        self.storage_type = storage_type
        self.logger = logging.getLogger('adam.workflow_state')
        
        # Initialize storage backends
        self._init_storage()
        
        # State management settings
        self.max_checkpoints_per_workflow = 50
        self.checkpoint_retention_days = 30
        self.auto_save_interval_minutes = 15
        self.compression_enabled = True
        
        # In-memory cache for active workflows
        self._active_workflows: Dict[str, WorkflowContext] = {}
        self._checkpoint_cache: Dict[str, List[WorkflowCheckpoint]] = {}
        
        self.logger.info(f"ADAM Workflow State Manager initialized with {storage_type.value} backend")
    
    def _init_storage(self):
        """Initialize storage backends"""
        try:
            if self.storage_type == StateStorageType.FIRESTORE:
                self.firestore_client = firestore.Client(project=self.gcp_project_id)
                self.workflows_collection = self.firestore_client.collection('adam_workflows')
                self.checkpoints_collection = self.firestore_client.collection('adam_checkpoints')
            
            if self.storage_type in [StateStorageType.GCS, StateStorageType.FIRESTORE]:
                self.storage_client = storage.Client(project=self.gcp_project_id)
                self.state_bucket_name = f"adam-workflow-state-{self.gcp_project_id}"
                self._ensure_bucket_exists()
                
        except Exception as e:
            self.logger.error(f"Failed to initialize state storage: {str(e)}")
            raise
    
    def _ensure_bucket_exists(self):
        """Ensure GCS bucket exists for state storage"""
        try:
            bucket = self.storage_client.bucket(self.state_bucket_name)
            if not bucket.exists():
                bucket = self.storage_client.create_bucket(
                    self.state_bucket_name,
                    location="US"
                )
                self.logger.info(f"Created state storage bucket: {self.state_bucket_name}")
        except Exception as e:
            self.logger.warning(f"Could not verify/create state bucket: {str(e)}")
    
    def save_workflow_state(self, context: WorkflowContext) -> None:
        """
        Save complete workflow state
        
        Args:
            context: Workflow context to save
        """
        try:
            self.logger.debug(f"Saving workflow state for {context.workflow_id}")
            
            # Update cache
            self._active_workflows[context.workflow_id] = context
            
            # Save to persistent storage
            if self.storage_type == StateStorageType.FIRESTORE:
                self._save_to_firestore(context)
            elif self.storage_type == StateStorageType.GCS:
                self._save_to_gcs(context)
            
            # Update telemetry
            self._record_state_event(context, "state_saved")
            
            self.logger.debug(f"Workflow state saved successfully for {context.workflow_id}")
            
        except Exception as e:
            self.logger.error(f"Failed to save workflow state for {context.workflow_id}: {str(e)}")
            raise ADAMError(
                error_type="STATE_SAVE_FAILED",
                error_code=ErrorCodes.WORKFLOW_PHASE_FAILED,
                message=f"Failed to save workflow state: {str(e)}",
                phase="state_management",
                recoverable=True,
                suggested_actions=["Retry state save", "Check storage connectivity"]
            )
    
    def load_workflow_state(self, workflow_id: str) -> Optional[WorkflowContext]:
        """
        Load workflow state by ID
        
        Args:
            workflow_id: Workflow identifier
            
        Returns:
            WorkflowContext if found, None otherwise
        """
        try:
            self.logger.debug(f"Loading workflow state for {workflow_id}")
            
            # Check cache first
            if workflow_id in self._active_workflows:
                return self._active_workflows[workflow_id]
            
            # Load from persistent storage
            context = None
            if self.storage_type == StateStorageType.FIRESTORE:
                context = self._load_from_firestore(workflow_id)
            elif self.storage_type == StateStorageType.GCS:
                context = self._load_from_gcs(workflow_id)
            
            if context:
                # Update cache
                self._active_workflows[workflow_id] = context
                self._record_state_event(context, "state_loaded")
                self.logger.debug(f"Workflow state loaded successfully for {workflow_id}")
            
            return context
            
        except Exception as e:
            self.logger.error(f"Failed to load workflow state for {workflow_id}: {str(e)}")
            return None
    
    def create_checkpoint(self, context: WorkflowContext, 
                         checkpoint_type: CheckpointType = CheckpointType.MANUAL,
                         recovery_actions: List[Dict[str, Any]] = None) -> str:
        """
        Create workflow checkpoint
        
        Args:
            context: Current workflow context
            checkpoint_type: Type of checkpoint
            recovery_actions: Actions for recovery
            
        Returns:
            Checkpoint ID
        """
        try:
            checkpoint_id = f"{context.workflow_id}_{checkpoint_type.value}_{int(datetime.utcnow().timestamp())}"
            
            # Create state snapshot
            state_snapshot = self._create_state_snapshot(context)
            artifacts_snapshot = dict(context.global_artifacts)
            
            # Calculate context hash for integrity
            context_hash = self._calculate_context_hash(context)
            
            # Serialize and compress if enabled
            state_data = self._serialize_state(state_snapshot)
            artifacts_data = self._serialize_state(artifacts_snapshot)
            
            checkpoint = WorkflowCheckpoint(
                checkpoint_id=checkpoint_id,
                workflow_id=context.workflow_id,
                checkpoint_type=checkpoint_type,
                timestamp=datetime.utcnow(),
                phase=context.current_phase,
                state_snapshot=state_data if isinstance(state_data, dict) else {},
                artifacts_snapshot=artifacts_data if isinstance(artifacts_data, dict) else {},
                context_hash=context_hash,
                recovery_actions=recovery_actions or [],
                size_bytes=len(json.dumps(state_data)) + len(json.dumps(artifacts_data))
            )
            
            # Save checkpoint
            self._save_checkpoint(checkpoint)
            
            # Update checkpoint cache
            if context.workflow_id not in self._checkpoint_cache:
                self._checkpoint_cache[context.workflow_id] = []
            self._checkpoint_cache[context.workflow_id].append(checkpoint)
            
            # Cleanup old checkpoints
            self._cleanup_old_checkpoints(context.workflow_id)
            
            # Add checkpoint to context
            context.checkpoints.append({
                'checkpoint_id': checkpoint_id,
                'timestamp': checkpoint.timestamp.isoformat(),
                'phase': checkpoint.phase,
                'type': checkpoint_type.value
            })
            
            self.logger.info(f"Created checkpoint {checkpoint_id} for workflow {context.workflow_id}")
            return checkpoint_id
            
        except Exception as e:
            self.logger.error(f"Failed to create checkpoint: {str(e)}")
            raise ADAMError(
                error_type="CHECKPOINT_CREATION_FAILED",
                error_code=ErrorCodes.WORKFLOW_PHASE_FAILED,
                message=f"Failed to create checkpoint: {str(e)}",
                phase="checkpoint",
                recoverable=True
            )
    
    def restore_from_checkpoint(self, workflow_id: str, 
                               checkpoint_id: Optional[str] = None) -> Optional[WorkflowContext]:
        """
        Restore workflow from checkpoint
        
        Args:
            workflow_id: Workflow identifier
            checkpoint_id: Specific checkpoint (latest if None)
            
        Returns:
            Restored WorkflowContext
        """
        try:
            self.logger.info(f"Restoring workflow {workflow_id} from checkpoint {checkpoint_id or 'latest'}")
            
            # Get checkpoints for workflow
            checkpoints = self._get_workflow_checkpoints(workflow_id)
            if not checkpoints:
                self.logger.warning(f"No checkpoints found for workflow {workflow_id}")
                return None
            
            # Select checkpoint
            if checkpoint_id:
                checkpoint = next((cp for cp in checkpoints if cp.checkpoint_id == checkpoint_id), None)
                if not checkpoint:
                    self.logger.error(f"Checkpoint {checkpoint_id} not found")
                    return None
            else:
                # Use latest checkpoint
                checkpoint = max(checkpoints, key=lambda cp: cp.timestamp)
            
            # Restore state from checkpoint
            context = self._restore_context_from_checkpoint(checkpoint)
            
            if context:
                # Verify integrity
                if not self._verify_checkpoint_integrity(context, checkpoint):
                    self.logger.error(f"Checkpoint integrity verification failed for {checkpoint_id}")
                    return None
                
                # Update cache
                self._active_workflows[workflow_id] = context
                
                # Record recovery event
                self._record_state_event(context, "state_restored", {
                    'checkpoint_id': checkpoint.checkpoint_id,
                    'restored_phase': checkpoint.phase
                })
                
                self.logger.info(f"Successfully restored workflow {workflow_id} from checkpoint {checkpoint.checkpoint_id}")
            
            return context
            
        except Exception as e:
            self.logger.error(f"Failed to restore from checkpoint: {str(e)}")
            raise ADAMError(
                error_type="CHECKPOINT_RESTORE_FAILED",
                error_code=ErrorCodes.WORKFLOW_ROLLBACK_FAILED,
                message=f"Failed to restore from checkpoint: {str(e)}",
                phase="recovery",
                recoverable=False
            )
    
    def get_workflow_history(self, workflow_id: str) -> List[Dict[str, Any]]:
        """
        Get complete workflow execution history
        
        Args:
            workflow_id: Workflow identifier
            
        Returns:
            List of history events
        """
        try:
            history = []
            
            # Get workflow state
            context = self.load_workflow_state(workflow_id)
            if not context:
                return history
            
            # Add workflow events from audit trail
            for event in context.audit_trail:
                history.append({
                    'timestamp': event.get('timestamp'),
                    'event_type': 'workflow_event',
                    'phase': event.get('phase', ''),
                    'description': event.get('description', ''),
                    'details': event.get('details', {})
                })
            
            # Add checkpoint events
            checkpoints = self._get_workflow_checkpoints(workflow_id)
            for checkpoint in checkpoints:
                history.append({
                    'timestamp': checkpoint.timestamp.isoformat(),
                    'event_type': 'checkpoint',
                    'phase': checkpoint.phase,
                    'description': f'Checkpoint created: {checkpoint.checkpoint_type.value}',
                    'details': {
                        'checkpoint_id': checkpoint.checkpoint_id,
                        'size_bytes': checkpoint.size_bytes
                    }
                })
            
            # Sort by timestamp
            history.sort(key=lambda x: x['timestamp'])
            
            return history
            
        except Exception as e:
            self.logger.error(f"Failed to get workflow history: {str(e)}")
            return []
    
    def cleanup_workflow_state(self, workflow_id: str) -> None:
        """
        Clean up workflow state and checkpoints
        
        Args:
            workflow_id: Workflow identifier
        """
        try:
            self.logger.info(f"Cleaning up workflow state for {workflow_id}")
            
            # Remove from cache
            self._active_workflows.pop(workflow_id, None)
            self._checkpoint_cache.pop(workflow_id, None)
            
            # Clean up persistent storage
            if self.storage_type == StateStorageType.FIRESTORE:
                self._cleanup_firestore_state(workflow_id)
            elif self.storage_type == StateStorageType.GCS:
                self._cleanup_gcs_state(workflow_id)
            
            self.logger.info(f"Workflow state cleaned up for {workflow_id}")
            
        except Exception as e:
            self.logger.error(f"Failed to cleanup workflow state: {str(e)}")
    
    def get_active_workflows(self) -> List[str]:
        """Get list of active workflow IDs"""
        return list(self._active_workflows.keys())
    
    def get_workflow_status(self, workflow_id: str) -> Optional[WorkflowStatus]:
        """Get current workflow status"""
        context = self.load_workflow_state(workflow_id)
        return context.status if context else None
    
    # Private methods for storage backend operations
    
    def _save_to_firestore(self, context: WorkflowContext):
        """Save workflow state to Firestore"""
        doc_data = {
            'workflow_id': context.workflow_id,
            'status': context.status.value,
            'workflow_type': context.workflow_type.value if context.workflow_type else None,
            'current_phase': context.current_phase,
            'created_at': context.created_at,
            'updated_at': context.updated_at,
            'context_data': self._serialize_state(asdict(context)),
            'hartford_metadata': {
                'user_id': context.request.user_id if context.request else None,
                'security_level': context.request.security_level.value if context.request else None,
                'priority': context.request.priority.value if context.request else None
            }
        }
        
        self.workflows_collection.document(context.workflow_id).set(doc_data, merge=True)
    
    def _load_from_firestore(self, workflow_id: str) -> Optional[WorkflowContext]:
        """Load workflow state from Firestore"""
        doc = self.workflows_collection.document(workflow_id).get()
        if not doc.exists:
            return None
        
        data = doc.to_dict()
        context_data = self._deserialize_state(data.get('context_data', {}))
        
        # Reconstruct WorkflowContext from serialized data
        return self._reconstruct_context(context_data)
    
    def _save_to_gcs(self, context: WorkflowContext):
        """Save workflow state to GCS"""
        bucket = self.storage_client.bucket(self.state_bucket_name)
        blob_name = f"workflows/{context.workflow_id}/state.json"
        blob = bucket.blob(blob_name)
        
        state_data = self._serialize_state(asdict(context))
        data_json = json.dumps(state_data, indent=2, default=str)
        
        if self.compression_enabled:
            data_json = gzip.compress(data_json.encode('utf-8'))
        
        blob.upload_from_string(data_json, content_type='application/json')
    
    def _load_from_gcs(self, workflow_id: str) -> Optional[WorkflowContext]:
        """Load workflow state from GCS"""
        bucket = self.storage_client.bucket(self.state_bucket_name)
        blob_name = f"workflows/{workflow_id}/state.json"
        blob = bucket.blob(blob_name)
        
        if not blob.exists():
            return None
        
        data = blob.download_as_text()
        if self.compression_enabled:
            data = gzip.decompress(data).decode('utf-8')
        
        context_data = json.loads(data)
        return self._reconstruct_context(context_data)
    
    def _save_checkpoint(self, checkpoint: WorkflowCheckpoint):
        """Save checkpoint to persistent storage"""
        if self.storage_type == StateStorageType.FIRESTORE:
            checkpoint_data = asdict(checkpoint)
            checkpoint_data['timestamp'] = checkpoint.timestamp
            self.checkpoints_collection.document(checkpoint.checkpoint_id).set(checkpoint_data)
        elif self.storage_type == StateStorageType.GCS:
            bucket = self.storage_client.bucket(self.state_bucket_name)
            blob_name = f"checkpoints/{checkpoint.workflow_id}/{checkpoint.checkpoint_id}.json"
            blob = bucket.blob(blob_name)
            
            checkpoint_data = asdict(checkpoint)
            data_json = json.dumps(checkpoint_data, indent=2, default=str)
            
            if self.compression_enabled:
                data_json = gzip.compress(data_json.encode('utf-8'))
            
            blob.upload_from_string(data_json, content_type='application/json')
    
    def _get_workflow_checkpoints(self, workflow_id: str) -> List[WorkflowCheckpoint]:
        """Get all checkpoints for a workflow"""
        # Check cache first
        if workflow_id in self._checkpoint_cache:
            return self._checkpoint_cache[workflow_id]
        
        checkpoints = []
        
        if self.storage_type == StateStorageType.FIRESTORE:
            docs = self.checkpoints_collection.where('workflow_id', '==', workflow_id).stream()
            for doc in docs:
                data = doc.to_dict()
                checkpoint = WorkflowCheckpoint(**data)
                checkpoints.append(checkpoint)
        
        elif self.storage_type == StateStorageType.GCS:
            bucket = self.storage_client.bucket(self.state_bucket_name)
            prefix = f"checkpoints/{workflow_id}/"
            blobs = bucket.list_blobs(prefix=prefix)
            
            for blob in blobs:
                try:
                    data = blob.download_as_text()
                    if self.compression_enabled:
                        data = gzip.decompress(data).decode('utf-8')
                    
                    checkpoint_data = json.loads(data)
                    checkpoint = WorkflowCheckpoint(**checkpoint_data)
                    checkpoints.append(checkpoint)
                except Exception as e:
                    self.logger.warning(f"Failed to load checkpoint {blob.name}: {str(e)}")
        
        # Update cache
        self._checkpoint_cache[workflow_id] = checkpoints
        return checkpoints
    
    def _create_state_snapshot(self, context: WorkflowContext) -> Dict[str, Any]:
        """Create state snapshot for checkpoint"""
        return {
            'workflow_id': context.workflow_id,
            'workflow_type': context.workflow_type.value if context.workflow_type else None,
            'status': context.status.value,
            'current_phase': context.current_phase,
            'phases': {name: asdict(phase) for name, phase in context.phases.items()},
            'global_artifacts': context.global_artifacts,
            'errors': context.errors,
            'execution_metrics': context.execution_metrics,
            'created_at': context.created_at.isoformat(),
            'updated_at': context.updated_at.isoformat()
        }
    
    def _serialize_state(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Serialize state data for storage"""
        # Handle datetime objects and other non-serializable types
        def convert_value(obj):
            if isinstance(obj, datetime):
                return obj.isoformat()
            elif hasattr(obj, '__dict__'):
                return asdict(obj) if hasattr(obj, '__dataclass_fields__') else str(obj)
            return obj
        
        return json.loads(json.dumps(state, default=convert_value))
    
    def _deserialize_state(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Deserialize state data from storage"""
        return state  # Basic implementation - could add datetime parsing
    
    def _reconstruct_context(self, context_data: Dict[str, Any]) -> WorkflowContext:
        """Reconstruct WorkflowContext from serialized data"""
        # This is a simplified reconstruction - in practice, you'd need
        # more sophisticated deserialization logic
        context = WorkflowContext()
        
        # Update with loaded data
        for key, value in context_data.items():
            if hasattr(context, key):
                setattr(context, key, value)
        
        return context
    
    def _calculate_context_hash(self, context: WorkflowContext) -> str:
        """Calculate hash of workflow context for integrity checking"""
        context_str = json.dumps(asdict(context), sort_keys=True, default=str)
        return hashlib.md5(context_str.encode()).hexdigest()
    
    def _verify_checkpoint_integrity(self, context: WorkflowContext, 
                                   checkpoint: WorkflowCheckpoint) -> bool:
        """Verify checkpoint integrity"""
        current_hash = self._calculate_context_hash(context)
        return current_hash == checkpoint.context_hash
    
    def _restore_context_from_checkpoint(self, checkpoint: WorkflowCheckpoint) -> WorkflowContext:
        """Restore WorkflowContext from checkpoint"""
        # Deserialize the checkpoint state
        state_data = self._deserialize_state(checkpoint.state_snapshot)
        return self._reconstruct_context(state_data)
    
    def _cleanup_old_checkpoints(self, workflow_id: str):
        """Clean up old checkpoints beyond retention limit"""
        checkpoints = self._get_workflow_checkpoints(workflow_id)
        
        if len(checkpoints) > self.max_checkpoints_per_workflow:
            # Sort by timestamp and keep only recent ones
            sorted_checkpoints = sorted(checkpoints, key=lambda cp: cp.timestamp, reverse=True)
            old_checkpoints = sorted_checkpoints[self.max_checkpoints_per_workflow:]
            
            for checkpoint in old_checkpoints:
                self._delete_checkpoint(checkpoint)
        
        # Clean up by retention period
        cutoff_date = datetime.utcnow() - timedelta(days=self.checkpoint_retention_days)
        old_checkpoints = [cp for cp in checkpoints if cp.timestamp < cutoff_date]
        
        for checkpoint in old_checkpoints:
            self._delete_checkpoint(checkpoint)
    
    def _delete_checkpoint(self, checkpoint: WorkflowCheckpoint):
        """Delete a specific checkpoint"""
        try:
            if self.storage_type == StateStorageType.FIRESTORE:
                self.checkpoints_collection.document(checkpoint.checkpoint_id).delete()
            elif self.storage_type == StateStorageType.GCS:
                bucket = self.storage_client.bucket(self.state_bucket_name)
                blob_name = f"checkpoints/{checkpoint.workflow_id}/{checkpoint.checkpoint_id}.json"
                blob = bucket.blob(blob_name)
                if blob.exists():
                    blob.delete()
            
            self.logger.debug(f"Deleted old checkpoint {checkpoint.checkpoint_id}")
        except Exception as e:
            self.logger.warning(f"Failed to delete checkpoint {checkpoint.checkpoint_id}: {str(e)}")
    
    def _cleanup_firestore_state(self, workflow_id: str):
        """Clean up Firestore state for workflow"""
        # Delete workflow document
        self.workflows_collection.document(workflow_id).delete()
        
        # Delete related checkpoints
        checkpoints = self.checkpoints_collection.where('workflow_id', '==', workflow_id).stream()
        for checkpoint in checkpoints:
            checkpoint.reference.delete()
    
    def _cleanup_gcs_state(self, workflow_id: str):
        """Clean up GCS state for workflow"""
        bucket = self.storage_client.bucket(self.state_bucket_name)
        
        # Delete workflow state
        workflow_prefix = f"workflows/{workflow_id}/"
        workflow_blobs = bucket.list_blobs(prefix=workflow_prefix)
        for blob in workflow_blobs:
            blob.delete()
        
        # Delete checkpoints
        checkpoint_prefix = f"checkpoints/{workflow_id}/"
        checkpoint_blobs = bucket.list_blobs(prefix=checkpoint_prefix)
        for blob in checkpoint_blobs:
            blob.delete()
    
    def _record_state_event(self, context: WorkflowContext, event_type: str, 
                           metadata: Dict[str, Any] = None):
        """Record state management event for telemetry"""
        event = TelemetryEvent(
            event_type=f"state_{event_type}",
            workflow_id=context.workflow_id,
            phase=context.current_phase,
            metadata=metadata or {},
            user_id=context.request.user_id if context.request else None,
            security_level=context.request.security_level.value if context.request else None
        )
        
        # Add to audit trail
        context.audit_trail.append(asdict(event))
"""
ADAM Rally Data Models

Enterprise-grade data structures for Rally integration
Hartford Insurance Virtual Teammate System
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, Any, List, Optional, Union
import uuid


class RallyStatus(Enum):
    """Rally work item status values aligned with Hartford workflows"""
    DEFINED = "Defined"
    IN_PROGRESS = "In-Progress" 
    COMPLETED = "Completed"
    ACCEPTED = "Accepted"
    RELEASED = "Released"
    
    # Hartford custom statuses
    READY_FOR_DEV = "Ready for Development"
    CODE_REVIEW = "Code Review"
    TESTING = "Testing"
    UAT = "User Acceptance Testing"
    DEPLOYMENT_READY = "Deployment Ready"


class RallyPriority(Enum):
    """Rally priority levels aligned with Hartford business priorities"""
    CRITICAL = "Critical"
    HIGH = "High" 
    MEDIUM = "Medium"
    LOW = "Low"


class RallyState(Enum):
    """Rally work item states"""
    SUBMITTED = "Submitted"
    OPEN = "Open"
    IN_PROGRESS = "In-Progress"
    COMPLETED = "Completed"
    CLOSED = "Closed"


class RallyType(Enum):
    """Rally artifact types"""
    EPIC = "HierarchicalRequirement"
    FEATURE = "PortfolioItem/Feature" 
    STORY = "HierarchicalRequirement"
    TASK = "Task"
    DEFECT = "Defect"


class ADAMRallyField(Enum):
    """ADAM-specific custom fields in Hartford's Rally instance"""
    ADAM_GENERATED = "c_ADAMGenerated"
    ADAM_WORKFLOW_ID = "c_ADAMWorkflowID"
    ADAM_VERSION = "c_ADAMVersion"
    ADAM_CREATED_BY = "c_ADAMCreatedBy"
    ADAM_COMPLETION_STATUS = "c_ADAMCompletionStatus"
    GITHUB_PR_LINK = "c_GitHubPRLink"
    CODE_REVIEW_STATUS = "c_CodeReviewStatus"


@dataclass
class RallyWorkItem:
    """Base Rally work item with Hartford Insurance compliance"""
    
    # Core Rally fields
    name: str
    description: str
    formatted_id: Optional[str] = None
    object_id: Optional[str] = None
    ref: Optional[str] = None
    
    # Status and priority
    state: RallyState = RallyState.SUBMITTED
    schedule_state: Optional[RallyStatus] = None
    priority: RallyPriority = RallyPriority.MEDIUM
    
    # Hierarchy
    parent_ref: Optional[str] = None
    children: List[str] = field(default_factory=list)
    
    # Estimation
    plan_estimate: Optional[int] = None
    task_estimate_total: Optional[float] = None
    task_remaining_total: Optional[float] = None
    
    # Ownership and assignment
    owner_ref: Optional[str] = None
    submitted_by_ref: Optional[str] = None
    
    # Project context
    project_ref: Optional[str] = None
    workspace_ref: Optional[str] = None
    
    # Timestamps
    creation_date: Optional[datetime] = None
    last_update_date: Optional[datetime] = None
    
    # ADAM-specific fields
    adam_generated: bool = True
    adam_workflow_id: Optional[str] = None
    adam_version: str = "1.0.0"
    adam_created_by: str = "ADAM Virtual Teammate"
    
    # Hartford compliance
    compliance_validated: bool = False
    security_reviewed: bool = False
    audit_trail: List[Dict[str, Any]] = field(default_factory=list)
    
    # Additional metadata
    tags: List[str] = field(default_factory=list)
    notes: str = ""
    attachments: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_rally_payload(self) -> Dict[str, Any]:
        """Convert to Rally API payload format"""
        payload = {
            "Name": self.name,
            "Description": self.description,
            "State": self.state.value,
            "Priority": self.priority.value,
            "Notes": self.notes
        }
        
        # Add optional fields if present
        if self.schedule_state:
            payload["ScheduleState"] = self.schedule_state.value
        if self.plan_estimate is not None:
            payload["PlanEstimate"] = self.plan_estimate
        if self.parent_ref:
            payload["Parent"] = self.parent_ref
        if self.project_ref:
            payload["Project"] = self.project_ref
        if self.workspace_ref:
            payload["Workspace"] = self.workspace_ref
        if self.owner_ref:
            payload["Owner"] = self.owner_ref
            
        # ADAM custom fields
        payload[ADAMRallyField.ADAM_GENERATED.value] = self.adam_generated
        payload[ADAMRallyField.ADAM_VERSION.value] = self.adam_version
        payload[ADAMRallyField.ADAM_CREATED_BY.value] = self.adam_created_by
        
        if self.adam_workflow_id:
            payload[ADAMRallyField.ADAM_WORKFLOW_ID.value] = self.adam_workflow_id
            
        return payload
    
    @classmethod
    def from_rally_response(cls, rally_data: Dict[str, Any]) -> 'RallyWorkItem':
        """Create instance from Rally API response"""
        return cls(
            name=rally_data.get("Name", ""),
            description=rally_data.get("Description", ""),
            formatted_id=rally_data.get("FormattedID"),
            object_id=rally_data.get("ObjectID"),
            ref=rally_data.get("_ref"),
            state=RallyState(rally_data.get("State", "Submitted")),
            schedule_state=RallyStatus(rally_data.get("ScheduleState")) if rally_data.get("ScheduleState") else None,
            priority=RallyPriority(rally_data.get("Priority", "Medium")),
            plan_estimate=rally_data.get("PlanEstimate"),
            parent_ref=rally_data.get("Parent", {}).get("_ref") if rally_data.get("Parent") else None,
            project_ref=rally_data.get("Project", {}).get("_ref") if rally_data.get("Project") else None,
            workspace_ref=rally_data.get("Workspace", {}).get("_ref") if rally_data.get("Workspace") else None,
            owner_ref=rally_data.get("Owner", {}).get("_ref") if rally_data.get("Owner") else None,
            adam_generated=rally_data.get(ADAMRallyField.ADAM_GENERATED.value, False),
            adam_workflow_id=rally_data.get(ADAMRallyField.ADAM_WORKFLOW_ID.value),
            adam_version=rally_data.get(ADAMRallyField.ADAM_VERSION.value, "1.0.0"),
            notes=rally_data.get("Notes", "")
        )


@dataclass
class RallyEpic(RallyWorkItem):
    """Rally EPIC for Hartford Insurance development projects"""
    
    # Epic-specific fields
    portfolio_item_ref: Optional[str] = None
    theme: Optional[str] = None
    investment_category: str = "Development"
    
    # Hartford business alignment
    business_value: str = ""
    success_criteria: List[str] = field(default_factory=list)
    stakeholders: List[str] = field(default_factory=list)
    
    # Epic sizing
    epic_status: str = "Idea"
    preliminary_estimate: Optional[str] = None
    
    def __post_init__(self):
        """Validate epic after initialization"""
        if not self.name.startswith("[Hartford-ADAM]"):
            self.name = f"[Hartford-ADAM] {self.name}"
        
        # Default Hartford epic tags
        if not self.tags:
            self.tags = ["Hartford", "ADAM-Generated", "Development"]
            
        # Epic-specific validation
        if not self.business_value:
            self.business_value = "Enable Hartford Insurance digital transformation through automated development workflows"
    
    def to_rally_payload(self) -> Dict[str, Any]:
        """Convert to Rally EPIC payload"""
        payload = super().to_rally_payload()
        
        # Epic-specific fields
        payload.update({
            "c_EpicStatus": self.epic_status,
            "c_InvestmentCategory": self.investment_category,
            "c_BusinessValue": self.business_value
        })
        
        if self.portfolio_item_ref:
            payload["PortfolioItem"] = self.portfolio_item_ref
        if self.theme:
            payload["c_Theme"] = self.theme
        if self.preliminary_estimate:
            payload["PreliminaryEstimate"] = self.preliminary_estimate
            
        return payload


@dataclass  
class RallyFeature(RallyWorkItem):
    """Rally Feature within an EPIC"""
    
    # Feature-specific fields
    feature_type: str = "Development"
    acceptance_criteria: List[str] = field(default_factory=list)
    
    # Implementation details
    technical_approach: str = ""
    dependencies: List[str] = field(default_factory=list)
    risks: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        """Validate feature after initialization"""
        if not self.name.startswith("Feature:"):
            self.name = f"Feature: {self.name}"
        
        # Default tags for features
        if not self.tags:
            self.tags = ["Feature", "Hartford", "ADAM-Generated"]
    
    def to_rally_payload(self) -> Dict[str, Any]:
        """Convert to Rally Feature payload"""
        payload = super().to_rally_payload()
        
        # Feature-specific fields
        payload.update({
            "c_FeatureType": self.feature_type,
            "c_TechnicalApproach": self.technical_approach
        })
        
        # Acceptance criteria as notes
        if self.acceptance_criteria:
            criteria_text = "\n".join([f"• {criteria}" for criteria in self.acceptance_criteria])
            payload["Notes"] = f"{payload.get('Notes', '')}\n\nAcceptance Criteria:\n{criteria_text}"
        
        return payload


@dataclass
class RallyStory(RallyWorkItem):
    """Rally User Story within a Feature"""
    
    # Story-specific fields
    story_type: str = "User Story"
    acceptance_criteria: List[str] = field(default_factory=list)
    
    # Development details  
    implementation_details: str = ""
    test_cases: List[str] = field(default_factory=list)
    
    # Code integration
    github_pr_url: Optional[str] = None
    code_review_status: str = "Pending"
    
    # Hartford workflow
    ready_for_dev: bool = False
    dev_complete: bool = False
    testing_complete: bool = False
    
    def __post_init__(self):
        """Validate story after initialization"""
        if not self.name.startswith("Story:"):
            self.name = f"Story: {self.name}"
        
        # Default story tags
        if not self.tags:
            self.tags = ["UserStory", "Hartford", "ADAM-Generated"]
    
    def to_rally_payload(self) -> Dict[str, Any]:
        """Convert to Rally Story payload"""
        payload = super().to_rally_payload()
        
        # Story-specific fields
        payload.update({
            "c_StoryType": self.story_type,
            "c_ReadyForDev": self.ready_for_dev,
            "c_DevComplete": self.dev_complete,
            "c_TestingComplete": self.testing_complete,
            "c_CodeReviewStatus": self.code_review_status
        })
        
        if self.github_pr_url:
            payload[ADAMRallyField.GITHUB_PR_LINK.value] = self.github_pr_url
        
        # Acceptance criteria as formatted notes
        if self.acceptance_criteria:
            criteria_text = "\n".join([f"• {criteria}" for criteria in self.acceptance_criteria])
            payload["Notes"] = f"{payload.get('Notes', '')}\n\nAcceptance Criteria:\n{criteria_text}"
        
        if self.test_cases:
            test_text = "\n".join([f"• {test}" for test in self.test_cases])
            payload["Notes"] = f"{payload.get('Notes', '')}\n\nTest Cases:\n{test_text}"
        
        return payload


@dataclass
class RallyTask(RallyWorkItem):
    """Rally Task within a Story"""
    
    # Task-specific fields
    task_type: str = "Development"
    estimate: Optional[float] = None
    remaining: Optional[float] = None
    
    # Implementation details
    technical_notes: str = ""
    completion_criteria: List[str] = field(default_factory=list)
    
    # ADAM automation
    automated_task: bool = False
    automation_script: Optional[str] = None
    
    def __post_init__(self):
        """Validate task after initialization"""
        if not self.name.startswith("Task:"):
            self.name = f"Task: {self.name}"
        
        # Set estimate as remaining if not set
        if self.estimate is not None and self.remaining is None:
            self.remaining = self.estimate
        
        # Default task tags
        if not self.tags:
            self.tags = ["Task", "Hartford", "ADAM-Generated"]
    
    def to_rally_payload(self) -> Dict[str, Any]:
        """Convert to Rally Task payload"""
        payload = super().to_rally_payload()
        
        # Task-specific fields
        payload.update({
            "TaskType": self.task_type,
            "c_AutomatedTask": self.automated_task,
            "c_TechnicalNotes": self.technical_notes
        })
        
        if self.estimate is not None:
            payload["Estimate"] = self.estimate
        if self.remaining is not None:
            payload["ToDo"] = self.remaining
        
        # Completion criteria as notes
        if self.completion_criteria:
            criteria_text = "\n".join([f"• {criteria}" for criteria in self.completion_criteria])
            payload["Notes"] = f"{payload.get('Notes', '')}\n\nCompletion Criteria:\n{criteria_text}"
        
        return payload


@dataclass
class RallyQueryFilter:
    """Rally query filter for searching work items"""
    workspace_ref: Optional[str] = None
    project_ref: Optional[str] = None
    owner_ref: Optional[str] = None
    state: Optional[RallyState] = None
    schedule_state: Optional[RallyStatus] = None
    adam_generated: Optional[bool] = None
    adam_workflow_id: Optional[str] = None
    formatted_id: Optional[str] = None
    name_contains: Optional[str] = None
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    
    def to_rally_query(self) -> str:
        """Convert to Rally query string format"""
        conditions = []
        
        if self.workspace_ref:
            conditions.append(f"(Workspace = \"{self.workspace_ref}\")")
        if self.project_ref:
            conditions.append(f"(Project = \"{self.project_ref}\")")
        if self.owner_ref:
            conditions.append(f"(Owner = \"{self.owner_ref}\")")
        if self.state:
            conditions.append(f"(State = \"{self.state.value}\")")
        if self.schedule_state:
            conditions.append(f"(ScheduleState = \"{self.schedule_state.value}\")")
        if self.adam_generated is not None:
            conditions.append(f"({ADAMRallyField.ADAM_GENERATED.value} = {str(self.adam_generated).lower()})")
        if self.adam_workflow_id:
            conditions.append(f"({ADAMRallyField.ADAM_WORKFLOW_ID.value} = \"{self.adam_workflow_id}\")")
        if self.formatted_id:
            conditions.append(f"(FormattedID = \"{self.formatted_id}\")")
        if self.name_contains:
            conditions.append(f"(Name contains \"{self.name_contains}\")")
        if self.created_after:
            date_str = self.created_after.strftime("%Y-%m-%dT%H:%M:%SZ")
            conditions.append(f"(CreationDate >= \"{date_str}\")")
        if self.created_before:
            date_str = self.created_before.strftime("%Y-%m-%dT%H:%M:%SZ")
            conditions.append(f"(CreationDate <= \"{date_str}\")")
            
        return " AND ".join(conditions) if conditions else ""


@dataclass
class RallyBatchOperation:
    """Batch operation for Rally API efficiency"""
    operation_type: str  # "create", "update", "delete"
    work_items: List[RallyWorkItem]
    batch_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    def validate(self) -> List[str]:
        """Validate batch operation"""
        errors = []
        
        if not self.work_items:
            errors.append("Batch operation cannot be empty")
        
        if len(self.work_items) > 100:
            errors.append("Batch size cannot exceed 100 items")
        
        # Check all items are same type for consistency
        if self.work_items:
            first_type = type(self.work_items[0])
            if not all(isinstance(item, first_type) for item in self.work_items):
                errors.append("All items in batch must be same type")
        
        return errors
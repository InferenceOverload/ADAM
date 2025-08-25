"""
ADAM Rally Workflow Management

Orchestrates complex Rally operations for Hartford Insurance
Handles EPIC → Features → Stories → Tasks creation and management
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field

from ..adam_core.models import (
    ADAMError, ErrorCodes, WorkflowResponse, TelemetryEvent,
    WorkflowPhaseType, WorkflowStatus
)
from .rally_client import ADAMRallyClient, RallyConfig
from .rally_models import (
    RallyEpic, RallyFeature, RallyStory, RallyTask,
    RallyQueryFilter, RallyBatchOperation, RallyStatus, 
    RallyState, RallyPriority, ADAMRallyField
)


@dataclass
class ProjectStructureTemplate:
    """Template for creating Rally project structures"""
    epic_template: Dict[str, Any]
    feature_templates: List[Dict[str, Any]] = field(default_factory=list)
    story_templates: List[Dict[str, Any]] = field(default_factory=list) 
    task_templates: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class WorkflowMetrics:
    """Metrics for Rally workflow operations"""
    items_created: int = 0
    items_updated: int = 0
    items_failed: int = 0
    total_duration_ms: int = 0
    api_calls_made: int = 0
    errors_encountered: List[str] = field(default_factory=list)


class ADAMRallyWorkflows:
    """
    ADAM's Rally workflow management system
    
    Handles complex Rally operations for Hartford Insurance:
    - New project structure creation (EPIC → Features → Stories → Tasks)
    - Enhancement project additions to existing EPICs
    - Workflow state management and updates
    - Bulk operations and batch processing
    - Hartford compliance and audit requirements
    """
    
    def __init__(self, config: RallyConfig):
        self.config = config
        self.client = ADAMRallyClient(config)
        self.logger = logging.getLogger('adam.rally_workflows')
        
        # Hartford-specific templates
        self.hartford_templates = self._load_hartford_templates()
        
        # Workflow state tracking
        self.active_workflows: Dict[str, Dict[str, Any]] = {}
    
    def _load_hartford_templates(self) -> Dict[str, Any]:
        """Load Hartford-specific Rally templates"""
        return {
            "epic_template": {
                "investment_category": "Development",
                "business_value": "Enable Hartford Insurance digital transformation",
                "tags": ["Hartford", "ADAM-Generated", "Development"],
                "preliminary_estimate": "Large"
            },
            "feature_templates": {
                "api_development": {
                    "feature_type": "API Development",
                    "tags": ["API", "Backend", "Hartford"],
                    "acceptance_criteria": [
                        "API endpoints are implemented according to OpenAPI specification",
                        "All endpoints return appropriate HTTP status codes",
                        "Error handling follows Hartford standards",
                        "API documentation is complete and accurate"
                    ]
                },
                "ui_development": {
                    "feature_type": "UI Development", 
                    "tags": ["Frontend", "UI", "Hartford"],
                    "acceptance_criteria": [
                        "UI components match Hartford design system",
                        "Responsive design works on all supported devices",
                        "Accessibility standards are met",
                        "User experience follows Hartford UX guidelines"
                    ]
                },
                "database_changes": {
                    "feature_type": "Database Development",
                    "tags": ["Database", "Backend", "Hartford"],
                    "acceptance_criteria": [
                        "Database schema changes are backward compatible",
                        "Migration scripts are tested and validated",
                        "Performance impact is assessed",
                        "Data security requirements are met"
                    ]
                }
            },
            "story_templates": {
                "api_endpoint": {
                    "story_type": "User Story",
                    "tags": ["API", "Backend"],
                    "test_cases": [
                        "Test successful request/response",
                        "Test error scenarios",
                        "Test input validation",
                        "Test authentication/authorization"
                    ]
                },
                "ui_component": {
                    "story_type": "User Story",
                    "tags": ["UI", "Frontend"],
                    "test_cases": [
                        "Test component rendering",
                        "Test user interactions",
                        "Test responsive behavior",
                        "Test accessibility features"
                    ]
                }
            },
            "task_templates": {
                "development": {
                    "task_type": "Development",
                    "completion_criteria": [
                        "Code implementation follows Hartford coding standards",
                        "Unit tests are written and passing",
                        "Code review is completed",
                        "Documentation is updated"
                    ]
                },
                "testing": {
                    "task_type": "Testing",
                    "completion_criteria": [
                        "Test cases are executed successfully",
                        "Defects are logged and addressed",
                        "Test results are documented",
                        "Acceptance criteria are verified"
                    ]
                }
            }
        }
    
    async def create_new_project_structure(
        self,
        requirements_analysis: Dict[str, Any],
        workflow_id: Optional[str] = None
    ) -> WorkflowResponse:
        """
        Create complete Rally structure for NEW projects
        
        Creates:
        1. EPIC for overall project
        2. Features for major functional areas  
        3. Stories for specific requirements
        4. Tasks for implementation steps
        
        Args:
            requirements_analysis: Analyzed requirements from ADAM
            workflow_id: Optional workflow ID for tracking
            
        Returns:
            WorkflowResponse with created Rally artifacts
        """
        workflow_id = workflow_id or f"rally_new_project_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
        metrics = WorkflowMetrics()
        start_time = datetime.utcnow()
        
        try:
            self.logger.info(f"ADAM creating new Rally project structure for workflow {workflow_id}")
            
            async with self.client:
                # Step 1: Create EPIC
                epic_result = await self._create_project_epic(
                    requirements_analysis, workflow_id, metrics
                )
                
                if epic_result["status"] != "success":
                    return WorkflowResponse(
                        status="failed",
                        workflow_id=workflow_id,
                        message="Failed to create project EPIC",
                        errors=[epic_result.get("error", "Unknown error")]
                    )
                
                # Step 2: Create Features
                features_result = await self._create_project_features(
                    requirements_analysis, epic_result["ref"], workflow_id, metrics
                )
                
                # Step 3: Create Stories for each Feature
                stories_result = await self._create_project_stories(
                    requirements_analysis, features_result, workflow_id, metrics
                )
                
                # Step 4: Create Tasks for each Story  
                tasks_result = await self._create_project_tasks(
                    stories_result, workflow_id, metrics
                )
                
                # Calculate metrics
                total_duration = (datetime.utcnow() - start_time).total_seconds() * 1000
                metrics.total_duration_ms = int(total_duration)
                
                # Build response
                response_data = {
                    "epic": epic_result,
                    "features": features_result,
                    "stories": stories_result, 
                    "tasks": tasks_result,
                    "project_summary": {
                        "total_epics": 1,
                        "total_features": len(features_result),
                        "total_stories": sum(len(stories) for stories in stories_result.values()),
                        "total_tasks": sum(len(tasks) for tasks in tasks_result.values())
                    },
                    "workflow_metrics": {
                        "items_created": metrics.items_created,
                        "duration_ms": metrics.total_duration_ms,
                        "api_calls": metrics.api_calls_made
                    },
                    "rally_urls": {
                        "epic_url": epic_result.get("url"),
                        "workspace_url": f"https://rally1.rallydev.com/#/{self.config.workspace_oid}d"
                    }
                }
                
                self.logger.info(f"ADAM successfully created Rally project structure: {metrics.items_created} items")
                
                return WorkflowResponse(
                    status="success",
                    workflow_id=workflow_id,
                    message=f"Created Rally project structure with {metrics.items_created} work items",
                    data=response_data,
                    progress_percentage=100,
                    current_phase=WorkflowPhaseType.RALLY_SETUP
                )
                
        except ADAMError as e:
            self.logger.error(f"ADAM Rally workflow error: {e.message}")
            return WorkflowResponse(
                status="failed",
                workflow_id=workflow_id,
                message="Rally workflow failed",
                errors=[e.message],
                current_phase=WorkflowPhaseType.RALLY_SETUP
            )
        except Exception as e:
            self.logger.error(f"ADAM unexpected Rally workflow error: {str(e)}")
            return WorkflowResponse(
                status="failed",
                workflow_id=workflow_id,
                message="Unexpected Rally workflow error",
                errors=[f"Unexpected error: {str(e)}"],
                current_phase=WorkflowPhaseType.RALLY_SETUP
            )
    
    async def enhance_existing_project(
        self,
        requirements_analysis: Dict[str, Any],
        existing_epic_id: str,
        workflow_id: Optional[str] = None
    ) -> WorkflowResponse:
        """
        Add Features/Stories to existing EPIC for enhancement projects
        
        Args:
            requirements_analysis: New requirements to add
            existing_epic_id: Rally FormattedID of existing EPIC
            workflow_id: Optional workflow ID for tracking
            
        Returns:
            WorkflowResponse with enhancement results
        """
        workflow_id = workflow_id or f"rally_enhance_project_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
        metrics = WorkflowMetrics()
        start_time = datetime.utcnow()
        
        try:
            self.logger.info(f"ADAM enhancing existing Rally project {existing_epic_id}")
            
            async with self.client:
                # Step 1: Find and validate existing EPIC
                existing_epic = await self._find_existing_epic(existing_epic_id)
                
                if not existing_epic:
                    return WorkflowResponse(
                        status="failed",
                        workflow_id=workflow_id,
                        message=f"Could not find existing EPIC {existing_epic_id}",
                        errors=["EPIC not found or not accessible"]
                    )
                
                # Step 2: Create new Features for enhancement
                new_features = await self._create_enhancement_features(
                    requirements_analysis, existing_epic["ref"], workflow_id, metrics
                )
                
                # Step 3: Create Stories and Tasks for new Features
                new_stories = await self._create_project_stories(
                    requirements_analysis, new_features, workflow_id, metrics
                )
                
                new_tasks = await self._create_project_tasks(
                    new_stories, workflow_id, metrics
                )
                
                # Update EPIC with enhancement marker
                await self._update_epic_for_enhancement(existing_epic, workflow_id)
                
                # Calculate metrics
                total_duration = (datetime.utcnow() - start_time).total_seconds() * 1000
                metrics.total_duration_ms = int(total_duration)
                
                response_data = {
                    "existing_epic": existing_epic,
                    "new_features": new_features,
                    "new_stories": new_stories,
                    "new_tasks": new_tasks,
                    "enhancement_summary": {
                        "enhanced_epic_id": existing_epic_id,
                        "new_features_added": len(new_features),
                        "new_stories_added": sum(len(stories) for stories in new_stories.values()),
                        "new_tasks_added": sum(len(tasks) for tasks in new_tasks.values())
                    },
                    "workflow_metrics": {
                        "items_created": metrics.items_created,
                        "duration_ms": metrics.total_duration_ms,
                        "api_calls": metrics.api_calls_made
                    }
                }
                
                self.logger.info(f"ADAM successfully enhanced Rally project: {metrics.items_created} new items")
                
                return WorkflowResponse(
                    status="success",
                    workflow_id=workflow_id,
                    message=f"Enhanced Rally project with {metrics.items_created} new work items",
                    data=response_data,
                    progress_percentage=100
                )
                
        except ADAMError as e:
            self.logger.error(f"ADAM Rally enhancement error: {e.message}")
            return WorkflowResponse(
                status="failed",
                workflow_id=workflow_id,
                message="Rally enhancement failed",
                errors=[e.message]
            )
        except Exception as e:
            self.logger.error(f"ADAM unexpected Rally enhancement error: {str(e)}")
            return WorkflowResponse(
                status="failed",
                workflow_id=workflow_id,
                message="Unexpected Rally enhancement error",
                errors=[f"Unexpected error: {str(e)}"]
            )
    
    async def update_story_status(
        self,
        story_id: str,
        new_status: RallyStatus,
        completion_notes: Optional[str] = None
    ) -> WorkflowResponse:
        """
        Update Rally story status (when ADAM completes work)
        
        Args:
            story_id: Rally FormattedID of story to update
            new_status: New Rally status
            completion_notes: Optional notes about completion
            
        Returns:
            WorkflowResponse with update results
        """
        try:
            self.logger.info(f"ADAM updating Rally story {story_id} to status {new_status.value}")
            
            async with self.client:
                # Find the story
                query_filter = RallyQueryFilter(
                    formatted_id=story_id,
                    workspace_ref=f"/workspace/{self.config.workspace_oid}"
                )
                
                stories = await self.client.query_work_items(
                    "HierarchicalRequirement",
                    query_filter,
                    fetch_fields=["FormattedID", "Name", "ScheduleState", "_ref"]
                )
                
                if not stories:
                    return WorkflowResponse(
                        status="failed",
                        workflow_id=f"status_update_{story_id}",
                        message=f"Story {story_id} not found",
                        errors=["Story not found or not accessible"]
                    )
                
                story = stories[0]
                
                # Prepare update
                updates = {
                    "ScheduleState": new_status.value,
                    ADAMRallyField.ADAM_COMPLETION_STATUS.value: f"Updated by ADAM at {datetime.utcnow().isoformat()}"
                }
                
                if completion_notes:
                    current_notes = story.get("Notes", "")
                    adam_note = f"\n\n[ADAM Update {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}]\n{completion_notes}"
                    updates["Notes"] = current_notes + adam_note
                
                # Update the story
                result = await self.client.update_work_item(story["_ref"], updates)
                
                self.logger.info(f"ADAM successfully updated Rally story {story_id}")
                
                return WorkflowResponse(
                    status="success",
                    workflow_id=f"status_update_{story_id}",
                    message=f"Updated story {story_id} to {new_status.value}",
                    data={
                        "story_id": story_id,
                        "old_status": story.get("ScheduleState"),
                        "new_status": new_status.value,
                        "updated_at": result["updated_at"]
                    }
                )
                
        except ADAMError as e:
            self.logger.error(f"ADAM Rally status update error: {e.message}")
            return WorkflowResponse(
                status="failed",
                workflow_id=f"status_update_{story_id}",
                message="Rally status update failed", 
                errors=[e.message]
            )
        except Exception as e:
            self.logger.error(f"ADAM unexpected status update error: {str(e)}")
            return WorkflowResponse(
                status="failed",
                workflow_id=f"status_update_{story_id}",
                message="Unexpected status update error",
                errors=[f"Unexpected error: {str(e)}"]
            )
    
    async def link_github_pr(
        self,
        story_id: str,
        pr_url: str,
        pr_title: Optional[str] = None
    ) -> WorkflowResponse:
        """
        Link GitHub PR to Rally story
        
        Args:
            story_id: Rally FormattedID of story
            pr_url: GitHub pull request URL
            pr_title: Optional PR title
            
        Returns:
            WorkflowResponse with linking results
        """
        try:
            self.logger.info(f"ADAM linking GitHub PR to Rally story {story_id}")
            
            async with self.client:
                # Find the story
                query_filter = RallyQueryFilter(
                    formatted_id=story_id,
                    workspace_ref=f"/workspace/{self.config.workspace_oid}"
                )
                
                stories = await self.client.query_work_items(
                    "HierarchicalRequirement",
                    query_filter,
                    fetch_fields=["FormattedID", "Name", "_ref", "Notes"]
                )
                
                if not stories:
                    return WorkflowResponse(
                        status="failed",
                        workflow_id=f"pr_link_{story_id}",
                        message=f"Story {story_id} not found",
                        errors=["Story not found or not accessible"]
                    )
                
                story = stories[0]
                
                # Prepare PR link update
                updates = {
                    ADAMRallyField.GITHUB_PR_LINK.value: pr_url,
                    "ScheduleState": RallyStatus.CODE_REVIEW.value if RallyStatus.CODE_REVIEW in RallyStatus else "In-Progress"
                }
                
                # Add PR info to notes
                current_notes = story.get("Notes", "")
                pr_info = f"\n\n[ADAM GitHub Integration - {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}]\n"
                pr_info += f"Pull Request: {pr_url}"
                if pr_title:
                    pr_info += f"\nPR Title: {pr_title}"
                pr_info += f"\nStatus: Ready for Code Review"
                
                updates["Notes"] = current_notes + pr_info
                
                # Update the story
                result = await self.client.update_work_item(story["_ref"], updates)
                
                self.logger.info(f"ADAM successfully linked GitHub PR to Rally story {story_id}")
                
                return WorkflowResponse(
                    status="success",
                    workflow_id=f"pr_link_{story_id}",
                    message=f"Linked GitHub PR to story {story_id}",
                    data={
                        "story_id": story_id,
                        "pr_url": pr_url,
                        "pr_title": pr_title,
                        "linked_at": result["updated_at"]
                    }
                )
                
        except ADAMError as e:
            self.logger.error(f"ADAM GitHub PR linking error: {e.message}")
            return WorkflowResponse(
                status="failed",
                workflow_id=f"pr_link_{story_id}",
                message="GitHub PR linking failed",
                errors=[e.message]
            )
        except Exception as e:
            self.logger.error(f"ADAM unexpected PR linking error: {str(e)}")
            return WorkflowResponse(
                status="failed",
                workflow_id=f"pr_link_{story_id}",
                message="Unexpected PR linking error",
                errors=[f"Unexpected error: {str(e)}"]
            )
    
    # Private helper methods
    
    async def _create_project_epic(
        self,
        requirements: Dict[str, Any],
        workflow_id: str,
        metrics: WorkflowMetrics
    ) -> Dict[str, Any]:
        """Create the main EPIC for a project"""
        project_overview = requirements.get("project_overview", {})
        
        epic = RallyEpic(
            name=project_overview.get("name", "Hartford Development Project"),
            description=self._generate_epic_description(requirements),
            business_value=project_overview.get("business_value", "Enable Hartford digital transformation"),
            adam_workflow_id=workflow_id,
            plan_estimate=self._estimate_epic_story_points(requirements),
            tags=["Hartford", "ADAM-Generated", "Development", project_overview.get("category", "General")]
        )
        
        # Apply Hartford template
        template = self.hartford_templates["epic_template"]
        epic.investment_category = template["investment_category"]
        epic.preliminary_estimate = template["preliminary_estimate"]
        
        result = await self.client.create_work_item("HierarchicalRequirement", epic)
        metrics.items_created += 1
        metrics.api_calls_made += 1
        
        return result
    
    async def _create_project_features(
        self,
        requirements: Dict[str, Any],
        epic_ref: str,
        workflow_id: str,
        metrics: WorkflowMetrics
    ) -> List[Dict[str, Any]]:
        """Create Features under the EPIC"""
        features_created = []
        functional_reqs = requirements.get("functional_requirements", [])
        
        # Group requirements by category
        categories = {}
        for req in functional_reqs:
            category = req.get("category", "general")
            if category not in categories:
                categories[category] = []
            categories[category].append(req)
        
        # Create Feature for each category
        for category, reqs in categories.items():
            feature_name = category.replace("_", " ").title()
            
            # Select appropriate template
            template_key = "api_development" if "api" in category.lower() else \
                          "ui_development" if "ui" in category.lower() else \
                          "database_changes" if "database" in category.lower() else \
                          "api_development"  # default
            
            template = self.hartford_templates["feature_templates"].get(template_key, {})
            
            feature = RallyFeature(
                name=feature_name,
                description=f"Implementation of {category} requirements",
                parent_ref=epic_ref,
                adam_workflow_id=workflow_id,
                feature_type=template.get("feature_type", "Development"),
                acceptance_criteria=template.get("acceptance_criteria", []),
                tags=template.get("tags", ["Hartford", "ADAM-Generated"])
            )
            
            result = await self.client.create_work_item("HierarchicalRequirement", feature)
            features_created.append(result)
            
            metrics.items_created += 1
            metrics.api_calls_made += 1
        
        return features_created
    
    async def _create_project_stories(
        self,
        requirements: Dict[str, Any],
        features: List[Dict[str, Any]],
        workflow_id: str,
        metrics: WorkflowMetrics
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Create Stories under Features"""
        stories_by_feature = {}
        functional_reqs = requirements.get("functional_requirements", [])
        
        # Group requirements by category again
        reqs_by_category = {}
        for req in functional_reqs:
            category = req.get("category", "general")
            if category not in reqs_by_category:
                reqs_by_category[category] = []
            reqs_by_category[category].append(req)
        
        # Create stories for each feature
        for feature in features:
            feature_id = feature.get("formatted_id", "")
            stories_by_feature[feature_id] = []
            
            # Find matching requirements category
            category = None
            for cat in reqs_by_category.keys():
                if cat.replace("_", " ").title() in feature.get("url", ""):
                    category = cat
                    break
            
            if not category:
                continue
            
            # Create stories for requirements in this category
            reqs = reqs_by_category[category]
            for i, req in enumerate(reqs[:5]):  # Limit to 5 stories per feature
                
                # Select story template
                template_key = "api_endpoint" if "api" in category.lower() else \
                              "ui_component" if "ui" in category.lower() else \
                              "api_endpoint"  # default
                
                template = self.hartford_templates["story_templates"].get(template_key, {})
                
                story = RallyStory(
                    name=f"Implement {req.get('requirement', 'requirement')}",
                    description=req.get("description", req.get("requirement", "")),
                    parent_ref=feature.get("ref"),
                    adam_workflow_id=workflow_id,
                    story_type=template.get("story_type", "User Story"),
                    acceptance_criteria=req.get("acceptance_criteria", []),
                    test_cases=template.get("test_cases", []),
                    plan_estimate=req.get("story_points", 3),
                    tags=template.get("tags", ["Hartford", "ADAM-Generated"])
                )
                
                result = await self.client.create_work_item("HierarchicalRequirement", story)
                stories_by_feature[feature_id].append(result)
                
                metrics.items_created += 1
                metrics.api_calls_made += 1
        
        return stories_by_feature
    
    async def _create_project_tasks(
        self,
        stories_by_feature: Dict[str, List[Dict[str, Any]]],
        workflow_id: str,
        metrics: WorkflowMetrics
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Create Tasks under Stories"""
        tasks_by_story = {}
        
        # Standard task types for Hartford projects
        standard_tasks = [
            ("Analysis and Design", "development", 2),
            ("Implementation", "development", 5),
            ("Unit Testing", "testing", 2),
            ("Code Review", "development", 1)
        ]
        
        for feature_id, stories in stories_by_feature.items():
            for story in stories:
                story_id = story.get("formatted_id", "")
                tasks_by_story[story_id] = []
                
                # Create standard tasks for each story
                for task_name, task_type, estimate in standard_tasks:
                    template = self.hartford_templates["task_templates"].get(task_type, {})
                    
                    task = RallyTask(
                        name=f"{task_name} - {story_id}",
                        description=f"{task_name} for story {story_id}",
                        parent_ref=story.get("ref"),
                        adam_workflow_id=workflow_id,
                        task_type=template.get("task_type", task_type.title()),
                        estimate=float(estimate),
                        completion_criteria=template.get("completion_criteria", []),
                        tags=["Hartford", "ADAM-Generated", task_type]
                    )
                    
                    result = await self.client.create_work_item("Task", task)
                    tasks_by_story[story_id].append(result)
                    
                    metrics.items_created += 1
                    metrics.api_calls_made += 1
        
        return tasks_by_story
    
    async def _find_existing_epic(self, epic_id: str) -> Optional[Dict[str, Any]]:
        """Find existing EPIC by FormattedID"""
        query_filter = RallyQueryFilter(
            formatted_id=epic_id,
            workspace_ref=f"/workspace/{self.config.workspace_oid}"
        )
        
        epics = await self.client.query_work_items(
            "HierarchicalRequirement",
            query_filter,
            fetch_fields=["FormattedID", "Name", "Description", "_ref"]
        )
        
        return epics[0] if epics else None
    
    async def _create_enhancement_features(
        self,
        requirements: Dict[str, Any],
        epic_ref: str,
        workflow_id: str,
        metrics: WorkflowMetrics
    ) -> List[Dict[str, Any]]:
        """Create new Features for enhancement projects"""
        return await self._create_project_features(requirements, epic_ref, workflow_id, metrics)
    
    async def _update_epic_for_enhancement(
        self,
        epic: Dict[str, Any],
        workflow_id: str
    ) -> None:
        """Update existing EPIC to indicate it has been enhanced"""
        current_notes = epic.get("Notes", "")
        enhancement_note = f"\n\n[ADAM Enhancement - {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}]\n"
        enhancement_note += f"Project enhanced by ADAM workflow {workflow_id}"
        
        updates = {
            "Notes": current_notes + enhancement_note,
            ADAMRallyField.ADAM_WORKFLOW_ID.value: workflow_id
        }
        
        await self.client.update_work_item(epic["_ref"], updates)
    
    def _generate_epic_description(self, requirements: Dict[str, Any]) -> str:
        """Generate comprehensive EPIC description"""
        project_overview = requirements.get("project_overview", {})
        functional_reqs = requirements.get("functional_requirements", [])
        
        description = f"Hartford Insurance Development Project\n\n"
        description += f"Project: {project_overview.get('name', 'Development Project')}\n"
        description += f"Type: {project_overview.get('type', 'Development')}\n\n"
        
        if project_overview.get("description"):
            description += f"Description:\n{project_overview['description']}\n\n"
        
        if functional_reqs:
            description += "Functional Requirements:\n"
            for i, req in enumerate(functional_reqs[:10], 1):  # Limit to first 10
                description += f"{i}. {req.get('requirement', 'Requirement')}\n"
        
        description += "\n[Generated by ADAM Virtual Teammate for Hartford Insurance]"
        
        return description
    
    def _estimate_epic_story_points(self, requirements: Dict[str, Any]) -> int:
        """Estimate story points for the EPIC based on requirements"""
        functional_reqs = requirements.get("functional_requirements", [])
        base_points = len(functional_reqs) * 3  # 3 points per requirement average
        
        # Adjust based on complexity indicators
        complexity_keywords = ["integration", "api", "database", "security", "performance"]
        complexity_bonus = sum(1 for req in functional_reqs 
                             for keyword in complexity_keywords
                             if keyword in req.get("requirement", "").lower())
        
        return min(base_points + complexity_bonus, 100)  # Cap at 100 points
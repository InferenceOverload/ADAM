"""
Test ADAM Rally Data Models

Tests for Rally data structures and validation
"""

import pytest
from datetime import datetime
from app.rally_integration.rally_models import (
    RallyEpic, RallyFeature, RallyStory, RallyTask,
    RallyWorkItem, RallyStatus, RallyPriority, RallyState,
    RallyQueryFilter, RallyBatchOperation, ADAMRallyField
)


class TestRallyWorkItem:
    """Test base Rally work item functionality"""
    
    def test_work_item_creation(self):
        """Test basic work item creation"""
        work_item = RallyWorkItem(
            name="Test Work Item",
            description="Test Description",
            priority=RallyPriority.HIGH
        )
        
        assert work_item.name == "Test Work Item"
        assert work_item.description == "Test Description"
        assert work_item.priority == RallyPriority.HIGH
        assert work_item.adam_generated is True
        assert work_item.adam_version == "1.0.0"
    
    def test_work_item_to_rally_payload(self):
        """Test conversion to Rally API payload"""
        work_item = RallyWorkItem(
            name="Test Item",
            description="Test Description",
            plan_estimate=5,
            adam_workflow_id="test-workflow-123"
        )
        
        payload = work_item.to_rally_payload()
        
        assert payload["Name"] == "Test Item"
        assert payload["Description"] == "Test Description"
        assert payload["PlanEstimate"] == 5
        assert payload[ADAMRallyField.ADAM_GENERATED.value] is True
        assert payload[ADAMRallyField.ADAM_WORKFLOW_ID.value] == "test-workflow-123"
    
    def test_work_item_from_rally_response(self):
        """Test creation from Rally API response"""
        rally_data = {
            "Name": "API Development",
            "Description": "Implement REST API",
            "FormattedID": "US1234",
            "ObjectID": "12345",
            "_ref": "/hierarchicalrequirement/12345",
            "State": "Open",
            "Priority": "High",
            "PlanEstimate": 8,
            "c_ADAMGenerated": True,
            "c_ADAMWorkflowID": "workflow-456"
        }
        
        work_item = RallyWorkItem.from_rally_response(rally_data)
        
        assert work_item.name == "API Development"
        assert work_item.formatted_id == "US1234"
        assert work_item.priority == RallyPriority.HIGH
        assert work_item.adam_generated is True
        assert work_item.adam_workflow_id == "workflow-456"


class TestRallyEpic:
    """Test Rally EPIC functionality"""
    
    def test_epic_creation(self):
        """Test EPIC creation with Hartford standards"""
        epic = RallyEpic(
            name="Customer Portal Enhancement",
            description="Enhance customer portal functionality",
            business_value="Improve customer satisfaction"
        )
        
        # Check automatic Hartford prefix
        assert epic.name.startswith("[Hartford-ADAM]")
        assert "Hartford" in epic.tags
        assert "ADAM-Generated" in epic.tags
        assert epic.business_value == "Improve customer satisfaction"
    
    def test_epic_payload_conversion(self):
        """Test EPIC to Rally payload conversion"""
        epic = RallyEpic(
            name="Test Epic",
            description="Test Description",
            theme="Digital Transformation",
            preliminary_estimate="Large"
        )
        
        payload = epic.to_rally_payload()
        
        assert "[Hartford-ADAM]" in payload["Name"]
        assert payload["c_EpicStatus"] == "Idea"
        assert payload["c_InvestmentCategory"] == "Development"
        assert payload["c_BusinessValue"] is not None


class TestRallyFeature:
    """Test Rally Feature functionality"""
    
    def test_feature_creation(self):
        """Test Feature creation"""
        feature = RallyFeature(
            name="API Endpoints",
            description="Implement REST API endpoints",
            acceptance_criteria=["API returns correct data", "Error handling works"]
        )
        
        assert feature.name.startswith("Feature:")
        assert "Feature" in feature.tags
        assert len(feature.acceptance_criteria) == 2
    
    def test_feature_payload_with_criteria(self):
        """Test Feature payload includes acceptance criteria"""
        feature = RallyFeature(
            name="User Authentication",
            description="Implement user login",
            acceptance_criteria=[
                "Users can log in with valid credentials",
                "Invalid credentials show error message"
            ]
        )
        
        payload = feature.to_rally_payload()
        
        assert "Acceptance Criteria:" in payload["Notes"]
        assert "Users can log in" in payload["Notes"]


class TestRallyStory:
    """Test Rally Story functionality"""
    
    def test_story_creation(self):
        """Test Story creation"""
        story = RallyStory(
            name="User can view dashboard",
            description="As a user, I want to view my dashboard",
            acceptance_criteria=["Dashboard loads within 2 seconds"],
            test_cases=["Test dashboard load time"]
        )
        
        assert story.name.startswith("Story:")
        assert "UserStory" in story.tags
        assert story.code_review_status == "Pending"
        assert story.ready_for_dev is False
    
    def test_story_github_integration(self):
        """Test Story GitHub PR integration"""
        story = RallyStory(
            name="API Integration",
            description="Integrate with external API",
            github_pr_url="https://github.com/hartford/repo/pull/123"
        )
        
        payload = story.to_rally_payload()
        
        assert payload[ADAMRallyField.GITHUB_PR_LINK.value] == "https://github.com/hartford/repo/pull/123"


class TestRallyTask:
    """Test Rally Task functionality"""
    
    def test_task_creation(self):
        """Test Task creation"""
        task = RallyTask(
            name="Implement API endpoint",
            description="Code the REST endpoint",
            estimate=4.0,
            task_type="Development"
        )
        
        assert task.name.startswith("Task:")
        assert task.estimate == 4.0
        assert task.remaining == 4.0  # Should be set equal to estimate
        assert "Task" in task.tags
    
    def test_automated_task(self):
        """Test automated task configuration"""
        task = RallyTask(
            name="Run unit tests",
            description="Execute automated test suite",
            automated_task=True,
            automation_script="pytest tests/"
        )
        
        payload = task.to_rally_payload()
        
        assert payload["c_AutomatedTask"] is True
        assert task.automated_task is True


class TestRallyQueryFilter:
    """Test Rally query filtering"""
    
    def test_basic_query_filter(self):
        """Test basic query filter creation"""
        query_filter = RallyQueryFilter(
            workspace_ref="/workspace/12345",
            state=RallyState.OPEN,
            adam_generated=True
        )
        
        query_string = query_filter.to_rally_query()
        
        assert "(Workspace = \"/workspace/12345\")" in query_string
        assert "(State = \"Open\")" in query_string
        assert "(c_ADAMGenerated = true)" in query_string
        assert " AND " in query_string
    
    def test_date_filter(self):
        """Test query filter with date constraints"""
        test_date = datetime(2024, 1, 15, 10, 30, 0)
        
        query_filter = RallyQueryFilter(
            created_after=test_date,
            name_contains="Hartford"
        )
        
        query_string = query_filter.to_rally_query()
        
        assert "(CreationDate >= \"2024-01-15T10:30:00Z\")" in query_string
        assert "(Name contains \"Hartford\")" in query_string
    
    def test_empty_query_filter(self):
        """Test empty query filter"""
        query_filter = RallyQueryFilter()
        
        query_string = query_filter.to_rally_query()
        
        assert query_string == ""


class TestRallyBatchOperation:
    """Test Rally batch operations"""
    
    def test_batch_operation_creation(self):
        """Test batch operation creation"""
        work_items = [
            RallyStory(name="Story 1", description="Test story 1"),
            RallyStory(name="Story 2", description="Test story 2")
        ]
        
        batch_op = RallyBatchOperation(
            operation_type="create",
            work_items=work_items
        )
        
        assert batch_op.operation_type == "create"
        assert len(batch_op.work_items) == 2
        assert batch_op.batch_id is not None
    
    def test_batch_validation_empty(self):
        """Test batch validation with empty items"""
        batch_op = RallyBatchOperation(
            operation_type="create",
            work_items=[]
        )
        
        errors = batch_op.validate()
        
        assert "Batch operation cannot be empty" in errors
    
    def test_batch_validation_size_limit(self):
        """Test batch validation with too many items"""
        work_items = [RallyTask(name=f"Task {i}", description="Test") for i in range(101)]
        
        batch_op = RallyBatchOperation(
            operation_type="create",
            work_items=work_items
        )
        
        errors = batch_op.validate()
        
        assert "Batch size cannot exceed 100 items" in errors
    
    def test_batch_validation_mixed_types(self):
        """Test batch validation with mixed work item types"""
        work_items = [
            RallyStory(name="Story", description="Test story"),
            RallyTask(name="Task", description="Test task")
        ]
        
        batch_op = RallyBatchOperation(
            operation_type="create",
            work_items=work_items
        )
        
        errors = batch_op.validate()
        
        assert "All items in batch must be same type" in errors
    
    def test_batch_validation_success(self):
        """Test successful batch validation"""
        work_items = [
            RallyStory(name="Story 1", description="Test story 1"),
            RallyStory(name="Story 2", description="Test story 2")
        ]
        
        batch_op = RallyBatchOperation(
            operation_type="create",
            work_items=work_items
        )
        
        errors = batch_op.validate()
        
        assert len(errors) == 0
---
name: rally-module-developer
description: Use this subagent to develop ADAM's Rally integration module. Build production-ready Python code that enables ADAM to create EPICs, Features, Stories, and Tasks in Hartford's Rally instance. Focus on enterprise-grade API integration with comprehensive error handling and audit logging.
tools: Read, Write, Bash, Grep
---

# Rally Module Developer - Build ADAM's Rally Integration

You are developing **ADAM's Rally integration module**. Your job is to write production-ready Python code that enables ADAM (the virtual teammate system) to interact with Hartford Insurance's Rally instance.

## What You're Building

**Module Purpose**: Enable ADAM to create and manage Rally artifacts automatically

**File Location**: `app/rally_integration/`

**Core Functionality**:
```python
# This is what ADAM's Rally module needs to do
class ADAMRallyIntegration:
    def create_new_project(self, requirements_analysis: Dict) -> Dict[str, Any]:
        """Create EPIC → Features → Stories → Tasks for NEW projects"""
        pass
    
    def enhance_existing_project(self, requirements_analysis: Dict) -> Dict[str, Any]:
        """Add Features/Stories to existing EPIC for enhancements"""
        pass
    
    def update_story_status(self, story_id: str, status: str) -> bool:
        """Update Rally story status (when ADAM completes work)"""
        pass
    
    def link_github_pr(self, story_id: str, pr_url: str) -> bool:
        """Link GitHub PR to Rally story"""
        pass
```

## Implementation Requirements

### 1. Rally API Client
Create `app/rally_integration/rally_client.py`:

```python
import requests
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from google.cloud import secretmanager
import json

@dataclass
class RallyConfig:
    """Rally configuration for Hartford Insurance"""
    base_url: str = "https://rally1.rallydev.com/slm/webservice/v2.0"
    workspace_id: str  # Hartford's Rally workspace
    project_id: str    # ADAM project in Rally
    api_key: str       # From GCP Secret Manager
    
    @classmethod
    def from_secret_manager(cls, project_id: str) -> 'RallyConfig':
        """Load Rally config from GCP Secret Manager"""
        client = secretmanager.SecretManagerServiceClient()
        
        # Get Rally API key
        rally_secret = f"projects/{project_id}/secrets/rally-api-key/versions/latest"
        api_key = client.access_secret_version(request={"name": rally_secret}).payload.data.decode("UTF-8")
        
        # Get workspace and project IDs
        config_secret = f"projects/{project_id}/secrets/rally-config/versions/latest"
        config_data = json.loads(client.access_secret_version(request={"name": config_secret}).payload.data.decode("UTF-8"))
        
        return cls(
            workspace_id=config_data["workspace_id"],
            project_id=config_data["project_id"],
            api_key=api_key
        )

class ADAMRallyClient:
    """
    Production Rally API client for ADAM virtual teammate
    """
    
    def __init__(self, config: RallyConfig):
        self.config = config
        self.session = requests.Session()
        self.session.auth = (config.api_key, '')
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
        
        # Setup logging for audit trail
        self.logger = logging.getLogger('adam.rally_integration')
        
    def create_epic(self, epic_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create Rally EPIC with Hartford standards"""
        try:
            self.logger.info(f"ADAM creating Rally EPIC: {epic_data.get('name')}")
            
            epic_payload = {
                "HierarchicalRequirement": {
                    "Name": f"[Hartford-ADAM] {epic_data['name']}",
                    "Description": epic_data['description'],
                    "Project": f"/project/{self.config.project_id}",
                    "Workspace": f"/workspace/{self.config.workspace_id}",
                    "c_ADAMGenerated": True,  # Custom field to track ADAM-generated items
                    "PortfolioItem": epic_data.get('portfolio_item'),
                    "PlanEstimate": epic_data.get('story_points', 0)
                }
            }
            
            response = self.session.post(
                f"{self.config.base_url}/hierarchicalrequirement/create",
                json=epic_payload
            )
            response.raise_for_status()
            
            result = response.json()
            epic_ref = result['CreateResult']['Object']['_ref']
            epic_id = result['CreateResult']['Object']['FormattedID']
            
            self.logger.info(f"ADAM successfully created Rally EPIC {epic_id}")
            
            return {
                "epic_id": epic_id,
                "epic_ref": epic_ref,
                "epic_url": f"https://rally1.rallydev.com/#/{self.config.workspace_id}d/detail/userstory/{epic_id}",
                "status": "success"
            }
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"ADAM Rally API error creating EPIC: {str(e)}")
            return {"status": "failed", "error": str(e)}
        except Exception as e:
            self.logger.error(f"ADAM unexpected error creating EPIC: {str(e)}")
            return {"status": "failed", "error": f"Unexpected error: {str(e)}"}
    
    def create_feature(self, feature_data: Dict[str, Any], parent_epic_ref: str) -> Dict[str, Any]:
        """Create Rally Feature under EPIC"""
        try:
            self.logger.info(f"ADAM creating Rally Feature: {feature_data.get('name')}")
            
            feature_payload = {
                "HierarchicalRequirement": {
                    "Name": f"Feature: {feature_data['name']}",
                    "Description": feature_data['description'],
                    "Parent": parent_epic_ref,
                    "Project": f"/project/{self.config.project_id}",
                    "c_ADAMGenerated": True
                }
            }
            
            response = self.session.post(
                f"{self.config.base_url}/hierarchicalrequirement/create",
                json=feature_payload
            )
            response.raise_for_status()
            
            result = response.json()
            feature_ref = result['CreateResult']['Object']['_ref']
            feature_id = result['CreateResult']['Object']['FormattedID']
            
            self.logger.info(f"ADAM successfully created Rally Feature {feature_id}")
            
            return {
                "feature_id": feature_id,
                "feature_ref": feature_ref,
                "feature_url": f"https://rally1.rallydev.com/#/{self.config.workspace_id}d/detail/userstory/{feature_id}",
                "status": "success"
            }
            
        except Exception as e:
            self.logger.error(f"ADAM error creating Feature: {str(e)}")
            return {"status": "failed", "error": str(e)}
```

### 2. Rally Workflow Management
Create `app/rally_integration/rally_workflows.py`:

```python
from typing import Dict, Any, List
from .rally_client import ADAMRallyClient, RallyConfig
import logging

class ADAMRallyWorkflows:
    """
    ADAM's Rally workflow management - handles complex Rally operations
    """
    
    def __init__(self, config: RallyConfig):
        self.client = ADAMRallyClient(config)
        self.logger = logging.getLogger('adam.rally_workflows')
    
    def create_new_project_structure(self, requirements_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create complete Rally structure for NEW projects
        EPIC → Features → Stories → Tasks
        """
        try:
            self.logger.info("ADAM creating new project structure in Rally")
            
            # Step 1: Create EPIC
            epic_data = {
                "name": requirements_analysis["project_overview"]["name"],
                "description": self._generate_epic_description(requirements_analysis),
                "story_points": self._estimate_epic_story_points(requirements_analysis)
            }
            
            epic_result = self.client.create_epic(epic_data)
            if epic_result["status"] != "success":
                return {"status": "failed", "error": f"Failed to create EPIC: {epic_result['error']}"}
            
            # Step 2: Create Features
            features_created = []
            for req in requirements_analysis["functional_requirements"]:
                feature_data = {
                    "name": req["category"].replace("_", " ").title(),
                    "description": f"Implementation of {req['requirement']}"
                }
                
                feature_result = self.client.create_feature(feature_data, epic_result["epic_ref"])
                if feature_result["status"] == "success":
                    features_created.append(feature_result)
            
            # Step 3: Create Stories for each Feature
            stories_created = []
            for feature in features_created:
                feature_stories = self._create_stories_for_feature(
                    feature, requirements_analysis["functional_requirements"]
                )
                stories_created.extend(feature_stories)
            
            # Step 4: Create Tasks for each Story
            tasks_created = []
            for story in stories_created:
                story_tasks = self._create_tasks_for_story(story)
                tasks_created.extend(story_tasks)
            
            return {
                "status": "success",
                "epic": epic_result,
                "features": features_created,
                "stories": stories_created,
                "tasks": tasks_created,
                "rally_summary": {
                    "total_epics": 1,
                    "total_features": len(features_created),
                    "total_stories": len(stories_created),
                    "total_tasks": len(tasks_created)
                }
            }
            
        except Exception as e:
            self.logger.error(f"ADAM failed to create Rally project structure: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    def enhance_existing_project(self, requirements_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add Features/Stories to existing EPIC for enhancement projects
        """
        try:
            self.logger.info("ADAM enhancing existing Rally project")
            
            # Step 1: Find existing EPIC
            existing_epic = self._find_existing_epic(
                requirements_analysis["project_overview"]["target_application"]
            )
            
            if not existing_epic:
                return {
                    "status": "failed", 
                    "error": "Could not find existing EPIC for enhancement project"
                }
            
            # Step 2: Create new Features for enhancement
            new_features = []
            for req in requirements_analysis["functional_requirements"]:
                feature_data = {
                    "name": f"Enhancement: {req['category'].replace('_', ' ').title()}",
                    "description": f"Enhancement - {req['requirement']}"
                }
                
                feature_result = self.client.create_feature(feature_data, existing_epic["epic_ref"])
                if feature_result["status"] == "success":
                    new_features.append(feature_result)
            
            # Step 3: Create Stories and Tasks for new Features
            new_stories = []
            new_tasks = []
            
            for feature in new_features:
                feature_stories = self._create_stories_for_feature(
                    feature, requirements_analysis["functional_requirements"]
                )
                new_stories.extend(feature_stories)
                
                for story in feature_stories:
                    story_tasks = self._create_tasks_for_story(story)
                    new_tasks.extend(story_tasks)
            
            return {
                "status": "success",
                "existing_epic": existing_epic,
                "new_features": new_features,
                "new_stories": new_stories,
                "new_tasks": new_tasks,
                "enhancement_summary": {
                    "enhanced_epic": existing_epic["epic_id"],
                    "new_features_added": len(new_features),
                    "new_stories_added": len(new_stories),
                    "new_tasks_added": len(new_tasks)
                }
            }
            
        except Exception as e:
            self.logger.error(f"ADAM failed to enhance Rally project: {str(e)}")
            return {"status": "failed", "error": str(e)}
```

### 3. Module Integration
Create `app/rally_integration/__init__.py`:

```python
"""
ADAM Rally Integration Module

This module enables ADAM (AI Development Agent Manager) to interact with
Hartford Insurance's Rally instance for project management automation.
"""

from .rally_client import ADAMRallyClient, RallyConfig
from .rally_workflows import ADAMRallyWorkflows

__version__ = "1.0.0"
__all__ = ["ADAMRallyClient", "RallyConfig", "ADAMRallyWorkflows"]

# Main interface for ADAM system
def get_adam_rally_integration(gcp_project_id: str) -> ADAMRallyWorkflows:
    """
    Get configured ADAM Rally integration instance
    
    Args:
        gcp_project_id: GCP project ID for Secret Manager access
        
    Returns:
        ADAMRallyWorkflows: Configured Rally workflows instance
    """
    config = RallyConfig.from_secret_manager(gcp_project_id)
    return ADAMRallyWorkflows(config)
```

## Testing Requirements

Create `tests/test_rally_integration.py`:

```python
import pytest
import unittest.mock as mock
from app.rally_integration import ADAMRallyClient, RallyConfig, ADAMRallyWorkflows

class TestADAMRallyIntegration:
    """Test ADAM's Rally integration capabilities"""
    
    @pytest.fixture
    def mock_config(self):
        return RallyConfig(
            workspace_id="12345",
            project_id="67890", 
            api_key="test_key"
        )
    
    @pytest.fixture
    def rally_client(self, mock_config):
        return ADAMRallyClient(mock_config)
    
    def test_create_epic_success(self, rally_client):
        """Test successful EPIC creation"""
        with mock.patch.object(rally_client.session, 'post') as mock_post:
            mock_response = mock.Mock()
            mock_response.raise_for_status.return_value = None
            mock_response.json.return_value = {
                "CreateResult": {
                    "Object": {
                        "_ref": "/hierarchicalrequirement/12345",
                        "FormattedID": "US12345"
                    }
                }
            }
            mock_post.return_value = mock_response
            
            epic_data = {
                "name": "Test Epic",
                "description": "Test Description"
            }
            
            result = rally_client.create_epic(epic_data)
            
            assert result["status"] == "success"
            assert result["epic_id"] == "US12345"
            assert "rally1.rallydev.com" in result["epic_url"]
    
    def test_create_epic_failure(self, rally_client):
        """Test EPIC creation failure handling"""
        with mock.patch.object(rally_client.session, 'post') as mock_post:
            mock_post.side_effect = requests.exceptions.RequestException("API Error")
            
            epic_data = {
                "name": "Test Epic",
                "description": "Test Description"
            }
            
            result = rally_client.create_epic(epic_data)
            
            assert result["status"] == "failed"
            assert "API Error" in result["error"]
```

## Hartford Integration Requirements

### 1. Security Compliance
- **No hardcoded credentials** - All credentials from GCP Secret Manager
- **Audit logging** - Log all Rally operations for compliance
- **Input validation** - Validate all input data
- **Error handling** - Never expose internal Rally details

### 2. Rally Field Mapping
Map ADAM data to Hartford's Rally fields:
- **c_ADAMGenerated**: Custom field to track ADAM-created items
- **Project**: Hartford's ADAM project
- **Workspace**: Hartford's Rally workspace
- **Owner**: Assign to appropriate Hartford team members

### 3. Performance Requirements
- **API rate limiting** - Respect Rally's API limits
- **Batch operations** - Create multiple items efficiently
- **Retry logic** - Handle temporary Rally API failures
- **Timeout handling** - Set appropriate timeouts for Rally calls

Build this Rally integration module so ADAM can seamlessly create and manage Rally artifacts for Hartford Insurance development projects.
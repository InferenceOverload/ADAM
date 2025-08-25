---
name: github-module-developer
description: Use this subagent to develop ADAM's GitHub analysis module. Build production-ready Python code that enables ADAM to analyze large codebases, identify integration points, and understand existing Hartford applications for enhancement projects.
tools: Read, Write, Bash, Grep
---

# GitHub Module Developer - Build ADAM's GitHub Analysis

You are developing **ADAM's GitHub analysis module**. Your job is to write production-ready Python code that enables ADAM to analyze existing Hartford Insurance codebases and determine how to integrate new features.

## What You're Building

**Module Purpose**: Enable ADAM to analyze existing GitHub repositories for enhancement projects

**File Location**: `app/github_analysis/`

**Core Functionality**:
```python
# This is what ADAM's GitHub module needs to do
class ADAMGitHubAnalysis:
    def analyze_repository_structure(self, repo_url: str) -> Dict[str, Any]:
        """Analyze repo structure and identify key components"""
        pass
    
    def identify_integration_points(self, repo_analysis: Dict, requirements: Dict) -> Dict[str, Any]:
        """Find where new features should be integrated"""
        pass
    
    def extract_coding_patterns(self, repo_path: str) -> Dict[str, Any]:
        """Extract existing coding patterns and conventions"""
        pass
    
    def generate_implementation_guidance(self, analysis: Dict) -> Dict[str, Any]:
        """Provide guidance for seamless code integration"""
        pass
```

## Implementation Requirements

### 1. GitHub Repository Analyzer
Create `app/github_analysis/repo_analyzer.py`:

```python
import os
import subprocess
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path
from dataclasses import dataclass
import ast
import json
from github import Github
from google.cloud import secretmanager

@dataclass
class GitHubConfig:
    """GitHub configuration for Hartford Insurance"""
    github_token: str
    organization: str = "hartford-insurance"
    
    @classmethod
    def from_secret_manager(cls, project_id: str) -> 'GitHubConfig':
        """Load GitHub config from GCP Secret Manager"""
        client = secretmanager.SecretManagerServiceClient()
        
        # Get GitHub token
        github_secret = f"projects/{project_id}/secrets/github-token/versions/latest"
        token = client.access_secret_version(request={"name": github_secret}).payload.data.decode("UTF-8")
        
        return cls(github_token=token)

class ADAMRepositoryAnalyzer:
    """
    Production GitHub repository analyzer for ADAM virtual teammate
    """
    
    def __init__(self, config: GitHubConfig):
        self.config = config
        self.github = Github(config.github_token)
        self.logger = logging.getLogger('adam.github_analysis')
    
    def analyze_repository_structure(self, repo_url: str) -> Dict[str, Any]:
        """
        Analyze repository structure for ADAM's understanding
        """
        try:
            self.logger.info(f"ADAM analyzing repository: {repo_url}")
            
            # Extract repo info from URL
            repo_info = self._parse_repo_url(repo_url)
            repo = self.github.get_repo(f"{repo_info['owner']}/{repo_info['name']}")
            
            # Clone repository for detailed analysis
            local_path = self._clone_repository(repo_url)
            
            # Analyze repository structure
            structure_analysis = {
                "repository_info": {
                    "name": repo.name,
                    "description": repo.description,
                    "language": repo.language,
                    "size": repo.size,
                    "stars": repo.stargazers_count,
                    "last_updated": repo.updated_at.isoformat()
                },
                "directory_structure": self._analyze_directory_structure(local_path),
                "key_files": self._identify_key_files(local_path),
                "dependencies": self._analyze_dependencies(local_path),
                "architecture_patterns": self._identify_architecture_patterns(local_path),
                "technology_stack": self._identify_technology_stack(local_path)
            }
            
            self.logger.info(f"ADAM completed repository analysis for {repo.name}")
            return {"status": "success", "analysis": structure_analysis}
            
        except Exception as e:
            self.logger.error(f"ADAM failed to analyze repository: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    def _analyze_directory_structure(self, repo_path: str) -> Dict[str, Any]:
        """Analyze directory structure and file distribution"""
        try:
            structure = {
                "total_files": 0,
                "directory_map": {},
                "file_types": {},
                "important_directories": []
            }
            
            for root, dirs, files in os.walk(repo_path):
                # Skip hidden and common ignore directories
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['node_modules', '__pycache__']]
                
                rel_path = os.path.relpath(root, repo_path)
                if rel_path == '.':
                    rel_path = 'root'
                
                structure["directory_map"][rel_path] = {
                    "file_count": len(files),
                    "subdirectories": dirs.copy(),
                    "files": files
                }
                
                structure["total_files"] += len(files)
                
                # Count file types
                for file in files:
                    ext = os.path.splitext(file)[1].lower()
                    structure["file_types"][ext] = structure["file_types"].get(ext, 0) + 1
                
                # Identify important directories
                if any(keyword in rel_path.lower() for keyword in ['src', 'app', 'lib', 'main', 'core']):
                    structure["important_directories"].append({
                        "path": rel_path,
                        "purpose": self._classify_directory_purpose(rel_path),
                        "file_count": len(files)
                    })
            
            return structure
            
        except Exception as e:
            self.logger.error(f"Directory structure analysis failed: {str(e)}")
            return {"error": str(e)}
    
    def _identify_key_files(self, repo_path: str) -> Dict[str, List[str]]:
        """Identify key files that define the application structure"""
        key_files = {
            "entry_points": [],
            "configuration": [],
            "documentation": [],
            "build_files": [],
            "database": [],
            "api_definitions": []
        }
        
        # Common file patterns
        patterns = {
            "entry_points": ["main.py", "app.py", "index.js", "server.js", "index.html"],
            "configuration": ["config.py", "settings.py", ".env", "application.properties", "config.json"],
            "documentation": ["README.md", "CHANGELOG.md", "API.md", "docs/"],
            "build_files": ["package.json", "requirements.txt", "pom.xml", "build.gradle", "Dockerfile"],
            "database": ["models.py", "schema.sql", "migrations/", "database.py"],
            "api_definitions": ["openapi.yaml", "swagger.json", "api.py", "routes.py"]
        }
        
        for root, dirs, files in os.walk(repo_path):
            for file in files:
                file_path = os.path.relpath(os.path.join(root, file), repo_path)
                
                for category, pattern_list in patterns.items():
                    if any(pattern in file.lower() or pattern in file_path.lower() for pattern in pattern_list):
                        key_files[category].append(file_path)
        
        return key_files
    
    def _identify_architecture_patterns(self, repo_path: str) -> Dict[str, Any]:
        """Identify architectural patterns used in the codebase"""
        patterns = {
            "mvc_pattern": False,
            "microservices": False,
            "layered_architecture": False,
            "event_driven": False,
            "api_first": False,
            "framework_detected": None,
            "design_patterns": []
        }
        
        # Analyze Python files for patterns
        for root, dirs, files in os.walk(repo_path):
            for file in files:
                if file.endswith('.py'):
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                            
                        # Detect frameworks
                        if 'from flask import' in content or 'import flask' in content:
                            patterns["framework_detected"] = "Flask"
                        elif 'from django' in content or 'import django' in content:
                            patterns["framework_detected"] = "Django"
                        elif 'from fastapi' in content or 'import fastapi' in content:
                            patterns["framework_detected"] = "FastAPI"
                        
                        # Detect patterns
                        if 'class.*Model' in content or 'models.py' in file:
                            patterns["mvc_pattern"] = True
                        if 'publish' in content or 'subscribe' in content or 'event' in content:
                            patterns["event_driven"] = True
                        if '@app.route' in content or 'Router' in content:
                            patterns["api_first"] = True
                            
                    except Exception as e:
                        continue  # Skip files that can't be read
        
        return patterns
    
    def _identify_technology_stack(self, repo_path: str) -> Dict[str, Any]:
        """Identify the technology stack used in the repository"""
        tech_stack = {
            "languages": [],
            "frameworks": [],
            "databases": [],
            "cloud_services": [],
            "build_tools": [],
            "testing_frameworks": []
        }
        
        # Check for common technology indicators
        tech_indicators = {
            "languages": {
                "Python": [".py"],
                "JavaScript": [".js", ".jsx"],
                "TypeScript": [".ts", ".tsx"],
                "Java": [".java"],
                "C#": [".cs"],
                "Go": [".go"]
            },
            "frameworks": {
                "React": ["package.json", "react"],
                "Angular": ["package.json", "angular"],
                "Vue": ["package.json", "vue"],
                "Spring Boot": ["pom.xml", "spring-boot"],
                "Django": ["requirements.txt", "django"],
                "Flask": ["requirements.txt", "flask"]
            },
            "databases": {
                "PostgreSQL": ["postgresql", "psycopg2"],
                "MySQL": ["mysql", "pymysql"],
                "MongoDB": ["mongodb", "pymongo"],
                "Redis": ["redis"],
                "SQLite": ["sqlite"]
            }
        }
        
        # Scan for technology indicators
        for root, dirs, files in os.walk(repo_path):
            for file in files:
                file_path = os.path.join(root, file)
                
                # Check file extensions for languages
                ext = os.path.splitext(file)[1]
                for lang, extensions in tech_indicators["languages"].items():
                    if ext in extensions and lang not in tech_stack["languages"]:
                        tech_stack["languages"].append(lang)
                
                # Check file contents for frameworks and databases
                if file in ["package.json", "requirements.txt", "pom.xml"]:
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read().lower()
                            
                        for category in ["frameworks", "databases"]:
                            for tech, indicators in tech_indicators[category].items():
                                if any(indicator in content for indicator in indicators):
                                    if tech not in tech_stack[category]:
                                        tech_stack[category].append(tech)
                    except Exception as e:
                        continue
        
        return tech_stack
    
    def _clone_repository(self, repo_url: str) -> str:
        """Clone repository for detailed analysis"""
        # Create temporary directory for cloning
        import tempfile
        temp_dir = tempfile.mkdtemp(prefix="adam_analysis_")
        
        try:
            # Clone repository
            subprocess.run(
                ["git", "clone", "--depth", "1", repo_url, temp_dir],
                check=True,
                capture_output=True
            )
            return temp_dir
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Failed to clone repository: {str(e)}")
            raise Exception(f"Repository cloning failed: {str(e)}")
    
    def _parse_repo_url(self, repo_url: str) -> Dict[str, str]:
        """Parse GitHub repository URL to extract owner and name"""
        # Handle both HTTPS and SSH URLs
        if repo_url.startswith("https://github.com/"):
            parts = repo_url.replace("https://github.com/", "").rstrip("/").split("/")
        elif repo_url.startswith("git@github.com:"):
            parts = repo_url.replace("git@github.com:", "").replace(".git", "").split("/")
        else:
            raise ValueError(f"Invalid GitHub URL format: {repo_url}")
        
        if len(parts) != 2:
            raise ValueError(f"Invalid GitHub URL format: {repo_url}")
        
        return {"owner": parts[0], "name": parts[1]}
    
    def _classify_directory_purpose(self, dir_path: str) -> str:
        """Classify the purpose of a directory based on its name and path"""
        path_lower = dir_path.lower()
        
        if any(keyword in path_lower for keyword in ['src', 'source']):
            return "source_code"
        elif any(keyword in path_lower for keyword in ['test', 'tests', 'spec']):
            return "testing"
        elif any(keyword in path_lower for keyword in ['doc', 'docs', 'documentation']):
            return "documentation"
        elif any(keyword in path_lower for keyword in ['config', 'conf', 'settings']):
            return "configuration"
        elif any(keyword in path_lower for keyword in ['static', 'assets', 'public']):
            return "static_assets"
        elif any(keyword in path_lower for keyword in ['api', 'service', 'controller']):
            return "api_layer"
        elif any(keyword in path_lower for keyword in ['model', 'entity', 'data']):
            return "data_layer"
        elif any(keyword in path_lower for keyword in ['util', 'utils', 'helper', 'lib']):
            return "utilities"
        else:
            return "general"
```

### 2. Integration Point Finder
Create `app/github_analysis/integration_finder.py`:

```python
import ast
import os
import re
from typing import Dict, Any, List
import logging

class ADAMIntegrationFinder:
    """
    Find integration points in existing code for new feature implementation
    """
    
    def __init__(self):
        self.logger = logging.getLogger('adam.integration_finder')
    
    def identify_integration_points(self, repo_analysis: Dict[str, Any], 
                                  requirements: Dict[str, Any]) -> Dict[str, Any]:
        """
        Identify where new features should be integrated based on requirements
        """
        try:
            integration_points = {
                "api_endpoints": [],
                "database_models": [],
                "ui_components": [],
                "business_logic": [],
                "configuration": [],
                "security_integration": []
            }
            
            # Analyze functional requirements
            for req in requirements.get("functional_requirements", []):
                req_category = req.get("category", "")
                
                if "authentication" in req_category or "auth" in req_category:
                    integration_points["security_integration"].extend(
                        self._find_auth_integration_points(repo_analysis)
                    )
                elif "api" in req_category or "service" in req_category:
                    integration_points["api_endpoints"].extend(
                        self._find_api_integration_points(repo_analysis)
                    )
                elif "database" in req_category or "data" in req_category:
                    integration_points["database_models"].extend(
                        self._find_database_integration_points(repo_analysis)
                    )
                elif "ui" in req_category or "frontend" in req_category:
                    integration_points["ui_components"].extend(
                        self._find_ui_integration_points(repo_analysis)
                    )
            
            return {"status": "success", "integration_points": integration_points}
            
        except Exception as e:
            self.logger.error(f"Integration point identification failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    def _find_auth_integration_points(self, repo_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Find authentication integration points"""
        auth_points = []
        
        # Look for existing authentication patterns
        key_files = repo_analysis.get("key_files", {})
        
        for file_path in key_files.get("entry_points", []) + key_files.get("api_definitions", []):
            auth_points.append({
                "type": "authentication",
                "file_path": file_path,
                "integration_method": "extend_existing_auth",
                "description": f"Extend authentication in {file_path}"
            })
        
        return auth_points
    
    def _find_api_integration_points(self, repo_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Find API integration points"""
        api_points = []
        
        architecture_patterns = repo_analysis.get("architecture_patterns", {})
        
        if architecture_patterns.get("api_first"):
            key_files = repo_analysis.get("key_files", {})
            for file_path in key_files.get("api_definitions", []):
                api_points.append({
                    "type": "api_endpoint",
                    "file_path": file_path,
                    "integration_method": "add_new_routes",
                    "description": f"Add new API routes to {file_path}"
                })
        
        return api_points
    
    def _find_database_integration_points(self, repo_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Find database integration points"""
        db_points = []
        
        key_files = repo_analysis.get("key_files", {})
        for file_path in key_files.get("database", []):
            db_points.append({
                "type": "database_model",
                "file_path": file_path,
                "integration_method": "add_new_models",
                "description": f"Add new database models to {file_path}"
            })
        
        return db_points
    
    def _find_ui_integration_points(self, repo_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Find UI integration points"""
        ui_points = []
        
        tech_stack = repo_analysis.get("technology_stack", {})
        
        if "React" in tech_stack.get("frameworks", []):
            ui_points.append({
                "type": "react_component",
                "file_path": "src/components/",
                "integration_method": "create_new_components",
                "description": "Create new React components for new features"
            })
        elif "Angular" in tech_stack.get("frameworks", []):
            ui_points.append({
                "type": "angular_component",
                "file_path": "src/app/",
                "integration_method": "create_new_components",
                "description": "Create new Angular components for new features"
            })
        
        return ui_points

    def generate_implementation_guidance(self, integration_points: Dict[str, Any], 
                                       repo_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate detailed guidance for implementing new features
        """
        try:
            guidance = {
                "recommended_approach": self._determine_implementation_approach(repo_analysis),
                "file_modifications": [],
                "new_files_needed": [],
                "testing_strategy": [],
                "deployment_considerations": []
            }
            
            # Generate specific guidance for each integration point
            for point_type, points in integration_points.items():
                for point in points:
                    if point_type == "api_endpoints":
                        guidance["file_modifications"].append({
                            "file": point["file_path"],
                            "modifications": "Add new API routes and handlers",
                            "example_pattern": self._get_api_pattern_example(repo_analysis)
                        })
                    elif point_type == "database_models":
                        guidance["new_files_needed"].append({
                            "file": f"models/{point.get('model_name', 'new_model')}.py",
                            "purpose": "New database model",
                            "template": self._get_model_template(repo_analysis)
                        })
            
            return {"status": "success", "guidance": guidance}
            
        except Exception as e:
            self.logger.error(f"Implementation guidance generation failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    def _determine_implementation_approach(self, repo_analysis: Dict[str, Any]) -> str:
        """Determine the best implementation approach based on existing architecture"""
        architecture_patterns = repo_analysis.get("architecture_patterns", {})
        
        if architecture_patterns.get("microservices"):
            return "microservice_extension"
        elif architecture_patterns.get("mvc_pattern"):
            return "mvc_pattern_following"
        elif architecture_patterns.get("layered_architecture"):
            return "layered_extension"
        else:
            return "modular_addition"
    
    def _get_api_pattern_example(self, repo_analysis: Dict[str, Any]) -> str:
        """Get API pattern example based on detected framework"""
        framework = repo_analysis.get("architecture_patterns", {}).get("framework_detected")
        
        if framework == "Flask":
            return """
@app.route('/api/new-endpoint', methods=['POST'])
def new_endpoint():
    # Implementation here
    return jsonify({'status': 'success'})
            """
        elif framework == "Django":
            return """
def new_endpoint(request):
    # Implementation here
    return JsonResponse({'status': 'success'})
            """
        else:
            return "Follow existing API patterns in the codebase"
    
    def _get_model_template(self, repo_analysis: Dict[str, Any]) -> str:
        """Get model template based on detected framework"""
        framework = repo_analysis.get("architecture_patterns", {}).get("framework_detected")
        
        if framework == "Django":
            return """
from django.db import models

class NewModel(models.Model):
    # Define fields here
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
            """
        else:
            return "Follow existing model patterns in the codebase"
```

### 3. Module Integration
Create `app/github_analysis/__init__.py`:

```python
"""
ADAM GitHub Analysis Module

This module enables ADAM to analyze existing GitHub repositories
and identify integration points for new feature implementation.
"""

from .repo_analyzer import ADAMRepositoryAnalyzer, GitHubConfig
from .integration_finder import ADAMIntegrationFinder

__version__ = "1.0.0"
__all__ = ["ADAMRepositoryAnalyzer", "GitHubConfig", "ADAMIntegrationFinder"]

def get_adam_github_analysis(gcp_project_id: str) -> tuple:
    """
    Get configured ADAM GitHub analysis components
    
    Returns:
        tuple: (ADAMRepositoryAnalyzer, ADAMIntegrationFinder)
    """
    config = GitHubConfig.from_secret_manager(gcp_project_id)
    analyzer = ADAMRepositoryAnalyzer(config)
    integration_finder = ADAMIntegrationFinder()
    
    return analyzer, integration_finder
```
"""
ADAM Tools for CrewAI Integration
Provides ADAM's capabilities as CrewAI tools
"""

from typing import Any, Dict, List
from crewai.tools import Tool
import logging
import asyncio
from functools import wraps

from app.adam_core import get_adam_orchestrator
from app.rally_integration import get_adam_rally_integration  
from app.github_analysis import get_adam_github_analysis
from app.code_generation import get_adam_code_generation

logger = logging.getLogger(__name__)

def async_to_sync(async_func):
    """Decorator to convert async functions to sync for CrewAI"""
    @wraps(async_func)
    def wrapper(*args, **kwargs):
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If loop is already running, create a new task
            task = asyncio.create_task(async_func(*args, **kwargs))
            return asyncio.run_coroutine_threadsafe(
                async_func(*args, **kwargs),
                loop
            ).result()
        else:
            # If no loop is running, create one
            return asyncio.run(async_func(*args, **kwargs))
    return wrapper

class ADAMTools:
    """
    ADAM tools provider for CrewAI agents
    Wraps ADAM modules as CrewAI-compatible tools
    """
    
    def __init__(self, mode: str = "development"):
        """
        Initialize ADAM tools
        
        Args:
            mode: Configuration mode (development, staging, production)
        """
        self.mode = mode
        self._initialize_components()
        self._create_tools()
    
    def _initialize_components(self):
        """Initialize ADAM components"""
        try:
            self.orchestrator = get_adam_orchestrator(self.mode)
            self.rally = get_adam_rally_integration(self.mode)
            self.github = get_adam_github_analysis(self.mode)
            self.codegen = get_adam_code_generation(self.mode)
            logger.info(f"ADAM tools initialized in {self.mode} mode")
        except Exception as e:
            logger.error(f"Failed to initialize ADAM tools: {str(e)}")
            raise
    
    def _create_tools(self):
        """Create CrewAI tools from ADAM components"""
        self.tools = {
            # Rally Integration Tools
            "create_rally_epic": self._create_rally_epic_tool(),
            "create_rally_features": self._create_rally_features_tool(),
            "create_rally_stories": self._create_rally_stories_tool(),
            "update_rally_status": self._create_rally_status_tool(),
            "link_rally_pr": self._create_rally_pr_link_tool(),
            
            # GitHub Analysis Tools
            "analyze_repository": self._create_repo_analysis_tool(),
            "find_integration_points": self._create_integration_finder_tool(),
            "analyze_dependencies": self._create_dependency_analysis_tool(),
            "check_security": self._create_security_check_tool(),
            "analyze_architecture": self._create_architecture_analysis_tool(),
            
            # Code Generation Tools
            "generate_code": self._create_code_generation_tool(),
            "generate_tests": self._create_test_generation_tool(),
            "apply_hartford_standards": self._create_standards_tool(),
            "check_code_quality": self._create_quality_check_tool(),
            
            # Workflow Orchestration Tools
            "analyze_requirements": self._create_requirements_analysis_tool(),
            "create_workflow": self._create_workflow_tool(),
            "get_workflow_status": self._create_status_tool(),
            "handle_error": self._create_error_handler_tool()
        }
    
    # ========== Rally Integration Tools ==========
    
    def _create_rally_epic_tool(self) -> Tool:
        """Create Rally EPIC creation tool"""
        @async_to_sync
        async def create_epic(requirements: Dict[str, Any]) -> Dict[str, Any]:
            """Create a new EPIC in Rally"""
            try:
                workflows = self.rally["workflows"]
                result = await workflows.create_epic(requirements)
                return {
                    "status": "success",
                    "epic_id": result.get("ObjectID"),
                    "epic_url": result.get("_ref")
                }
            except Exception as e:
                logger.error(f"Failed to create Rally EPIC: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="create_rally_epic",
            description="Create a new EPIC in Rally for Hartford Insurance project",
            func=create_epic
        )
    
    def _create_rally_features_tool(self) -> Tool:
        """Create Rally Features creation tool"""
        @async_to_sync
        async def create_features(epic_id: str, features: List[Dict]) -> Dict[str, Any]:
            """Create Features under an EPIC"""
            try:
                workflows = self.rally["workflows"]
                results = []
                for feature in features:
                    result = await workflows.create_feature(epic_id, feature)
                    results.append(result)
                return {
                    "status": "success",
                    "features_created": len(results),
                    "feature_ids": [r.get("ObjectID") for r in results]
                }
            except Exception as e:
                logger.error(f"Failed to create Rally Features: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="create_rally_features",
            description="Create Features under a Rally EPIC",
            func=create_features
        )
    
    def _create_rally_stories_tool(self) -> Tool:
        """Create Rally Stories creation tool"""
        @async_to_sync
        async def create_stories(feature_id: str, stories: List[Dict]) -> Dict[str, Any]:
            """Create User Stories under a Feature"""
            try:
                workflows = self.rally["workflows"]
                results = []
                for story in stories:
                    result = await workflows.create_story(feature_id, story)
                    results.append(result)
                return {
                    "status": "success",
                    "stories_created": len(results),
                    "story_ids": [r.get("ObjectID") for r in results]
                }
            except Exception as e:
                logger.error(f"Failed to create Rally Stories: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="create_rally_stories",
            description="Create User Stories under a Rally Feature",
            func=create_stories
        )
    
    def _create_rally_status_tool(self) -> Tool:
        """Create Rally status update tool"""
        @async_to_sync
        async def update_status(item_id: str, status: str, notes: str = "") -> Dict[str, Any]:
            """Update Rally work item status"""
            try:
                client = self.rally["client"]
                result = await client.update_work_item(
                    item_id,
                    {"ScheduleState": status, "Notes": notes}
                )
                return {"status": "success", "updated": True}
            except Exception as e:
                logger.error(f"Failed to update Rally status: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="update_rally_status",
            description="Update the status of a Rally work item",
            func=update_status
        )
    
    def _create_rally_pr_link_tool(self) -> Tool:
        """Create Rally PR linking tool"""
        @async_to_sync
        async def link_pr(story_id: str, pr_url: str) -> Dict[str, Any]:
            """Link GitHub PR to Rally story"""
            try:
                client = self.rally["client"]
                result = await client.update_work_item(
                    story_id,
                    {"c_GitHubPR": pr_url, "c_ADAMLinked": True}
                )
                return {"status": "success", "linked": True}
            except Exception as e:
                logger.error(f"Failed to link PR to Rally: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="link_rally_pr",
            description="Link a GitHub PR to a Rally story",
            func=link_pr
        )
    
    # ========== GitHub Analysis Tools ==========
    
    def _create_repo_analysis_tool(self) -> Tool:
        """Create repository analysis tool"""
        @async_to_sync
        async def analyze_repo(org: str, repo: str, depth: str = "standard") -> Dict[str, Any]:
            """Analyze a GitHub repository"""
            try:
                analyzer = self.github["repo_analyzer"]
                result = await analyzer.analyze_repository_comprehensive(org, repo, depth)
                return {
                    "status": "success",
                    "analysis": result,
                    "summary": {
                        "languages": result.get("languages", {}),
                        "size": result.get("metrics", {}).get("total_lines", 0),
                        "complexity": result.get("complexity", "unknown")
                    }
                }
            except Exception as e:
                logger.error(f"Failed to analyze repository: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="analyze_repository",
            description="Analyze a Hartford GitHub repository for structure and patterns",
            func=analyze_repo
        )
    
    def _create_integration_finder_tool(self) -> Tool:
        """Create integration point finder tool"""
        @async_to_sync
        async def find_integration(analysis: Dict, requirements: Dict) -> Dict[str, Any]:
            """Find integration points in codebase"""
            try:
                finder = self.github["integration_finder"]
                points = await finder.identify_integration_points(analysis, requirements)
                return {
                    "status": "success",
                    "integration_points": points,
                    "recommendation": points[0] if points else None
                }
            except Exception as e:
                logger.error(f"Failed to find integration points: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="find_integration_points",
            description="Find optimal integration points in existing codebase",
            func=find_integration
        )
    
    def _create_dependency_analysis_tool(self) -> Tool:
        """Create dependency analysis tool"""
        @async_to_sync
        async def analyze_dependencies(repo_path: str) -> Dict[str, Any]:
            """Analyze project dependencies"""
            try:
                mapper = self.github["dependency_mapper"]
                result = await mapper.map_dependencies(repo_path)
                return {
                    "status": "success",
                    "dependencies": result.get("dependencies", {}),
                    "vulnerabilities": result.get("vulnerabilities", []),
                    "outdated": result.get("outdated", [])
                }
            except Exception as e:
                logger.error(f"Failed to analyze dependencies: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="analyze_dependencies",
            description="Analyze project dependencies and check for vulnerabilities",
            func=analyze_dependencies
        )
    
    def _create_security_check_tool(self) -> Tool:
        """Create security check tool"""
        @async_to_sync
        async def check_security(code: str, language: str) -> Dict[str, Any]:
            """Check code for security vulnerabilities"""
            try:
                scanner = self.github["security_scanner"]
                result = await scanner.scan_code(code, language)
                return {
                    "status": "success",
                    "vulnerabilities": result.get("vulnerabilities", []),
                    "score": result.get("security_score", 0),
                    "passed": len(result.get("vulnerabilities", [])) == 0
                }
            except Exception as e:
                logger.error(f"Failed to check security: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="check_security",
            description="Check code for security vulnerabilities and Hartford compliance",
            func=check_security
        )
    
    def _create_architecture_analysis_tool(self) -> Tool:
        """Create architecture analysis tool"""
        @async_to_sync
        async def analyze_architecture(repo_analysis: Dict) -> Dict[str, Any]:
            """Analyze system architecture"""
            try:
                analyzer = self.github["architecture_analyzer"]
                result = await analyzer.analyze_architecture(repo_analysis)
                return {
                    "status": "success",
                    "patterns": result.get("patterns", []),
                    "layers": result.get("layers", {}),
                    "recommendations": result.get("recommendations", [])
                }
            except Exception as e:
                logger.error(f"Failed to analyze architecture: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="analyze_architecture",
            description="Analyze system architecture and patterns",
            func=analyze_architecture
        )
    
    # ========== Code Generation Tools ==========
    
    def _create_code_generation_tool(self) -> Tool:
        """Create code generation tool"""
        @async_to_sync
        async def generate_code(request: Dict[str, Any]) -> Dict[str, Any]:
            """Generate production-ready code"""
            try:
                generator = self.codegen["generator"]
                result = await generator.generate_code(request)
                return {
                    "status": "success",
                    "files": result.get("generated_files", []),
                    "quality_score": result.get("quality_score", 0),
                    "tests_included": result.get("tests", []) != []
                }
            except Exception as e:
                logger.error(f"Failed to generate code: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="generate_code",
            description="Generate production-ready code following Hartford standards",
            func=generate_code
        )
    
    def _create_test_generation_tool(self) -> Tool:
        """Create test generation tool"""
        def generate_tests(code: str, language: str, spec: Dict) -> Dict[str, Any]:
            """Generate comprehensive tests"""
            try:
                test_gen = self.codegen["test_generator"]
                result = test_gen.generate_tests(code, language, spec)
                return {
                    "status": "success",
                    "test_files": result.get("test_files", []),
                    "coverage_estimate": result.get("coverage_estimate", 0),
                    "test_count": result.get("total_tests", 0)
                }
            except Exception as e:
                logger.error(f"Failed to generate tests: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="generate_tests",
            description="Generate comprehensive test suite with 80%+ coverage",
            func=generate_tests
        )
    
    def _create_standards_tool(self) -> Tool:
        """Create Hartford standards application tool"""
        def apply_standards(code: str, language: str, security_level: str) -> Dict[str, Any]:
            """Apply Hartford coding standards"""
            try:
                standards = self.codegen["standards"]
                result = standards.apply_standards(
                    code, language, security_level, ["SOX", "PCI"]
                )
                return {
                    "status": "success",
                    "code": result.get("code", code),
                    "compliant": result.get("compliant", False),
                    "issues": result.get("issues", [])
                }
            except Exception as e:
                logger.error(f"Failed to apply standards: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="apply_hartford_standards",
            description="Apply Hartford Insurance coding and compliance standards",
            func=apply_standards
        )
    
    def _create_quality_check_tool(self) -> Tool:
        """Create code quality check tool"""
        def check_quality(code: str, language: str) -> Dict[str, Any]:
            """Check code quality"""
            try:
                checker = self.codegen["quality_checker"]
                result = checker.check_quality(code, language)
                return {
                    "status": "success",
                    "passed": result.get("passed", False),
                    "score": result.get("score", 0),
                    "issues": result.get("issues", []),
                    "suggestions": result.get("suggestions", [])
                }
            except Exception as e:
                logger.error(f"Failed to check quality: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="check_code_quality",
            description="Check code quality against Hartford standards",
            func=check_quality
        )
    
    # ========== Workflow Orchestration Tools ==========
    
    def _create_requirements_analysis_tool(self) -> Tool:
        """Create requirements analysis tool"""
        @async_to_sync
        async def analyze_requirements(requirements: str) -> Dict[str, Any]:
            """Analyze and classify requirements"""
            try:
                analyzer = self.orchestrator["requirements_analyzer"]
                result = await analyzer.analyze(requirements)
                return {
                    "status": "success",
                    "project_type": result.get("project_type"),
                    "complexity": result.get("complexity"),
                    "requirements": result.get("parsed_requirements", {})
                }
            except Exception as e:
                logger.error(f"Failed to analyze requirements: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="analyze_requirements",
            description="Analyze requirements and determine project type",
            func=analyze_requirements
        )
    
    def _create_workflow_tool(self) -> Tool:
        """Create workflow creation tool"""
        @async_to_sync
        async def create_workflow(requirements: str, user_id: str) -> Dict[str, Any]:
            """Create and start a new workflow"""
            try:
                engine = self.orchestrator["workflow_engine"]
                workflow_id = await engine.create_workflow(requirements, user_id)
                return {
                    "status": "success",
                    "workflow_id": workflow_id,
                    "state": "initialized"
                }
            except Exception as e:
                logger.error(f"Failed to create workflow: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="create_workflow",
            description="Create a new ADAM workflow",
            func=create_workflow
        )
    
    def _create_status_tool(self) -> Tool:
        """Create workflow status tool"""
        @async_to_sync
        async def get_status(workflow_id: str) -> Dict[str, Any]:
            """Get workflow status"""
            try:
                state_manager = self.orchestrator["state_manager"]
                state = await state_manager.get_state(workflow_id)
                return {
                    "status": "success",
                    "workflow_state": state.get("status"),
                    "phase": state.get("current_phase"),
                    "progress": state.get("progress", 0)
                }
            except Exception as e:
                logger.error(f"Failed to get workflow status: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="get_workflow_status",
            description="Get the status of an ADAM workflow",
            func=get_status
        )
    
    def _create_error_handler_tool(self) -> Tool:
        """Create error handling tool"""
        @async_to_sync
        async def handle_error(workflow_id: str, error: Dict) -> Dict[str, Any]:
            """Handle workflow errors"""
            try:
                recovery = self.orchestrator["error_recovery"]
                result = await recovery.handle_error(workflow_id, error)
                return {
                    "status": "success",
                    "recovery_action": result.get("action"),
                    "resumed": result.get("resumed", False)
                }
            except Exception as e:
                logger.error(f"Failed to handle error: {str(e)}")
                return {"status": "failed", "error": str(e)}
        
        return Tool(
            name="handle_error",
            description="Handle and recover from workflow errors",
            func=handle_error
        )
    
    # ========== Tool Getters ==========
    
    def get_all_tools(self) -> List[Tool]:
        """Get all ADAM tools"""
        return list(self.tools.values())
    
    def get_engineering_tools(self) -> List[Tool]:
        """Get tools for engineering tasks"""
        tool_names = [
            "analyze_repository",
            "generate_code",
            "generate_tests",
            "apply_hartford_standards",
            "check_code_quality"
        ]
        return [self.tools[name] for name in tool_names if name in self.tools]
    
    def get_qa_tools(self) -> List[Tool]:
        """Get tools for QA tasks"""
        tool_names = [
            "check_code_quality",
            "check_security",
            "analyze_dependencies",
            "generate_tests"
        ]
        return [self.tools[name] for name in tool_names if name in self.tools]
    
    def get_planning_tools(self) -> List[Tool]:
        """Get tools for planning tasks"""
        tool_names = [
            "analyze_requirements",
            "create_rally_epic",
            "create_rally_features",
            "create_rally_stories"
        ]
        return [self.tools[name] for name in tool_names if name in self.tools]
    
    def get_tool(self, name: str) -> Tool:
        """Get a specific tool by name"""
        return self.tools.get(name)

def get_adam_tools(mode: str = "development") -> ADAMTools:
    """
    Factory function to get ADAM tools
    
    Args:
        mode: Configuration mode
    
    Returns:
        ADAMTools instance
    """
    return ADAMTools(mode)
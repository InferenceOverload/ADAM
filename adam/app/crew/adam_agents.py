"""
ADAM-specific CrewAI agents for Hartford Insurance
Integrates ADAM's capabilities with CrewAI orchestration
"""

from typing import Any, Dict, List, Optional
from crewai import Agent
from crewai.tools import Tool
import logging

from app.adam_core import get_adam_orchestrator
from app.rally_integration import get_adam_rally_integration
from app.github_analysis import get_adam_github_analysis
from app.code_generation import get_adam_code_generation

logger = logging.getLogger(__name__)

class ADAMAgents:
    """
    ADAM-specific agents for Hartford Insurance workflows
    These agents extend CrewAI with ADAM's enterprise capabilities
    """
    
    def __init__(self, mode: str = "development"):
        """
        Initialize ADAM agents
        
        Args:
            mode: Configuration mode (development, staging, production)
        """
        self.mode = mode
        self.llm = "vertex_ai/gemini-2.0-flash-001"
        self._initialize_tools()
    
    def _initialize_tools(self):
        """Initialize ADAM tools for agents"""
        # Get ADAM components
        self.adam_orchestrator = get_adam_orchestrator(self.mode)
        self.rally_integration = get_adam_rally_integration(self.mode)
        self.github_analysis = get_adam_github_analysis(self.mode)
        self.code_generation = get_adam_code_generation(self.mode)
        
        # Create CrewAI tools from ADAM components
        self.tools = self._create_tools()
    
    def _create_tools(self) -> List[Tool]:
        """Create CrewAI tools from ADAM components"""
        tools = []
        
        # Rally integration tools
        tools.append(Tool(
            name="create_rally_epic",
            description="Create a new EPIC in Rally for Hartford Insurance",
            func=lambda req: self.rally_integration["workflows"].create_epic(req)
        ))
        
        tools.append(Tool(
            name="create_rally_stories",
            description="Create Stories and Tasks in Rally",
            func=lambda req: self.rally_integration["workflows"].create_stories(req)
        ))
        
        # GitHub analysis tools
        tools.append(Tool(
            name="analyze_repository",
            description="Analyze existing Hartford repository for enhancement opportunities",
            func=lambda repo: self.github_analysis["repo_analyzer"].analyze_repository_comprehensive(
                "hartford-insurance", repo, "full"
            )
        ))
        
        tools.append(Tool(
            name="find_integration_points",
            description="Find optimal integration points in existing codebase",
            func=lambda req: self.github_analysis["integration_finder"].identify_integration_points(
                req["analysis"], req["requirements"]
            )
        ))
        
        # Code generation tools
        tools.append(Tool(
            name="generate_code",
            description="Generate production-ready code following Hartford standards",
            func=lambda req: self.code_generation["generator"].generate_code(req)
        ))
        
        tools.append(Tool(
            name="generate_tests",
            description="Generate comprehensive test suite",
            func=lambda req: self.code_generation["test_generator"].generate_tests(
                req["code"], req["language"], req["spec"]
            )
        ))
        
        return tools
    
    def requirements_analyst_agent(self) -> Agent:
        """
        ADAM Requirements Analyst Agent
        Analyzes requirements and determines NEW vs ENHANCEMENT
        """
        return Agent(
            name="ADAM Requirements Analyst",
            role="Senior Business Analyst",
            goal="Analyze requirements documents and classify projects for Hartford Insurance",
            backstory="""You are ADAM's requirements analysis specialist, trained on Hartford 
            Insurance's business domains including Claims, Policy, Underwriting, and Customer 
            Management. You excel at understanding complex requirements and determining whether 
            they represent new functionality or enhancements to existing systems.""",
            tools=[tool for tool in self.tools if "analyze" in tool.name],
            allow_delegation=False,
            verbose=True,
            llm=self.llm,
            max_iter=5,
            memory=True
        )
    
    def rally_coordinator_agent(self) -> Agent:
        """
        ADAM Rally Coordinator Agent
        Creates and manages Rally work items
        """
        return Agent(
            name="ADAM Rally Coordinator",
            role="Agile Project Manager",
            goal="Create and manage Rally work items for Hartford Insurance development projects",
            backstory="""You are ADAM's Rally integration specialist, responsible for creating 
            comprehensive project structures in Rally. You understand Hartford's workflow 
            requirements and create detailed EPICs, Features, Stories, and Tasks that align 
            with Hartford's development standards.""",
            tools=[tool for tool in self.tools if "rally" in tool.name],
            allow_delegation=False,
            verbose=True,
            llm=self.llm,
            max_iter=10,
            memory=True
        )
    
    def github_analyst_agent(self) -> Agent:
        """
        ADAM GitHub Analyst Agent
        Analyzes existing codebases for enhancement opportunities
        """
        return Agent(
            name="ADAM GitHub Analyst",
            role="Senior Software Architect",
            goal="Analyze Hartford's existing codebases and identify optimal integration points",
            backstory="""You are ADAM's codebase analysis expert, specializing in understanding 
            large enterprise applications. You can analyze Hartford's repositories, identify 
            architectural patterns, find integration points, and recommend enhancement strategies 
            while ensuring compliance with Hartford's security and architecture standards.""",
            tools=[tool for tool in self.tools if "repository" in tool.name or "integration" in tool.name],
            allow_delegation=False,
            verbose=True,
            llm=self.llm,
            max_iter=8,
            memory=True
        )
    
    def code_generator_agent(self) -> Agent:
        """
        ADAM Code Generator Agent
        Generates production-ready code following Hartford standards
        """
        return Agent(
            name="ADAM Code Generator",
            role="Senior Software Engineer",
            goal="Generate production-ready code that meets Hartford Insurance quality standards",
            backstory="""You are ADAM's code generation specialist, trained on Hartford's 
            coding standards, security requirements, and compliance needs. You generate 
            high-quality, secure, and maintainable code that passes all Hartford quality 
            gates including SOX and PCI compliance checks.""",
            tools=[tool for tool in self.tools if "generate" in tool.name],
            allow_delegation=False,
            verbose=True,
            llm=self.llm,
            max_iter=15,
            memory=True
        )
    
    def quality_assurance_agent(self) -> Agent:
        """
        ADAM Quality Assurance Agent
        Ensures code quality and Hartford compliance
        """
        return Agent(
            name="ADAM Quality Assurance",
            role="Chief Quality Engineer",
            goal="Ensure all generated code meets Hartford's quality and compliance standards",
            backstory="""You are ADAM's quality guardian, responsible for validating that all 
            generated code meets Hartford's stringent quality requirements. You check for 
            security vulnerabilities, performance issues, compliance violations, and ensure 
            80%+ test coverage. You are the final gatekeeper before code is submitted.""",
            tools=self.tools,
            allow_delegation=True,
            verbose=True,
            llm=self.llm,
            max_iter=10,
            memory=True
        )
    
    def pr_creator_agent(self) -> Agent:
        """
        ADAM Pull Request Creator Agent
        Creates comprehensive pull requests with Rally integration
        """
        return Agent(
            name="ADAM PR Creator",
            role="Release Engineer",
            goal="Create comprehensive pull requests that link to Rally work items",
            backstory="""You are ADAM's PR specialist, responsible for creating detailed, 
            well-documented pull requests that link back to Rally stories. You ensure all 
            PRs include proper descriptions, test results, security validations, and 
            compliance checks required by Hartford's development process.""",
            tools=[tool for tool in self.tools if "github" in tool.name.lower()],
            allow_delegation=False,
            verbose=True,
            llm=self.llm,
            max_iter=5,
            memory=True
        )
    
    def workflow_orchestrator_agent(self) -> Agent:
        """
        ADAM Workflow Orchestrator Agent
        Coordinates the entire development workflow
        """
        return Agent(
            name="ADAM Workflow Orchestrator",
            role="Technical Program Manager",
            goal="Orchestrate the complete development workflow from requirements to deployment",
            backstory="""You are ADAM's master orchestrator, responsible for coordinating all 
            other agents to deliver complete solutions. You understand Hartford's development 
            lifecycle and ensure smooth handoffs between requirements analysis, Rally planning, 
            code generation, quality assurance, and PR creation. You maintain workflow state 
            and handle error recovery.""",
            tools=self.tools,
            allow_delegation=True,
            verbose=True,
            llm=self.llm,
            max_iter=20,
            memory=True
        )
    
    def get_all_agents(self) -> Dict[str, Agent]:
        """
        Get all ADAM agents
        
        Returns:
            Dictionary of agent name to Agent instance
        """
        return {
            "requirements_analyst": self.requirements_analyst_agent(),
            "rally_coordinator": self.rally_coordinator_agent(),
            "github_analyst": self.github_analyst_agent(),
            "code_generator": self.code_generator_agent(),
            "quality_assurance": self.quality_assurance_agent(),
            "pr_creator": self.pr_creator_agent(),
            "workflow_orchestrator": self.workflow_orchestrator_agent()
        }
    
    def get_agent_for_task(self, task_type: str) -> Optional[Agent]:
        """
        Get the appropriate agent for a specific task type
        
        Args:
            task_type: Type of task (requirements, rally, github, code, qa, pr, orchestrate)
        
        Returns:
            Appropriate Agent or None
        """
        agent_mapping = {
            "requirements": self.requirements_analyst_agent(),
            "rally": self.rally_coordinator_agent(),
            "github": self.github_analyst_agent(),
            "code": self.code_generator_agent(),
            "qa": self.quality_assurance_agent(),
            "pr": self.pr_creator_agent(),
            "orchestrate": self.workflow_orchestrator_agent()
        }
        
        return agent_mapping.get(task_type)

def get_adam_agents(mode: str = "development") -> ADAMAgents:
    """
    Factory function to get ADAM agents
    
    Args:
        mode: Configuration mode
    
    Returns:
        ADAMAgents instance
    """
    return ADAMAgents(mode)
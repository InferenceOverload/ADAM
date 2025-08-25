"""
ADAM CrewAI Integration
Enhanced DevCrew with ADAM's Hartford Insurance capabilities
"""

from typing import Any, Dict, List, Optional
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
import logging

from app.crew.adam_agents import get_adam_agents
from app.crew.adam_tools import get_adam_tools

logger = logging.getLogger(__name__)

@CrewBase
class ADAMDevCrew:
    """
    ADAM-enhanced Developer Crew for Hartford Insurance
    Integrates ADAM's enterprise capabilities with CrewAI orchestration
    """
    
    agents_config: dict[str, Any]
    tasks_config: dict[str, Any]
    
    # Use Gemini 2.0 Flash for efficient processing
    llm = "vertex_ai/gemini-2.0-flash-001"
    
    def __init__(self, mode: str = "development"):
        """
        Initialize ADAM Dev Crew
        
        Args:
            mode: Configuration mode (development, staging, production)
        """
        super().__init__()
        self.mode = mode
        self.adam_agents = get_adam_agents(mode)
        self.adam_tools = get_adam_tools(mode)
        logger.info(f"ADAM Dev Crew initialized in {mode} mode")
    
    # ========== ADAM Agents ==========
    
    @agent
    def requirements_analyst(self) -> Agent:
        """ADAM Requirements Analyst Agent"""
        return self.adam_agents.requirements_analyst_agent()
    
    @agent
    def rally_coordinator(self) -> Agent:
        """ADAM Rally Coordinator Agent"""
        return self.adam_agents.rally_coordinator_agent()
    
    @agent
    def github_analyst(self) -> Agent:
        """ADAM GitHub Analyst Agent"""
        return self.adam_agents.github_analyst_agent()
    
    @agent
    def code_generator(self) -> Agent:
        """ADAM Code Generator Agent"""
        return self.adam_agents.code_generator_agent()
    
    @agent
    def quality_assurance(self) -> Agent:
        """ADAM Quality Assurance Agent"""
        return self.adam_agents.quality_assurance_agent()
    
    @agent
    def pr_creator(self) -> Agent:
        """ADAM PR Creator Agent"""
        return self.adam_agents.pr_creator_agent()
    
    @agent
    def workflow_orchestrator(self) -> Agent:
        """ADAM Workflow Orchestrator Agent"""
        return self.adam_agents.workflow_orchestrator_agent()
    
    # ========== Original CrewAI Agents (Enhanced) ==========
    
    @agent
    def senior_engineer_agent(self) -> Agent:
        """Enhanced Senior Engineer with ADAM tools"""
        original_config = self.agents_config.get("senior_engineer_agent", {})
        return Agent(
            config=original_config,
            tools=self.adam_tools.get_engineering_tools(),
            allow_delegation=False,
            verbose=True,
            llm=self.llm,
        )
    
    @agent
    def chief_qa_engineer_agent(self) -> Agent:
        """Enhanced QA Engineer with ADAM tools"""
        original_config = self.agents_config.get("chief_qa_engineer_agent", {})
        return Agent(
            config=original_config,
            tools=self.adam_tools.get_qa_tools(),
            allow_delegation=True,
            verbose=True,
            llm=self.llm,
        )
    
    # ========== ADAM Tasks ==========
    
    @task
    def analyze_requirements_task(self) -> Task:
        """Analyze requirements and classify project type"""
        return Task(
            name="Analyze Requirements",
            description="""
            Analyze the provided requirements document to:
            1. Determine if this is a NEW project or ENHANCEMENT
            2. Extract functional and non-functional requirements
            3. Identify Hartford business domains involved
            4. Assess complexity and resource requirements
            5. Identify compliance requirements (SOX, PCI, etc.)
            """,
            expected_output="Requirements analysis with project classification",
            agent=self.requirements_analyst(),
        )
    
    @task
    def create_rally_structure_task(self) -> Task:
        """Create Rally work item hierarchy"""
        return Task(
            name="Create Rally Structure",
            description="""
            Based on requirements analysis, create in Rally:
            1. One EPIC with comprehensive description
            2. Multiple Features breaking down the EPIC
            3. User Stories for each Feature
            4. Technical Tasks for each Story
            5. Link all items with proper hierarchy
            6. Add Hartford compliance tags
            """,
            expected_output="Rally work items created with IDs",
            agent=self.rally_coordinator(),
        )
    
    @task
    def analyze_codebase_task(self) -> Task:
        """Analyze existing codebase for enhancements"""
        return Task(
            name="Analyze Existing Codebase",
            description="""
            For enhancement projects, analyze the existing Hartford repository:
            1. Understand current architecture and patterns
            2. Identify optimal integration points
            3. Map dependencies and relationships
            4. Check for security/compliance issues
            5. Recommend enhancement approach
            """,
            expected_output="Codebase analysis with integration recommendations",
            agent=self.github_analyst(),
        )
    
    @task
    def generate_code_task(self) -> Task:
        """Generate production-ready code"""
        return Task(
            name="Generate Production Code",
            description="""
            Generate production-ready code that:
            1. Implements all Rally story requirements
            2. Follows Hartford coding standards
            3. Includes comprehensive error handling
            4. Has proper logging and audit trails
            5. Meets security and compliance requirements
            6. Includes unit and integration tests
            7. Achieves 80%+ test coverage
            """,
            expected_output="Generated code files with tests",
            agent=self.code_generator(),
        )
    
    @task
    def quality_review_task(self) -> Task:
        """Perform comprehensive quality review"""
        return Task(
            name="Quality Review",
            description="""
            Review all generated code to ensure:
            1. Code quality score > 0.8
            2. No security vulnerabilities
            3. Hartford compliance standards met
            4. Test coverage >= 80%
            5. Performance requirements satisfied
            6. Documentation complete
            """,
            expected_output="Quality review report with pass/fail status",
            agent=self.quality_assurance(),
        )
    
    @task
    def create_pr_task(self) -> Task:
        """Create pull request with Rally integration"""
        return Task(
            name="Create Pull Request",
            description="""
            Create a comprehensive pull request that:
            1. Links to Rally story IDs
            2. Includes detailed description of changes
            3. Shows test results and coverage
            4. Documents any breaking changes
            5. Includes deployment instructions
            6. Meets Hartford PR standards
            """,
            expected_output="Pull request URL with Rally links",
            agent=self.pr_creator(),
        )
    
    # ========== Original Tasks (Enhanced) ==========
    
    @task
    def code_task(self) -> Task:
        """Enhanced coding task with ADAM capabilities"""
        original_config = self.tasks_config.get("code_task", {})
        return Task(
            config=original_config,
            agent=self.senior_engineer_agent(),
            tools=self.adam_tools.get_engineering_tools(),
        )
    
    @task
    def evaluate_task(self) -> Task:
        """Enhanced evaluation task with ADAM capabilities"""
        original_config = self.tasks_config.get("evaluate_task", {})
        return Task(
            config=original_config,
            agent=self.chief_qa_engineer_agent(),
            tools=self.adam_tools.get_qa_tools(),
        )
    
    # ========== Workflow Crews ==========
    
    @crew
    def new_project_crew(self) -> Crew:
        """Crew for NEW project development"""
        return Crew(
            agents=[
                self.requirements_analyst(),
                self.rally_coordinator(),
                self.code_generator(),
                self.quality_assurance(),
                self.pr_creator()
            ],
            tasks=[
                self.analyze_requirements_task(),
                self.create_rally_structure_task(),
                self.generate_code_task(),
                self.quality_review_task(),
                self.create_pr_task()
            ],
            process=Process.sequential,
            verbose=True,
            memory=True,
            cache=True,
            max_rpm=100,
            share_crew=True
        )
    
    @crew
    def enhancement_crew(self) -> Crew:
        """Crew for ENHANCEMENT project development"""
        return Crew(
            agents=[
                self.requirements_analyst(),
                self.github_analyst(),
                self.rally_coordinator(),
                self.code_generator(),
                self.quality_assurance(),
                self.pr_creator()
            ],
            tasks=[
                self.analyze_requirements_task(),
                self.analyze_codebase_task(),
                self.create_rally_structure_task(),
                self.generate_code_task(),
                self.quality_review_task(),
                self.create_pr_task()
            ],
            process=Process.sequential,
            verbose=True,
            memory=True,
            cache=True,
            max_rpm=100,
            share_crew=True
        )
    
    @crew
    def full_workflow_crew(self) -> Crew:
        """Complete ADAM workflow with orchestration"""
        return Crew(
            agents=[
                self.workflow_orchestrator(),
                self.requirements_analyst(),
                self.github_analyst(),
                self.rally_coordinator(),
                self.code_generator(),
                self.quality_assurance(),
                self.pr_creator()
            ],
            tasks=[
                self.analyze_requirements_task(),
                self.analyze_codebase_task(),
                self.create_rally_structure_task(),
                self.generate_code_task(),
                self.quality_review_task(),
                self.create_pr_task()
            ],
            process=Process.hierarchical,
            manager_agent=self.workflow_orchestrator(),
            verbose=True,
            memory=True,
            cache=True,
            max_rpm=100,
            share_crew=True
        )
    
    @crew
    def crew(self) -> Crew:
        """Default ADAM-enhanced Dev Crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
            memory=True,
            cache=True,
            max_rpm=100,
            share_crew=True
        )
    
    def run_workflow(
        self,
        requirements: str,
        workflow_type: str = "auto"
    ) -> Dict[str, Any]:
        """
        Run ADAM workflow based on requirements
        
        Args:
            requirements: Requirements document or description
            workflow_type: "new", "enhancement", "full", or "auto"
        
        Returns:
            Workflow execution results
        """
        try:
            # Auto-detect workflow type if needed
            if workflow_type == "auto":
                # Quick analysis to determine project type
                if "enhance" in requirements.lower() or "existing" in requirements.lower():
                    workflow_type = "enhancement"
                else:
                    workflow_type = "new"
            
            # Select appropriate crew
            if workflow_type == "new":
                selected_crew = self.new_project_crew()
            elif workflow_type == "enhancement":
                selected_crew = self.enhancement_crew()
            elif workflow_type == "full":
                selected_crew = self.full_workflow_crew()
            else:
                selected_crew = self.crew()
            
            # Run the crew with requirements
            result = selected_crew.kickoff(inputs={"requirements": requirements})
            
            logger.info(f"ADAM workflow completed: {workflow_type}")
            
            return {
                "status": "success",
                "workflow_type": workflow_type,
                "result": result
            }
            
        except Exception as e:
            logger.error(f"ADAM workflow failed: {str(e)}")
            return {
                "status": "failed",
                "workflow_type": workflow_type,
                "error": str(e)
            }

def get_adam_dev_crew(mode: str = "development") -> ADAMDevCrew:
    """
    Factory function to get ADAM Dev Crew
    
    Args:
        mode: Configuration mode
    
    Returns:
        ADAMDevCrew instance
    """
    return ADAMDevCrew(mode)
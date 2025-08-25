"""
ADAM GitHub Analysis Module

This module enables ADAM to analyze existing GitHub repositories
and identify integration points for new feature implementation.

Production-ready components for Hartford Insurance enterprise codebases.
"""

from .github_client import ADAMGitHubClient
from .repo_analyzer import ADAMRepositoryAnalyzer
from .integration_finder import ADAMIntegrationFinder
from .code_scanner import ADAMCodeScanner
from .dependency_mapper import ADAMDependencyMapper
from .architecture_analyzer import ADAMArchitectureAnalyzer
from .security_scanner import ADAMSecurityScanner
from .performance_analyzer import ADAMPerformanceAnalyzer
from .pr_analyzer import ADAMPullRequestAnalyzer

__version__ = "1.0.0"
__all__ = [
    "ADAMGitHubClient",
    "ADAMRepositoryAnalyzer", 
    "ADAMIntegrationFinder",
    "ADAMCodeScanner",
    "ADAMDependencyMapper",
    "ADAMArchitectureAnalyzer",
    "ADAMSecurityScanner",
    "ADAMPerformanceAnalyzer",
    "ADAMPullRequestAnalyzer"
]

def get_adam_github_analysis(gcp_project_id: str) -> dict:
    """
    Get configured ADAM GitHub analysis components for Hartford Insurance
    
    Args:
        gcp_project_id: GCP project ID for secret management
        
    Returns:
        dict: Configured ADAM analysis components
    """
    from .github_client import GitHubConfig
    
    config = GitHubConfig.from_secret_manager(gcp_project_id)
    
    return {
        "github_client": ADAMGitHubClient(config),
        "repo_analyzer": ADAMRepositoryAnalyzer(config),
        "integration_finder": ADAMIntegrationFinder(),
        "code_scanner": ADAMCodeScanner(),
        "dependency_mapper": ADAMDependencyMapper(),
        "architecture_analyzer": ADAMArchitectureAnalyzer(),
        "security_scanner": ADAMSecurityScanner(),
        "performance_analyzer": ADAMPerformanceAnalyzer(),
        "pr_analyzer": ADAMPullRequestAnalyzer(config)
    }
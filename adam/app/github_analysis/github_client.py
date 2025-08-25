"""
ADAM GitHub Enterprise Client

Production-ready GitHub API client for Hartford Insurance with enterprise features,
security compliance, and async operations for large codebase analysis.
"""

import asyncio
import aiohttp
import json
import logging
from typing import Dict, Any, List, Optional, AsyncGenerator
from dataclasses import dataclass
from datetime import datetime, timedelta
import base64
import hashlib
from pathlib import Path
import tempfile
import subprocess

from google.cloud import secretmanager


@dataclass
class GitHubConfig:
    """GitHub configuration for Hartford Insurance enterprise environment"""
    github_token: str
    github_enterprise_url: str = "https://github.hartford.com"
    organization: str = "hartford-insurance"
    api_timeout: int = 30
    max_concurrent_requests: int = 10
    rate_limit_buffer: int = 100  # Reserve requests for critical operations
    cache_ttl_hours: int = 24
    
    @classmethod
    def from_secret_manager(cls, project_id: str) -> 'GitHubConfig':
        """Load GitHub config from GCP Secret Manager for Hartford"""
        client = secretmanager.SecretManagerServiceClient()
        
        # Get GitHub enterprise token
        github_secret = f"projects/{project_id}/secrets/github-enterprise-token/versions/latest"
        token = client.access_secret_version(request={"name": github_secret}).payload.data.decode("UTF-8")
        
        # Get enterprise URL (if different from default)
        try:
            url_secret = f"projects/{project_id}/secrets/github-enterprise-url/versions/latest"
            enterprise_url = client.access_secret_version(request={"name": url_secret}).payload.data.decode("UTF-8")
        except:
            enterprise_url = "https://github.hartford.com"
        
        return cls(
            github_token=token,
            github_enterprise_url=enterprise_url
        )


class ADAMGitHubClient:
    """
    Production GitHub Enterprise client for ADAM with Hartford Insurance integration
    
    Features:
    - Enterprise GitHub API support
    - Async operations for large codebases
    - Rate limiting and retry logic
    - Caching for performance
    - Security compliance
    - Audit logging
    """
    
    def __init__(self, config: GitHubConfig):
        self.config = config
        self.logger = logging.getLogger('adam.github_client')
        self._session: Optional[aiohttp.ClientSession] = None
        self._rate_limit_remaining = 5000
        self._rate_limit_reset = datetime.now()
        self._cache: Dict[str, Dict[str, Any]] = {}
        
        # Hartford security compliance
        self._audit_events: List[Dict[str, Any]] = []
        
    async def __aenter__(self):
        """Async context manager entry"""
        await self._initialize_session()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self._session:
            await self._session.close()
    
    async def _initialize_session(self) -> None:
        """Initialize HTTP session with Hartford security headers"""
        headers = {
            "Authorization": f"token {self.config.github_token}",
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "ADAM-Hartford-Analysis/1.0.0",
            "X-Hartford-Application": "ADAM",
            "X-Hartford-Environment": "production"
        }
        
        connector = aiohttp.TCPConnector(limit=self.config.max_concurrent_requests)
        timeout = aiohttp.ClientTimeout(total=self.config.api_timeout)
        
        self._session = aiohttp.ClientSession(
            headers=headers,
            connector=connector,
            timeout=timeout
        )
    
    async def get_repository_info(self, repo_owner: str, repo_name: str) -> Dict[str, Any]:
        """
        Get comprehensive repository information
        """
        cache_key = f"repo_info_{repo_owner}_{repo_name}"
        
        if self._is_cached(cache_key):
            return self._get_cached(cache_key)
        
        try:
            self._log_audit_event("get_repository_info", {"repo": f"{repo_owner}/{repo_name}"})
            
            url = f"{self.config.github_enterprise_url}/api/v3/repos/{repo_owner}/{repo_name}"
            
            async with self._session.get(url) as response:
                await self._check_rate_limit(response)
                
                if response.status == 200:
                    repo_data = await response.json()
                    
                    # Enhance with Hartford-specific analysis
                    enhanced_data = await self._enhance_repository_data(repo_data)
                    
                    self._cache_result(cache_key, enhanced_data)
                    return {"status": "success", "data": enhanced_data}
                else:
                    error_msg = f"Failed to get repository info: {response.status}"
                    self.logger.error(error_msg)
                    return {"status": "failed", "error": error_msg}
                    
        except Exception as e:
            self.logger.error(f"Repository info retrieval failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    async def get_repository_structure(self, repo_owner: str, repo_name: str, 
                                     max_depth: int = 10) -> Dict[str, Any]:
        """
        Get comprehensive repository file structure using Git Trees API
        """
        cache_key = f"repo_structure_{repo_owner}_{repo_name}_{max_depth}"
        
        if self._is_cached(cache_key):
            return self._get_cached(cache_key)
        
        try:
            self._log_audit_event("get_repository_structure", {
                "repo": f"{repo_owner}/{repo_name}",
                "max_depth": max_depth
            })
            
            # Get default branch
            repo_info = await self.get_repository_info(repo_owner, repo_name)
            if repo_info["status"] != "success":
                return repo_info
            
            default_branch = repo_info["data"]["default_branch"]
            
            # Get tree recursively
            url = f"{self.config.github_enterprise_url}/api/v3/repos/{repo_owner}/{repo_name}/git/trees/{default_branch}"
            params = {"recursive": "1"}
            
            async with self._session.get(url, params=params) as response:
                await self._check_rate_limit(response)
                
                if response.status == 200:
                    tree_data = await response.json()
                    
                    # Process and organize tree structure
                    structured_data = self._process_repository_structure(tree_data, max_depth)
                    
                    self._cache_result(cache_key, structured_data)
                    return {"status": "success", "data": structured_data}
                else:
                    error_msg = f"Failed to get repository structure: {response.status}"
                    self.logger.error(error_msg)
                    return {"status": "failed", "error": error_msg}
                    
        except Exception as e:
            self.logger.error(f"Repository structure retrieval failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    async def get_file_content(self, repo_owner: str, repo_name: str, 
                             file_path: str, ref: str = "main") -> Dict[str, Any]:
        """
        Get file content with caching and error handling
        """
        cache_key = f"file_content_{repo_owner}_{repo_name}_{file_path}_{ref}"
        
        if self._is_cached(cache_key):
            return self._get_cached(cache_key)
        
        try:
            self._log_audit_event("get_file_content", {
                "repo": f"{repo_owner}/{repo_name}",
                "file_path": file_path,
                "ref": ref
            })
            
            url = f"{self.config.github_enterprise_url}/api/v3/repos/{repo_owner}/{repo_name}/contents/{file_path}"
            params = {"ref": ref}
            
            async with self._session.get(url, params=params) as response:
                await self._check_rate_limit(response)
                
                if response.status == 200:
                    content_data = await response.json()
                    
                    # Decode base64 content
                    if content_data.get("encoding") == "base64":
                        decoded_content = base64.b64decode(content_data["content"]).decode("utf-8")
                        content_data["decoded_content"] = decoded_content
                    
                    self._cache_result(cache_key, content_data)
                    return {"status": "success", "data": content_data}
                else:
                    error_msg = f"Failed to get file content: {response.status}"
                    return {"status": "failed", "error": error_msg}
                    
        except Exception as e:
            self.logger.error(f"File content retrieval failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    async def batch_get_files(self, repo_owner: str, repo_name: str, 
                            file_paths: List[str], ref: str = "main") -> Dict[str, Any]:
        """
        Batch retrieve multiple files efficiently
        """
        try:
            semaphore = asyncio.Semaphore(self.config.max_concurrent_requests)
            
            async def get_single_file(file_path: str) -> tuple:
                async with semaphore:
                    result = await self.get_file_content(repo_owner, repo_name, file_path, ref)
                    return file_path, result
            
            # Process files in batches
            tasks = [get_single_file(file_path) for file_path in file_paths]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Organize results
            file_contents = {}
            errors = []
            
            for result in results:
                if isinstance(result, Exception):
                    errors.append(str(result))
                else:
                    file_path, content_result = result
                    if content_result["status"] == "success":
                        file_contents[file_path] = content_result["data"]
                    else:
                        errors.append(f"{file_path}: {content_result.get('error', 'Unknown error')}")
            
            return {
                "status": "success" if file_contents else "partial",
                "data": {
                    "files": file_contents,
                    "total_requested": len(file_paths),
                    "total_retrieved": len(file_contents),
                    "errors": errors
                }
            }
            
        except Exception as e:
            self.logger.error(f"Batch file retrieval failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    async def get_repository_commits(self, repo_owner: str, repo_name: str, 
                                   since: Optional[datetime] = None,
                                   until: Optional[datetime] = None,
                                   limit: int = 100) -> Dict[str, Any]:
        """
        Get repository commit history for analysis
        """
        try:
            self._log_audit_event("get_repository_commits", {
                "repo": f"{repo_owner}/{repo_name}",
                "limit": limit
            })
            
            url = f"{self.config.github_enterprise_url}/api/v3/repos/{repo_owner}/{repo_name}/commits"
            params = {"per_page": min(limit, 100)}
            
            if since:
                params["since"] = since.isoformat()
            if until:
                params["until"] = until.isoformat()
            
            async with self._session.get(url, params=params) as response:
                await self._check_rate_limit(response)
                
                if response.status == 200:
                    commits_data = await response.json()
                    
                    # Enhance commit data with analysis metadata
                    enhanced_commits = []
                    for commit in commits_data:
                        enhanced_commit = {
                            "sha": commit["sha"],
                            "message": commit["commit"]["message"],
                            "author": commit["commit"]["author"],
                            "date": commit["commit"]["author"]["date"],
                            "stats": commit.get("stats", {}),
                            "files_changed": len(commit.get("files", []))
                        }
                        enhanced_commits.append(enhanced_commit)
                    
                    return {"status": "success", "data": enhanced_commits}
                else:
                    error_msg = f"Failed to get repository commits: {response.status}"
                    return {"status": "failed", "error": error_msg}
                    
        except Exception as e:
            self.logger.error(f"Repository commits retrieval failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    async def get_pull_requests(self, repo_owner: str, repo_name: str,
                              state: str = "all", limit: int = 100) -> Dict[str, Any]:
        """
        Get repository pull requests for pattern analysis
        """
        try:
            self._log_audit_event("get_pull_requests", {
                "repo": f"{repo_owner}/{repo_name}",
                "state": state,
                "limit": limit
            })
            
            url = f"{self.config.github_enterprise_url}/api/v3/repos/{repo_owner}/{repo_name}/pulls"
            params = {"state": state, "per_page": min(limit, 100)}
            
            async with self._session.get(url, params=params) as response:
                await self._check_rate_limit(response)
                
                if response.status == 200:
                    prs_data = await response.json()
                    
                    # Enhance PR data for analysis
                    enhanced_prs = []
                    for pr in prs_data:
                        enhanced_pr = {
                            "number": pr["number"],
                            "title": pr["title"],
                            "state": pr["state"],
                            "created_at": pr["created_at"],
                            "updated_at": pr["updated_at"],
                            "merged_at": pr.get("merged_at"),
                            "author": pr["user"]["login"],
                            "base_branch": pr["base"]["ref"],
                            "head_branch": pr["head"]["ref"],
                            "additions": pr.get("additions", 0),
                            "deletions": pr.get("deletions", 0),
                            "changed_files": pr.get("changed_files", 0)
                        }
                        enhanced_prs.append(enhanced_pr)
                    
                    return {"status": "success", "data": enhanced_prs}
                else:
                    error_msg = f"Failed to get pull requests: {response.status}"
                    return {"status": "failed", "error": error_msg}
                    
        except Exception as e:
            self.logger.error(f"Pull requests retrieval failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    async def clone_repository(self, repo_owner: str, repo_name: str,
                             target_dir: Optional[str] = None) -> Dict[str, Any]:
        """
        Clone repository for deep analysis
        """
        try:
            self._log_audit_event("clone_repository", {
                "repo": f"{repo_owner}/{repo_name}"
            })
            
            if not target_dir:
                target_dir = tempfile.mkdtemp(prefix=f"adam_analysis_{repo_name}_")
            
            clone_url = f"{self.config.github_enterprise_url}/{repo_owner}/{repo_name}.git"
            
            # Use git clone with authentication
            process = await asyncio.create_subprocess_exec(
                "git", "clone", "--depth", "1", 
                f"https://{self.config.github_token}@{clone_url.replace('https://', '')}", 
                target_dir,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                return {
                    "status": "success",
                    "data": {
                        "local_path": target_dir,
                        "clone_url": clone_url
                    }
                }
            else:
                error_msg = f"Git clone failed: {stderr.decode()}"
                self.logger.error(error_msg)
                return {"status": "failed", "error": error_msg}
                
        except Exception as e:
            self.logger.error(f"Repository cloning failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    async def _enhance_repository_data(self, repo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Enhance repository data with Hartford-specific metadata"""
        enhanced = repo_data.copy()
        
        # Add Hartford compliance metadata
        enhanced["hartford_metadata"] = {
            "compliance_status": "pending_review",
            "security_classification": "internal",
            "data_sensitivity": "standard",
            "pci_scope": False,
            "analysis_timestamp": datetime.utcnow().isoformat()
        }
        
        # Calculate repository health metrics
        enhanced["health_metrics"] = {
            "has_readme": bool(repo_data.get("has_pages")),
            "has_license": bool(repo_data.get("license")),
            "active_development": repo_data.get("pushed_at", "") > (datetime.now() - timedelta(days=90)).isoformat(),
            "size_category": self._categorize_repo_size(repo_data.get("size", 0))
        }
        
        return enhanced
    
    def _process_repository_structure(self, tree_data: Dict[str, Any], max_depth: int) -> Dict[str, Any]:
        """Process and organize repository tree structure"""
        structure = {
            "total_files": 0,
            "total_directories": 0,
            "file_types": {},
            "directory_structure": {},
            "large_files": [],
            "important_files": []
        }
        
        important_file_patterns = [
            "package.json", "requirements.txt", "pom.xml", "build.gradle",
            "Dockerfile", "docker-compose.yml", "README.md", "CHANGELOG.md",
            "config.py", "settings.py", ".env", "application.properties"
        ]
        
        for item in tree_data.get("tree", []):
            path_parts = item["path"].split("/")
            depth = len(path_parts)
            
            if depth > max_depth:
                continue
            
            if item["type"] == "blob":  # File
                structure["total_files"] += 1
                
                # Track file types
                ext = Path(item["path"]).suffix.lower()
                if ext:
                    structure["file_types"][ext] = structure["file_types"].get(ext, 0) + 1
                
                # Identify large files (>1MB)
                if item.get("size", 0) > 1048576:
                    structure["large_files"].append({
                        "path": item["path"],
                        "size": item["size"],
                        "size_mb": round(item["size"] / 1048576, 2)
                    })
                
                # Identify important files
                filename = Path(item["path"]).name.lower()
                if any(pattern.lower() in filename for pattern in important_file_patterns):
                    structure["important_files"].append(item["path"])
            
            elif item["type"] == "tree":  # Directory
                structure["total_directories"] += 1
        
        return structure
    
    def _categorize_repo_size(self, size_kb: int) -> str:
        """Categorize repository size"""
        if size_kb < 1024:  # < 1MB
            return "small"
        elif size_kb < 10240:  # < 10MB
            return "medium"
        elif size_kb < 102400:  # < 100MB
            return "large"
        else:
            return "enterprise"
    
    async def _check_rate_limit(self, response: aiohttp.ClientResponse) -> None:
        """Check and handle GitHub API rate limits"""
        if "X-RateLimit-Remaining" in response.headers:
            self._rate_limit_remaining = int(response.headers["X-RateLimit-Remaining"])
            
        if "X-RateLimit-Reset" in response.headers:
            reset_timestamp = int(response.headers["X-RateLimit-Reset"])
            self._rate_limit_reset = datetime.fromtimestamp(reset_timestamp)
        
        # If approaching rate limit, wait
        if self._rate_limit_remaining < self.config.rate_limit_buffer:
            wait_time = (self._rate_limit_reset - datetime.now()).total_seconds()
            if wait_time > 0:
                self.logger.warning(f"Rate limit approaching, waiting {wait_time} seconds")
                await asyncio.sleep(wait_time)
    
    def _is_cached(self, cache_key: str) -> bool:
        """Check if result is cached and not expired"""
        if cache_key not in self._cache:
            return False
        
        cached_time = self._cache[cache_key]["timestamp"]
        expiry_time = cached_time + timedelta(hours=self.config.cache_ttl_hours)
        
        return datetime.now() < expiry_time
    
    def _get_cached(self, cache_key: str) -> Dict[str, Any]:
        """Get cached result"""
        return self._cache[cache_key]["data"]
    
    def _cache_result(self, cache_key: str, data: Dict[str, Any]) -> None:
        """Cache result with timestamp"""
        self._cache[cache_key] = {
            "data": data,
            "timestamp": datetime.now()
        }
    
    def _log_audit_event(self, operation: str, metadata: Dict[str, Any]) -> None:
        """Log audit event for Hartford compliance"""
        audit_event = {
            "timestamp": datetime.utcnow().isoformat(),
            "operation": operation,
            "metadata": metadata,
            "user": "adam-system",
            "source": "github_analysis_module"
        }
        
        self._audit_events.append(audit_event)
        self.logger.info(f"ADAM GitHub operation: {operation}", extra=audit_event)
    
    def get_audit_events(self) -> List[Dict[str, Any]]:
        """Get audit events for compliance reporting"""
        return self._audit_events.copy()
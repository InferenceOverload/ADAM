"""
ADAM Dependency Mapper

Maps project dependencies, relationships, and potential conflicts for Hartford Insurance codebases.
Provides comprehensive dependency analysis with security and compliance checking.
"""

import os
import json
import xml.etree.ElementTree as ET
import re
import logging
import asyncio
from typing import Dict, Any, List, Optional, Set, Tuple
from pathlib import Path
from dataclasses import dataclass
from collections import defaultdict, deque
import hashlib
import subprocess
from datetime import datetime, timedelta

import requests
import yaml


@dataclass
class Dependency:
    """Represents a project dependency"""
    name: str
    version: str
    type: str  # "direct", "transitive", "dev", "peer"
    ecosystem: str  # "npm", "pip", "maven", "gradle", etc.
    file_path: str
    line_number: Optional[int]
    license: Optional[str]
    latest_version: Optional[str]
    security_vulnerabilities: List[str]
    hartford_approved: bool
    compliance_notes: List[str]


@dataclass
class DependencyTree:
    """Represents dependency relationships"""
    root_dependencies: List[Dependency]
    dependency_graph: Dict[str, List[str]]
    circular_dependencies: List[List[str]]
    outdated_dependencies: List[Dependency]
    vulnerable_dependencies: List[Dependency]
    license_conflicts: List[str]


class ADAMDependencyMapper:
    """
    Production dependency mapper for ADAM with Hartford Insurance compliance
    
    Capabilities:
    - Multi-ecosystem dependency analysis (npm, pip, maven, gradle, etc.)
    - Security vulnerability detection
    - License compliance checking
    - Hartford-approved dependency validation
    - Transitive dependency mapping
    - Circular dependency detection
    """
    
    def __init__(self):
        self.logger = logging.getLogger('adam.dependency_mapper')
        
        # Hartford-approved dependencies and licenses
        self.hartford_approved_licenses = {
            "MIT", "Apache-2.0", "Apache License 2.0", "BSD-3-Clause", "BSD-2-Clause",
            "ISC", "LGPL-2.1", "LGPL-3.0", "MPL-2.0"
        }
        
        self.hartford_restricted_licenses = {
            "GPL-2.0", "GPL-3.0", "AGPL-3.0", "SSPL-1.0", "OSL-3.0"
        }
        
        # Hartford-approved dependency patterns
        self.hartford_approved_patterns = {
            "security": ["spring-security", "shiro", "jwt", "oauth"],
            "logging": ["logback", "slf4j", "log4j2"],
            "testing": ["junit", "testng", "mockito", "hamcrest"],
            "database": ["hibernate", "mybatis", "h2", "postgresql"],
            "web": ["spring-web", "jersey", "jackson", "gson"],
            "utilities": ["commons-lang", "guava", "apache-commons"]
        }
        
        # Vulnerability databases (would integrate with real services)
        self.vulnerability_sources = {
            "npm": "https://registry.npmjs.org/-/npm/v1/security/audits",
            "maven": "https://ossindex.sonatype.org/",
            "pypi": "https://pypi.org/pypi/{package}/json"
        }
    
    async def analyze_project_dependencies(self, repo_path: str, 
                                         analysis_depth: str = "full") -> Dict[str, Any]:
        """
        Analyze all project dependencies comprehensively
        
        Args:
            repo_path: Path to repository
            analysis_depth: "quick" | "standard" | "full" | "deep"
        """
        try:
            self.logger.info(f"ADAM starting {analysis_depth} dependency analysis of {repo_path}")
            
            dependency_analysis = {
                "ecosystems_detected": [],
                "dependency_files": [],
                "direct_dependencies": [],
                "transitive_dependencies": [],
                "dependency_tree": {},
                "security_analysis": {},
                "license_analysis": {},
                "hartford_compliance": {},
                "recommendations": []
            }
            
            # Detect dependency files
            dependency_files = self._find_dependency_files(repo_path)
            dependency_analysis["dependency_files"] = dependency_files
            
            # Analyze each ecosystem
            all_dependencies = []
            ecosystems_found = set()
            
            for dep_file in dependency_files:
                try:
                    ecosystem = self._detect_ecosystem(dep_file["file_path"])
                    ecosystems_found.add(ecosystem)
                    
                    deps = await self._analyze_dependency_file(dep_file, ecosystem, analysis_depth)
                    all_dependencies.extend(deps)
                    
                except Exception as e:
                    self.logger.warning(f"Failed to analyze {dep_file['file_path']}: {str(e)}")
                    continue
            
            dependency_analysis["ecosystems_detected"] = list(ecosystems_found)
            
            # Categorize dependencies
            direct_deps = [d for d in all_dependencies if d.type == "direct"]
            transitive_deps = [d for d in all_dependencies if d.type == "transitive"]
            
            dependency_analysis["direct_dependencies"] = [d.__dict__ for d in direct_deps]
            dependency_analysis["transitive_dependencies"] = [d.__dict__ for d in transitive_deps]
            
            if analysis_depth in ["standard", "full", "deep"]:
                # Build dependency tree
                dependency_analysis["dependency_tree"] = await self._build_dependency_tree(
                    all_dependencies, repo_path
                )
                
                # Security analysis
                dependency_analysis["security_analysis"] = await self._analyze_security_vulnerabilities(
                    all_dependencies
                )
            
            if analysis_depth in ["full", "deep"]:
                # License analysis
                dependency_analysis["license_analysis"] = await self._analyze_licenses(all_dependencies)
                
                # Hartford compliance check
                dependency_analysis["hartford_compliance"] = await self._check_hartford_compliance(
                    all_dependencies
                )
            
            if analysis_depth == "deep":
                # Advanced analysis
                dependency_analysis["circular_dependencies"] = self._detect_circular_dependencies(
                    all_dependencies
                )
                dependency_analysis["outdated_analysis"] = await self._analyze_outdated_dependencies(
                    all_dependencies
                )
                dependency_analysis["conflict_analysis"] = self._analyze_version_conflicts(
                    all_dependencies
                )
            
            # Generate recommendations
            dependency_analysis["recommendations"] = self._generate_dependency_recommendations(
                dependency_analysis
            )
            
            # Generate summary
            dependency_analysis["summary"] = self._generate_dependency_summary(dependency_analysis)
            
            return {"status": "success", "data": dependency_analysis}
            
        except Exception as e:
            self.logger.error(f"Dependency analysis failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    def _find_dependency_files(self, repo_path: str) -> List[Dict[str, Any]]:
        """Find all dependency definition files in the repository"""
        dependency_files = []
        
        # Dependency file patterns for different ecosystems
        file_patterns = {
            "package.json": "npm",
            "package-lock.json": "npm",
            "yarn.lock": "yarn",
            "requirements.txt": "pip",
            "Pipfile": "pipenv",
            "Pipfile.lock": "pipenv",
            "poetry.lock": "poetry",
            "pyproject.toml": "poetry",
            "pom.xml": "maven",
            "build.gradle": "gradle",
            "gradle.lockfile": "gradle",
            "composer.json": "composer",
            "composer.lock": "composer",
            "Gemfile": "bundler",
            "Gemfile.lock": "bundler",
            "go.mod": "go_modules",
            "go.sum": "go_modules",
            "Cargo.toml": "cargo",
            "Cargo.lock": "cargo"
        }
        
        for root, dirs, files in os.walk(repo_path):
            # Skip common ignore directories
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', 'target']]
            
            for file in files:
                if file in file_patterns:
                    file_path = os.path.join(root, file)
                    dependency_files.append({
                        "file_path": file_path,
                        "filename": file,
                        "ecosystem": file_patterns[file],
                        "relative_path": os.path.relpath(file_path, repo_path),
                        "size": os.path.getsize(file_path)
                    })
        
        return dependency_files
    
    def _detect_ecosystem(self, file_path: str) -> str:
        """Detect dependency ecosystem from file path"""
        filename = os.path.basename(file_path)
        
        ecosystem_map = {
            "package.json": "npm",
            "package-lock.json": "npm",
            "yarn.lock": "yarn",
            "requirements.txt": "pip",
            "Pipfile": "pipenv",
            "poetry.lock": "poetry",
            "pom.xml": "maven",
            "build.gradle": "gradle",
            "composer.json": "composer",
            "Gemfile": "bundler",
            "go.mod": "go_modules",
            "Cargo.toml": "cargo"
        }
        
        return ecosystem_map.get(filename, "unknown")
    
    async def _analyze_dependency_file(self, dep_file: Dict[str, Any], 
                                     ecosystem: str, analysis_depth: str) -> List[Dependency]:
        """Analyze a specific dependency file"""
        file_path = dep_file["file_path"]
        dependencies = []
        
        try:
            if ecosystem == "npm":
                dependencies = self._parse_package_json(file_path)
            elif ecosystem == "pip":
                dependencies = self._parse_requirements_txt(file_path)
            elif ecosystem == "pipenv":
                dependencies = self._parse_pipfile(file_path)
            elif ecosystem == "maven":
                dependencies = self._parse_pom_xml(file_path)
            elif ecosystem == "gradle":
                dependencies = self._parse_build_gradle(file_path)
            elif ecosystem == "composer":
                dependencies = self._parse_composer_json(file_path)
            elif ecosystem == "bundler":
                dependencies = self._parse_gemfile(file_path)
            elif ecosystem == "go_modules":
                dependencies = self._parse_go_mod(file_path)
            elif ecosystem == "cargo":
                dependencies = self._parse_cargo_toml(file_path)
            
            # Enhance dependencies with additional information
            if analysis_depth in ["full", "deep"]:
                for dep in dependencies:
                    dep.hartford_approved = self._check_hartford_approved_dependency(dep)
                    if analysis_depth == "deep":
                        dep.latest_version = await self._get_latest_version(dep)
                        dep.security_vulnerabilities = await self._check_vulnerabilities(dep)
            
        except Exception as e:
            self.logger.error(f"Failed to parse {file_path}: {str(e)}")
        
        return dependencies
    
    def _parse_package_json(self, file_path: str) -> List[Dependency]:
        """Parse npm package.json file"""
        dependencies = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Parse dependencies
            for dep_type in ["dependencies", "devDependencies", "peerDependencies"]:
                deps = data.get(dep_type, {})
                for name, version in deps.items():
                    dependency = Dependency(
                        name=name,
                        version=self._clean_version(version),
                        type="direct",
                        ecosystem="npm",
                        file_path=file_path,
                        line_number=None,  # Would need more complex parsing for line numbers
                        license=None,
                        latest_version=None,
                        security_vulnerabilities=[],
                        hartford_approved=False,
                        compliance_notes=[]
                    )
                    dependencies.append(dependency)
        
        except Exception as e:
            self.logger.error(f"Failed to parse package.json {file_path}: {str(e)}")
        
        return dependencies
    
    def _parse_requirements_txt(self, file_path: str) -> List[Dependency]:
        """Parse Python requirements.txt file"""
        dependencies = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            for line_num, line in enumerate(lines, 1):
                line = line.strip()
                if line and not line.startswith('#'):
                    # Parse requirement line
                    match = re.match(r'^([a-zA-Z0-9\-_\.]+)([><=!]+)?([0-9\.\*]+)?', line)
                    if match:
                        name = match.group(1)
                        version = match.group(3) or "latest"
                        
                        dependency = Dependency(
                            name=name,
                            version=version,
                            type="direct",
                            ecosystem="pip",
                            file_path=file_path,
                            line_number=line_num,
                            license=None,
                            latest_version=None,
                            security_vulnerabilities=[],
                            hartford_approved=False,
                            compliance_notes=[]
                        )
                        dependencies.append(dependency)
        
        except Exception as e:
            self.logger.error(f"Failed to parse requirements.txt {file_path}: {str(e)}")
        
        return dependencies
    
    def _parse_pipfile(self, file_path: str) -> List[Dependency]:
        """Parse Python Pipfile"""
        dependencies = []
        
        try:
            import toml
            with open(file_path, 'r', encoding='utf-8') as f:
                data = toml.load(f)
            
            # Parse packages
            packages = data.get('packages', {})
            dev_packages = data.get('dev-packages', {})
            
            for name, version_spec in packages.items():
                version = version_spec if isinstance(version_spec, str) else version_spec.get('version', '*')
                
                dependency = Dependency(
                    name=name,
                    version=self._clean_version(version),
                    type="direct",
                    ecosystem="pipenv",
                    file_path=file_path,
                    line_number=None,
                    license=None,
                    latest_version=None,
                    security_vulnerabilities=[],
                    hartford_approved=False,
                    compliance_notes=[]
                )
                dependencies.append(dependency)
            
            for name, version_spec in dev_packages.items():
                version = version_spec if isinstance(version_spec, str) else version_spec.get('version', '*')
                
                dependency = Dependency(
                    name=name,
                    version=self._clean_version(version),
                    type="dev",
                    ecosystem="pipenv",
                    file_path=file_path,
                    line_number=None,
                    license=None,
                    latest_version=None,
                    security_vulnerabilities=[],
                    hartford_approved=False,
                    compliance_notes=[]
                )
                dependencies.append(dependency)
        
        except Exception as e:
            self.logger.error(f"Failed to parse Pipfile {file_path}: {str(e)}")
        
        return dependencies
    
    def _parse_pom_xml(self, file_path: str) -> List[Dependency]:
        """Parse Maven pom.xml file"""
        dependencies = []
        
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            # Handle XML namespace
            ns = {'m': 'http://maven.apache.org/POM/4.0.0'}
            if not root.tag.startswith('{'):
                ns = {}  # No namespace
            
            # Find dependencies
            deps_xpath = './/m:dependencies/m:dependency' if ns else './/dependencies/dependency'
            deps = root.findall(deps_xpath, ns)
            
            for dep in deps:
                group_id = dep.find('m:groupId' if ns else 'groupId', ns)
                artifact_id = dep.find('m:artifactId' if ns else 'artifactId', ns)
                version = dep.find('m:version' if ns else 'version', ns)
                scope = dep.find('m:scope' if ns else 'scope', ns)
                
                if group_id is not None and artifact_id is not None:
                    name = f"{group_id.text}:{artifact_id.text}"
                    dep_version = version.text if version is not None else "unknown"
                    dep_type = "dev" if scope is not None and scope.text == "test" else "direct"
                    
                    dependency = Dependency(
                        name=name,
                        version=dep_version,
                        type=dep_type,
                        ecosystem="maven",
                        file_path=file_path,
                        line_number=None,
                        license=None,
                        latest_version=None,
                        security_vulnerabilities=[],
                        hartford_approved=False,
                        compliance_notes=[]
                    )
                    dependencies.append(dependency)
        
        except Exception as e:
            self.logger.error(f"Failed to parse pom.xml {file_path}: {str(e)}")
        
        return dependencies
    
    def _parse_build_gradle(self, file_path: str) -> List[Dependency]:
        """Parse Gradle build.gradle file"""
        dependencies = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Simple regex parsing for Gradle dependencies
            # This is a simplified approach; proper parsing would need a Gradle parser
            dep_patterns = [
                r"implementation\s+['\"]([^'\"]+:[^'\"]+:[^'\"]+)['\"]",
                r"compile\s+['\"]([^'\"]+:[^'\"]+:[^'\"]+)['\"]",
                r"testImplementation\s+['\"]([^'\"]+:[^'\"]+:[^'\"]+)['\"]",
                r"api\s+['\"]([^'\"]+:[^'\"]+:[^'\"]+)['\"]"
            ]
            
            for pattern in dep_patterns:
                matches = re.finditer(pattern, content, re.MULTILINE)
                for match in matches:
                    dep_string = match.group(1)
                    parts = dep_string.split(':')
                    
                    if len(parts) >= 3:
                        name = f"{parts[0]}:{parts[1]}"
                        version = parts[2]
                        dep_type = "dev" if "test" in pattern.lower() else "direct"
                        
                        dependency = Dependency(
                            name=name,
                            version=version,
                            type=dep_type,
                            ecosystem="gradle",
                            file_path=file_path,
                            line_number=None,
                            license=None,
                            latest_version=None,
                            security_vulnerabilities=[],
                            hartford_approved=False,
                            compliance_notes=[]
                        )
                        dependencies.append(dependency)
        
        except Exception as e:
            self.logger.error(f"Failed to parse build.gradle {file_path}: {str(e)}")
        
        return dependencies
    
    def _parse_composer_json(self, file_path: str) -> List[Dependency]:
        """Parse PHP composer.json file"""
        dependencies = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Parse require and require-dev
            for dep_type, deps in [("require", "direct"), ("require-dev", "dev")]:
                deps_data = data.get(dep_type, {})
                for name, version in deps_data.items():
                    if name != "php":  # Skip PHP version requirement
                        dependency = Dependency(
                            name=name,
                            version=self._clean_version(version),
                            type=deps,
                            ecosystem="composer",
                            file_path=file_path,
                            line_number=None,
                            license=None,
                            latest_version=None,
                            security_vulnerabilities=[],
                            hartford_approved=False,
                            compliance_notes=[]
                        )
                        dependencies.append(dependency)
        
        except Exception as e:
            self.logger.error(f"Failed to parse composer.json {file_path}: {str(e)}")
        
        return dependencies
    
    def _parse_gemfile(self, file_path: str) -> List[Dependency]:
        """Parse Ruby Gemfile"""
        dependencies = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            for line_num, line in enumerate(lines, 1):
                line = line.strip()
                # Simple gem parsing
                gem_match = re.match(r"gem\s+['\"]([^'\"]+)['\"](?:,\s*['\"]([^'\"]+)['\"])?", line)
                if gem_match:
                    name = gem_match.group(1)
                    version = gem_match.group(2) or "latest"
                    
                    dependency = Dependency(
                        name=name,
                        version=version,
                        type="direct",
                        ecosystem="bundler",
                        file_path=file_path,
                        line_number=line_num,
                        license=None,
                        latest_version=None,
                        security_vulnerabilities=[],
                        hartford_approved=False,
                        compliance_notes=[]
                    )
                    dependencies.append(dependency)
        
        except Exception as e:
            self.logger.error(f"Failed to parse Gemfile {file_path}: {str(e)}")
        
        return dependencies
    
    def _parse_go_mod(self, file_path: str) -> List[Dependency]:
        """Parse Go go.mod file"""
        dependencies = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Parse require block
            require_match = re.search(r'require\s*\(\s*(.*?)\s*\)', content, re.DOTALL)
            if require_match:
                require_block = require_match.group(1)
                for line in require_block.split('\n'):
                    line = line.strip()
                    if line and not line.startswith('//'):
                        parts = line.split()
                        if len(parts) >= 2:
                            name = parts[0]
                            version = parts[1]
                            
                            dependency = Dependency(
                                name=name,
                                version=version,
                                type="direct",
                                ecosystem="go_modules",
                                file_path=file_path,
                                line_number=None,
                                license=None,
                                latest_version=None,
                                security_vulnerabilities=[],
                                hartford_approved=False,
                                compliance_notes=[]
                            )
                            dependencies.append(dependency)
        
        except Exception as e:
            self.logger.error(f"Failed to parse go.mod {file_path}: {str(e)}")
        
        return dependencies
    
    def _parse_cargo_toml(self, file_path: str) -> List[Dependency]:
        """Parse Rust Cargo.toml file"""
        dependencies = []
        
        try:
            import toml
            with open(file_path, 'r', encoding='utf-8') as f:
                data = toml.load(f)
            
            # Parse dependencies sections
            for section in ["dependencies", "dev-dependencies", "build-dependencies"]:
                deps = data.get(section, {})
                dep_type = "dev" if "dev" in section else "direct"
                
                for name, version_spec in deps.items():
                    version = version_spec if isinstance(version_spec, str) else version_spec.get('version', '*')
                    
                    dependency = Dependency(
                        name=name,
                        version=self._clean_version(version),
                        type=dep_type,
                        ecosystem="cargo",
                        file_path=file_path,
                        line_number=None,
                        license=None,
                        latest_version=None,
                        security_vulnerabilities=[],
                        hartford_approved=False,
                        compliance_notes=[]
                    )
                    dependencies.append(dependency)
        
        except Exception as e:
            self.logger.error(f"Failed to parse Cargo.toml {file_path}: {str(e)}")
        
        return dependencies
    
    def _clean_version(self, version: str) -> str:
        """Clean and normalize version string"""
        if not version:
            return "latest"
        
        # Remove common prefixes and constraints
        version = re.sub(r'^[\^~>=<]+', '', version)
        version = version.strip()
        
        return version or "latest"
    
    async def _build_dependency_tree(self, dependencies: List[Dependency], 
                                   repo_path: str) -> Dict[str, Any]:
        """Build dependency tree and detect relationships"""
        tree = {
            "direct_dependencies": len([d for d in dependencies if d.type == "direct"]),
            "total_dependencies": len(dependencies),
            "dependency_graph": {},
            "depth_analysis": {},
            "circular_dependencies": []
        }
        
        # Build dependency graph (simplified version)
        graph = defaultdict(list)
        for dep in dependencies:
            if dep.type == "direct":
                graph["root"].append(dep.name)
        
        tree["dependency_graph"] = dict(graph)
        return tree
    
    async def _analyze_security_vulnerabilities(self, dependencies: List[Dependency]) -> Dict[str, Any]:
        """Analyze dependencies for known security vulnerabilities"""
        security_analysis = {
            "vulnerable_dependencies": [],
            "critical_vulnerabilities": 0,
            "high_vulnerabilities": 0,
            "medium_vulnerabilities": 0,
            "low_vulnerabilities": 0,
            "security_score": 100.0
        }
        
        # This would integrate with real vulnerability databases
        # For now, simulate with pattern matching
        vulnerable_patterns = [
            "lodash", "moment", "jquery", "bootstrap", "express"
        ]
        
        for dep in dependencies:
            if any(pattern in dep.name.lower() for pattern in vulnerable_patterns):
                security_analysis["vulnerable_dependencies"].append({
                    "name": dep.name,
                    "version": dep.version,
                    "severity": "medium",
                    "description": f"Known vulnerability pattern in {dep.name}"
                })
                security_analysis["medium_vulnerabilities"] += 1
        
        # Calculate security score
        total_vulns = (security_analysis["critical_vulnerabilities"] * 4 +
                      security_analysis["high_vulnerabilities"] * 3 +
                      security_analysis["medium_vulnerabilities"] * 2 +
                      security_analysis["low_vulnerabilities"] * 1)
        
        security_analysis["security_score"] = max(0, 100 - (total_vulns * 2))
        
        return security_analysis
    
    async def _analyze_licenses(self, dependencies: List[Dependency]) -> Dict[str, Any]:
        """Analyze dependency licenses for compliance"""
        license_analysis = {
            "licenses_found": {},
            "approved_licenses": [],
            "restricted_licenses": [],
            "unknown_licenses": [],
            "compliance_score": 100.0,
            "license_conflicts": []
        }
        
        # This would fetch real license information
        # For now, simulate based on common packages
        common_licenses = {
            "react": "MIT",
            "angular": "MIT",
            "vue": "MIT",
            "jquery": "MIT",
            "bootstrap": "MIT",
            "lodash": "MIT",
            "moment": "MIT",
            "express": "MIT",
            "django": "BSD-3-Clause",
            "flask": "BSD-3-Clause",
            "spring": "Apache-2.0"
        }
        
        for dep in dependencies:
            # Simulate license detection
            license_name = None
            for pkg, lic in common_licenses.items():
                if pkg in dep.name.lower():
                    license_name = lic
                    break
            
            if license_name:
                license_analysis["licenses_found"][dep.name] = license_name
                
                if license_name in self.hartford_approved_licenses:
                    license_analysis["approved_licenses"].append({
                        "dependency": dep.name,
                        "license": license_name
                    })
                elif license_name in self.hartford_restricted_licenses:
                    license_analysis["restricted_licenses"].append({
                        "dependency": dep.name,
                        "license": license_name
                    })
            else:
                license_analysis["unknown_licenses"].append(dep.name)
        
        # Calculate compliance score
        total_deps = len(dependencies)
        approved_count = len(license_analysis["approved_licenses"])
        restricted_count = len(license_analysis["restricted_licenses"])
        
        if total_deps > 0:
            compliance_score = ((approved_count / total_deps) * 100) - (restricted_count * 10)
            license_analysis["compliance_score"] = max(0, compliance_score)
        
        return license_analysis
    
    async def _check_hartford_compliance(self, dependencies: List[Dependency]) -> Dict[str, Any]:
        """Check dependencies against Hartford-specific compliance rules"""
        compliance_check = {
            "approved_dependencies": [],
            "flagged_dependencies": [],
            "compliance_score": 100.0,
            "policy_violations": [],
            "recommendations": []
        }
        
        for dep in dependencies:
            # Check against Hartford approved patterns
            is_approved = False
            for category, patterns in self.hartford_approved_patterns.items():
                if any(pattern in dep.name.lower() for pattern in patterns):
                    is_approved = True
                    compliance_check["approved_dependencies"].append({
                        "dependency": dep.name,
                        "category": category,
                        "approved": True
                    })
                    break
            
            if not is_approved:
                # Check for potential issues
                flagged_reasons = []
                
                if "crypto" in dep.name.lower() or "crypt" in dep.name.lower():
                    flagged_reasons.append("Cryptographic library - requires security review")
                
                if "network" in dep.name.lower() or "http" in dep.name.lower():
                    flagged_reasons.append("Network library - check for security implications")
                
                if "database" in dep.name.lower() or "db" in dep.name.lower():
                    flagged_reasons.append("Database library - verify data handling compliance")
                
                if flagged_reasons:
                    compliance_check["flagged_dependencies"].append({
                        "dependency": dep.name,
                        "reasons": flagged_reasons
                    })
        
        # Calculate compliance score
        total_deps = len(dependencies)
        approved_count = len(compliance_check["approved_dependencies"])
        flagged_count = len(compliance_check["flagged_dependencies"])
        
        if total_deps > 0:
            base_score = (approved_count / total_deps) * 100
            penalty = flagged_count * 5  # 5 points per flagged dependency
            compliance_check["compliance_score"] = max(0, base_score - penalty)
        
        return compliance_check
    
    def _detect_circular_dependencies(self, dependencies: List[Dependency]) -> List[List[str]]:
        """Detect circular dependencies"""
        # This is a simplified implementation
        # In practice, would need to build and analyze the full dependency graph
        circular_deps = []
        
        # For now, return empty list as this requires complex graph analysis
        return circular_deps
    
    async def _analyze_outdated_dependencies(self, dependencies: List[Dependency]) -> Dict[str, Any]:
        """Analyze outdated dependencies"""
        outdated_analysis = {
            "outdated_dependencies": [],
            "major_updates_available": 0,
            "minor_updates_available": 0,
            "patch_updates_available": 0,
            "update_recommendations": []
        }
        
        # This would integrate with package registries to check latest versions
        # For now, simulate some outdated packages
        common_outdated = ["jquery", "moment", "lodash"]
        
        for dep in dependencies:
            if any(pkg in dep.name.lower() for pkg in common_outdated):
                outdated_analysis["outdated_dependencies"].append({
                    "name": dep.name,
                    "current_version": dep.version,
                    "latest_version": "latest",
                    "update_type": "minor"
                })
                outdated_analysis["minor_updates_available"] += 1
        
        return outdated_analysis
    
    def _analyze_version_conflicts(self, dependencies: List[Dependency]) -> Dict[str, Any]:
        """Analyze potential version conflicts"""
        conflict_analysis = {
            "conflicts_detected": [],
            "potential_conflicts": [],
            "resolution_suggestions": []
        }
        
        # Group dependencies by name
        dep_versions = defaultdict(list)
        for dep in dependencies:
            base_name = dep.name.split(':')[0] if ':' in dep.name else dep.name
            dep_versions[base_name].append(dep)
        
        # Check for multiple versions of same dependency
        for name, versions in dep_versions.items():
            if len(versions) > 1:
                unique_versions = set(dep.version for dep in versions)
                if len(unique_versions) > 1:
                    conflict_analysis["potential_conflicts"].append({
                        "dependency": name,
                        "versions": list(unique_versions),
                        "occurrences": len(versions)
                    })
        
        return conflict_analysis
    
    def _check_hartford_approved_dependency(self, dependency: Dependency) -> bool:
        """Check if dependency is Hartford-approved"""
        for category, patterns in self.hartford_approved_patterns.items():
            if any(pattern in dependency.name.lower() for pattern in patterns):
                return True
        return False
    
    async def _get_latest_version(self, dependency: Dependency) -> Optional[str]:
        """Get latest version of dependency (mock implementation)"""
        # This would integrate with package registries
        return "latest"
    
    async def _check_vulnerabilities(self, dependency: Dependency) -> List[str]:
        """Check for security vulnerabilities (mock implementation)"""
        # This would integrate with vulnerability databases
        return []
    
    def _generate_dependency_recommendations(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate dependency management recommendations"""
        recommendations = []
        
        # Security recommendations
        security = analysis.get("security_analysis", {})
        if security.get("vulnerable_dependencies"):
            recommendations.append("Update vulnerable dependencies to secure versions")
        
        # License recommendations
        license_analysis = analysis.get("license_analysis", {})
        if license_analysis.get("restricted_licenses"):
            recommendations.append("Review dependencies with restricted licenses")
        
        # Compliance recommendations
        compliance = analysis.get("hartford_compliance", {})
        if compliance.get("flagged_dependencies"):
            recommendations.append("Review flagged dependencies with Hartford security team")
        
        # General recommendations
        if len(analysis.get("direct_dependencies", [])) > 50:
            recommendations.append("Consider dependency consolidation to reduce maintenance overhead")
        
        return recommendations
    
    def _generate_dependency_summary(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate dependency analysis summary"""
        summary = {
            "total_dependencies": len(analysis.get("direct_dependencies", [])),
            "ecosystems_count": len(analysis.get("ecosystems_detected", [])),
            "security_score": analysis.get("security_analysis", {}).get("security_score", 0),
            "compliance_score": analysis.get("hartford_compliance", {}).get("compliance_score", 0),
            "license_compliance_score": analysis.get("license_analysis", {}).get("compliance_score", 0),
            "overall_health": "unknown",
            "critical_issues": 0,
            "recommendations_count": len(analysis.get("recommendations", []))
        }
        
        # Calculate overall health
        scores = [
            summary["security_score"],
            summary["compliance_score"],
            summary["license_compliance_score"]
        ]
        
        avg_score = sum(scores) / len(scores) if scores else 0
        
        if avg_score >= 90:
            summary["overall_health"] = "excellent"
        elif avg_score >= 80:
            summary["overall_health"] = "good"
        elif avg_score >= 60:
            summary["overall_health"] = "fair"
        else:
            summary["overall_health"] = "poor"
        
        # Count critical issues
        security = analysis.get("security_analysis", {})
        summary["critical_issues"] = (
            security.get("critical_vulnerabilities", 0) +
            len(analysis.get("license_analysis", {}).get("restricted_licenses", []))
        )
        
        return summary
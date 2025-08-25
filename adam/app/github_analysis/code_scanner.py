"""
ADAM Code Scanner

Advanced pattern detection and code understanding for large Hartford Insurance codebases.
Performs intelligent analysis of code structure, patterns, and business logic.
"""

import os
import ast
import re
import logging
from typing import Dict, Any, List, Optional, Set, Tuple, Union
from pathlib import Path
from dataclasses import dataclass
from collections import defaultdict, Counter
import json
import hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed
import asyncio

from .github_client import ADAMGitHubClient


@dataclass
class CodePattern:
    """Represents a detected code pattern"""
    pattern_type: str
    pattern_name: str
    file_path: str
    line_number: int
    confidence_score: float
    context: str
    metadata: Dict[str, Any]
    hartford_relevance: float


@dataclass
class BusinessLogicPattern:
    """Represents Hartford business logic pattern"""
    domain: str  # "policy", "claims", "underwriting", etc.
    pattern_type: str
    description: str
    file_paths: List[str]
    complexity_score: float
    integration_points: List[str]


class ADAMCodeScanner:
    """
    Production code scanner for ADAM with Hartford Insurance pattern recognition
    
    Capabilities:
    - Pattern detection in large codebases (100K+ lines)
    - Business logic understanding
    - Architecture pattern identification
    - Hartford-specific pattern recognition
    - Code quality and complexity analysis
    """
    
    def __init__(self):
        self.logger = logging.getLogger('adam.code_scanner')
        
        # Hartford Insurance business patterns
        self.hartford_business_patterns = {
            "policy_management": {
                "keywords": ["policy", "coverage", "premium", "deductible", "limit", "endorsement"],
                "class_patterns": [
                    r".*Policy.*", r".*Coverage.*", r".*Premium.*", r".*Endorsement.*",
                    r".*Deductible.*", r".*Limit.*"
                ],
                "method_patterns": [
                    r"create.*Policy", r"update.*Policy", r"cancel.*Policy", r"renew.*Policy",
                    r"calculate.*Premium", r"add.*Coverage", r"remove.*Coverage"
                ]
            },
            "claims_processing": {
                "keywords": ["claim", "settlement", "adjuster", "investigation", "payment", "reserve"],
                "class_patterns": [
                    r".*Claim.*", r".*Settlement.*", r".*Adjuster.*", r".*Investigation.*",
                    r".*Reserve.*", r".*Payment.*"
                ],
                "method_patterns": [
                    r"submit.*Claim", r"process.*Claim", r"investigate.*Claim", r"settle.*Claim",
                    r"calculate.*Reserve", r"make.*Payment"
                ]
            },
            "underwriting": {
                "keywords": ["underwrite", "risk", "rating", "score", "assessment", "evaluation"],
                "class_patterns": [
                    r".*Underwr.*", r".*Risk.*", r".*Rating.*", r".*Score.*", r".*Assessment.*"
                ],
                "method_patterns": [
                    r"underwrite.*", r"assess.*Risk", r"calculate.*Rate", r"evaluate.*Risk",
                    r"score.*Application"
                ]
            },
            "customer_management": {
                "keywords": ["customer", "client", "account", "contact", "profile", "relationship"],
                "class_patterns": [
                    r".*Customer.*", r".*Client.*", r".*Account.*", r".*Contact.*", r".*Profile.*"
                ],
                "method_patterns": [
                    r"create.*Customer", r"update.*Profile", r"manage.*Account", r"add.*Contact"
                ]
            }
        }
        
        # Code quality patterns
        self.code_quality_patterns = {
            "design_patterns": {
                "singleton": [r"private static.*instance", r"getInstance\(\)", r"private.*constructor"],
                "factory": [r"create.*", r"build.*", r"Factory", r"Builder"],
                "observer": [r"Observer", r"Listener", r"notify.*", r"subscribe.*"],
                "strategy": [r"Strategy", r"Algorithm", r"Context"],
                "decorator": [r"Decorator", r"Component", r"ConcreteComponent"],
                "facade": [r"Facade", r"unified.*interface"],
                "repository": [r"Repository", r"DAO", r"DataAccess"],
                "service": [r"Service", r"Manager", r"Handler"]
            },
            "anti_patterns": {
                "god_class": {"max_methods": 20, "max_lines": 500},
                "long_method": {"max_lines": 50},
                "duplicate_code": {"similarity_threshold": 0.8},
                "magic_numbers": [r"\d+", r"(?<![\w.])\d+(?![\w.])"],
                "commented_code": [r"^\s*//.*[{};]", r"^\s*\*.*[{};]"]
            }
        }
        
        # Security patterns
        self.security_patterns = {
            "authentication": [
                r"@PreAuthorize", r"@Secured", r"@RolesAllowed", r"authenticate",
                r"login", r"logout", r"password", r"credential"
            ],
            "authorization": [
                r"authorize", r"permission", r"role", r"privilege", r"access.*control"
            ],
            "encryption": [
                r"encrypt", r"decrypt", r"cipher", r"hash", r"digest", r"crypto"
            ],
            "input_validation": [
                r"validate", r"sanitize", r"escape", r"filter", r"@Valid", r"@NotNull"
            ],
            "audit": [
                r"audit", r"log", r"track", r"record", r"@Auditable"
            ]
        }
    
    async def scan_codebase_comprehensive(self, repo_path: str, 
                                        scan_depth: str = "full") -> Dict[str, Any]:
        """
        Perform comprehensive codebase scanning
        
        Args:
            repo_path: Path to repository
            scan_depth: "quick" | "standard" | "full" | "deep"
        """
        try:
            self.logger.info(f"ADAM starting {scan_depth} code scan of {repo_path}")
            
            scan_results = {
                "file_analysis": {},
                "pattern_detection": {},
                "business_logic": {},
                "code_quality": {},
                "security_analysis": {},
                "architecture_patterns": {},
                "hartford_compliance": {},
                "complexity_metrics": {}
            }
            
            # Get all scannable files
            scannable_files = self._get_scannable_files(repo_path)
            self.logger.info(f"Found {len(scannable_files)} files to scan")
            
            # Perform different levels of scanning
            if scan_depth in ["quick", "standard", "full", "deep"]:
                scan_results["file_analysis"] = await self._analyze_file_structure(scannable_files)
                scan_results["pattern_detection"] = await self._detect_code_patterns(scannable_files)
            
            if scan_depth in ["standard", "full", "deep"]:
                scan_results["business_logic"] = await self._analyze_business_logic(scannable_files)
                scan_results["code_quality"] = await self._analyze_code_quality(scannable_files)
            
            if scan_depth in ["full", "deep"]:
                scan_results["security_analysis"] = await self._analyze_security_patterns(scannable_files)
                scan_results["architecture_patterns"] = await self._analyze_architecture_patterns(scannable_files)
            
            if scan_depth == "deep":
                scan_results["complexity_metrics"] = await self._calculate_complexity_metrics(scannable_files)
                scan_results["hartford_compliance"] = await self._check_hartford_compliance(scannable_files)
            
            # Generate summary
            scan_results["scan_summary"] = self._generate_scan_summary(scan_results)
            
            return {"status": "success", "data": scan_results}
            
        except Exception as e:
            self.logger.error(f"Code scanning failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    def _get_scannable_files(self, repo_path: str) -> List[str]:
        """Get list of files that should be scanned"""
        scannable_extensions = {
            '.py', '.java', '.js', '.jsx', '.ts', '.tsx', '.cs', '.cpp', '.c', '.h',
            '.go', '.php', '.rb', '.scala', '.kt', '.swift', '.m', '.mm'
        }
        
        scannable_files = []
        exclude_dirs = {
            '.git', '.svn', 'node_modules', '__pycache__', 'target', 'build',
            'dist', 'vendor', '.vscode', '.idea', 'bin', 'obj'
        }
        
        for root, dirs, files in os.walk(repo_path):
            # Filter out excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                if Path(file).suffix.lower() in scannable_extensions:
                    file_path = os.path.join(root, file)
                    # Skip very large files (> 10MB)
                    try:
                        if os.path.getsize(file_path) < 10 * 1024 * 1024:
                            scannable_files.append(file_path)
                    except OSError:
                        continue
        
        return scannable_files
    
    async def _analyze_file_structure(self, file_paths: List[str]) -> Dict[str, Any]:
        """Analyze file structure and organization"""
        try:
            structure_analysis = {
                "total_files": len(file_paths),
                "files_by_language": {},
                "files_by_directory": {},
                "large_files": [],
                "empty_files": [],
                "duplicates": []
            }
            
            # Analyze each file
            for file_path in file_paths:
                try:
                    # Language detection
                    ext = Path(file_path).suffix.lower()
                    language = self._get_language_from_extension(ext)
                    structure_analysis["files_by_language"][language] = \
                        structure_analysis["files_by_language"].get(language, 0) + 1
                    
                    # Directory grouping
                    directory = os.path.dirname(file_path)
                    structure_analysis["files_by_directory"][directory] = \
                        structure_analysis["files_by_directory"].get(directory, 0) + 1
                    
                    # File size analysis
                    size = os.path.getsize(file_path)
                    if size > 100 * 1024:  # > 100KB
                        structure_analysis["large_files"].append({
                            "path": file_path,
                            "size_kb": round(size / 1024, 2)
                        })
                    elif size == 0:
                        structure_analysis["empty_files"].append(file_path)
                
                except Exception as e:
                    self.logger.warning(f"Error analyzing file {file_path}: {str(e)}")
                    continue
            
            return structure_analysis
            
        except Exception as e:
            self.logger.error(f"File structure analysis failed: {str(e)}")
            return {}
    
    async def _detect_code_patterns(self, file_paths: List[str]) -> Dict[str, Any]:
        """Detect various code patterns across the codebase"""
        try:
            pattern_results = {
                "design_patterns": [],
                "hartford_patterns": [],
                "common_patterns": [],
                "anti_patterns": []
            }
            
            # Use thread pool for parallel processing
            with ThreadPoolExecutor(max_workers=4) as executor:
                futures = []
                
                for file_path in file_paths:
                    future = executor.submit(self._analyze_file_patterns, file_path)
                    futures.append((file_path, future))
                
                for file_path, future in futures:
                    try:
                        file_patterns = future.result(timeout=10)  # 10 second timeout per file
                        
                        # Aggregate patterns
                        for pattern_type, patterns in file_patterns.items():
                            if pattern_type in pattern_results:
                                pattern_results[pattern_type].extend(patterns)
                        
                    except Exception as e:
                        self.logger.warning(f"Pattern detection failed for {file_path}: {str(e)}")
                        continue
            
            # Remove duplicates and sort by confidence
            for pattern_type in pattern_results:
                pattern_results[pattern_type] = self._deduplicate_patterns(
                    pattern_results[pattern_type]
                )
            
            return pattern_results
            
        except Exception as e:
            self.logger.error(f"Pattern detection failed: {str(e)}")
            return {}
    
    def _analyze_file_patterns(self, file_path: str) -> Dict[str, List[CodePattern]]:
        """Analyze patterns in a single file"""
        patterns = {
            "design_patterns": [],
            "hartford_patterns": [],
            "common_patterns": [],
            "anti_patterns": []
        }
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            lines = content.split('\n')
            
            # Design pattern detection
            patterns["design_patterns"].extend(
                self._detect_design_patterns(file_path, content, lines)
            )
            
            # Hartford business pattern detection
            patterns["hartford_patterns"].extend(
                self._detect_hartford_patterns(file_path, content, lines)
            )
            
            # Common pattern detection
            patterns["common_patterns"].extend(
                self._detect_common_patterns(file_path, content, lines)
            )
            
            # Anti-pattern detection
            patterns["anti_patterns"].extend(
                self._detect_anti_patterns(file_path, content, lines)
            )
            
        except Exception as e:
            self.logger.warning(f"Error analyzing patterns in {file_path}: {str(e)}")
        
        return patterns
    
    def _detect_design_patterns(self, file_path: str, content: str, lines: List[str]) -> List[CodePattern]:
        """Detect design patterns in file"""
        patterns = []
        
        for pattern_name, indicators in self.code_quality_patterns["design_patterns"].items():
            for i, line in enumerate(lines):
                for indicator in indicators:
                    if re.search(indicator, line, re.IGNORECASE):
                        pattern = CodePattern(
                            pattern_type="design_pattern",
                            pattern_name=pattern_name,
                            file_path=file_path,
                            line_number=i + 1,
                            confidence_score=0.7,
                            context=line.strip(),
                            metadata={"indicator": indicator},
                            hartford_relevance=0.5
                        )
                        patterns.append(pattern)
                        break  # One match per line
        
        return patterns
    
    def _detect_hartford_patterns(self, file_path: str, content: str, lines: List[str]) -> List[CodePattern]:
        """Detect Hartford business patterns"""
        patterns = []
        
        for domain, domain_patterns in self.hartford_business_patterns.items():
            # Check class patterns
            for class_pattern in domain_patterns["class_patterns"]:
                matches = re.finditer(class_pattern, content, re.IGNORECASE | re.MULTILINE)
                for match in matches:
                    line_num = content[:match.start()].count('\n') + 1
                    pattern = CodePattern(
                        pattern_type="hartford_business_pattern",
                        pattern_name=f"{domain}_class",
                        file_path=file_path,
                        line_number=line_num,
                        confidence_score=0.8,
                        context=lines[line_num - 1].strip() if line_num <= len(lines) else "",
                        metadata={"domain": domain, "match": match.group()},
                        hartford_relevance=0.9
                    )
                    patterns.append(pattern)
            
            # Check method patterns
            for method_pattern in domain_patterns["method_patterns"]:
                matches = re.finditer(method_pattern, content, re.IGNORECASE | re.MULTILINE)
                for match in matches:
                    line_num = content[:match.start()].count('\n') + 1
                    pattern = CodePattern(
                        pattern_type="hartford_business_pattern",
                        pattern_name=f"{domain}_method",
                        file_path=file_path,
                        line_number=line_num,
                        confidence_score=0.85,
                        context=lines[line_num - 1].strip() if line_num <= len(lines) else "",
                        metadata={"domain": domain, "match": match.group()},
                        hartford_relevance=0.95
                    )
                    patterns.append(pattern)
        
        return patterns
    
    def _detect_common_patterns(self, file_path: str, content: str, lines: List[str]) -> List[CodePattern]:
        """Detect common programming patterns"""
        patterns = []
        
        # TODO/FIXME patterns
        todo_patterns = [r"TODO", r"FIXME", r"HACK", r"XXX"]
        for i, line in enumerate(lines):
            for pattern in todo_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    patterns.append(CodePattern(
                        pattern_type="todo_pattern",
                        pattern_name=pattern.lower(),
                        file_path=file_path,
                        line_number=i + 1,
                        confidence_score=1.0,
                        context=line.strip(),
                        metadata={"type": "technical_debt"},
                        hartford_relevance=0.3
                    ))
        
        return patterns
    
    def _detect_anti_patterns(self, file_path: str, content: str, lines: List[str]) -> List[CodePattern]:
        """Detect anti-patterns and code smells"""
        patterns = []
        
        # Long method detection
        method_lines = 0
        current_method = None
        
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            
            # Simple method detection (works for most languages)
            if re.match(r'^\s*(public|private|protected|static).*\(.*\)\s*{?\s*$', line_stripped):
                if current_method and method_lines > 50:  # Long method threshold
                    patterns.append(CodePattern(
                        pattern_type="anti_pattern",
                        pattern_name="long_method",
                        file_path=file_path,
                        line_number=current_method,
                        confidence_score=0.8,
                        context=f"Method has {method_lines} lines",
                        metadata={"lines": method_lines},
                        hartford_relevance=0.4
                    ))
                current_method = i + 1
                method_lines = 0
            elif line_stripped and not line_stripped.startswith('//'):
                method_lines += 1
        
        # Magic number detection
        for i, line in enumerate(lines):
            if re.search(r'\b\d{2,}\b', line) and not re.search(r'["\'].*\d+.*["\']', line):
                patterns.append(CodePattern(
                    pattern_type="anti_pattern",
                    pattern_name="magic_number",
                    file_path=file_path,
                    line_number=i + 1,
                    confidence_score=0.6,
                    context=line.strip(),
                    metadata={"type": "maintainability"},
                    hartford_relevance=0.3
                ))
        
        return patterns
    
    async def _analyze_business_logic(self, file_paths: List[str]) -> Dict[str, Any]:
        """Analyze Hartford business logic patterns"""
        try:
            business_analysis = {
                "domains_identified": [],
                "business_processes": [],
                "data_models": [],
                "business_rules": [],
                "compliance_patterns": []
            }
            
            # Identify business domains
            domain_files = defaultdict(list)
            
            for file_path in file_paths:
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read().lower()
                    
                    for domain, patterns in self.hartford_business_patterns.items():
                        keyword_matches = sum(1 for keyword in patterns["keywords"] 
                                            if keyword in content)
                        
                        if keyword_matches >= 2:  # Threshold for domain relevance
                            domain_files[domain].append({
                                "file_path": file_path,
                                "keyword_matches": keyword_matches,
                                "relevance_score": keyword_matches / len(patterns["keywords"])
                            })
                
                except Exception as e:
                    continue
            
            # Analyze each identified domain
            for domain, files in domain_files.items():
                business_analysis["domains_identified"].append({
                    "domain": domain,
                    "file_count": len(files),
                    "files": files[:10],  # Top 10 most relevant files
                    "total_relevance": sum(f["relevance_score"] for f in files)
                })
            
            return business_analysis
            
        except Exception as e:
            self.logger.error(f"Business logic analysis failed: {str(e)}")
            return {}
    
    async def _analyze_code_quality(self, file_paths: List[str]) -> Dict[str, Any]:
        """Analyze code quality metrics"""
        try:
            quality_metrics = {
                "complexity_distribution": {},
                "maintainability_issues": [],
                "code_duplication": [],
                "documentation_coverage": 0.0,
                "test_coverage_estimate": 0.0
            }
            
            # Simple complexity analysis
            complexity_scores = []
            documented_files = 0
            test_files = 0
            
            for file_path in file_paths:
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    lines = content.split('\n')
                    
                    # Simple complexity calculation
                    complexity = self._calculate_cyclomatic_complexity(content)
                    complexity_scores.append(complexity)
                    
                    # Documentation check
                    comment_lines = sum(1 for line in lines 
                                      if line.strip().startswith(('///', '/**', '#')))
                    if comment_lines > len(lines) * 0.1:  # 10% comments threshold
                        documented_files += 1
                    
                    # Test file detection
                    if any(keyword in file_path.lower() 
                          for keyword in ['test', 'spec', 'unittest']):
                        test_files += 1
                
                except Exception as e:
                    continue
            
            # Calculate metrics
            if complexity_scores:
                avg_complexity = sum(complexity_scores) / len(complexity_scores)
                quality_metrics["complexity_distribution"] = {
                    "average": round(avg_complexity, 2),
                    "high_complexity_files": sum(1 for c in complexity_scores if c > 10),
                    "low_complexity_files": sum(1 for c in complexity_scores if c <= 5)
                }
            
            quality_metrics["documentation_coverage"] = round(
                documented_files / len(file_paths) * 100, 1
            ) if file_paths else 0.0
            
            quality_metrics["test_coverage_estimate"] = round(
                test_files / len(file_paths) * 100, 1
            ) if file_paths else 0.0
            
            return quality_metrics
            
        except Exception as e:
            self.logger.error(f"Code quality analysis failed: {str(e)}")
            return {}
    
    async def _analyze_security_patterns(self, file_paths: List[str]) -> Dict[str, Any]:
        """Analyze security patterns and potential vulnerabilities"""
        try:
            security_analysis = {
                "authentication_patterns": [],
                "authorization_patterns": [],
                "encryption_usage": [],
                "input_validation": [],
                "audit_logging": [],
                "potential_vulnerabilities": []
            }
            
            for file_path in file_paths:
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    # Check for security patterns
                    for pattern_type, indicators in self.security_patterns.items():
                        matches = []
                        for indicator in indicators:
                            pattern_matches = re.finditer(indicator, content, re.IGNORECASE)
                            for match in pattern_matches:
                                line_num = content[:match.start()].count('\n') + 1
                                matches.append({
                                    "file_path": file_path,
                                    "line_number": line_num,
                                    "match": match.group(),
                                    "context": content.split('\n')[line_num - 1].strip()
                                })
                        
                        if matches:
                            security_analysis[f"{pattern_type}_patterns"].extend(matches)
                
                except Exception as e:
                    continue
            
            return security_analysis
            
        except Exception as e:
            self.logger.error(f"Security analysis failed: {str(e)}")
            return {}
    
    async def _analyze_architecture_patterns(self, file_paths: List[str]) -> Dict[str, Any]:
        """Analyze architectural patterns in the codebase"""
        try:
            architecture_analysis = {
                "layered_architecture": False,
                "mvc_pattern": False,
                "microservices_indicators": [],
                "dependency_injection": [],
                "event_driven_patterns": [],
                "api_patterns": []
            }
            
            # Look for architectural patterns
            mvc_indicators = {"model": 0, "view": 0, "controller": 0}
            layer_indicators = {"controller": 0, "service": 0, "repository": 0, "dao": 0}
            
            for file_path in file_paths:
                file_path_lower = file_path.lower()
                
                # MVC pattern detection
                for component in mvc_indicators:
                    if component in file_path_lower:
                        mvc_indicators[component] += 1
                
                # Layered architecture detection
                for layer in layer_indicators:
                    if layer in file_path_lower:
                        layer_indicators[layer] += 1
            
            # Determine patterns
            architecture_analysis["mvc_pattern"] = all(count > 0 for count in mvc_indicators.values())
            architecture_analysis["layered_architecture"] = sum(layer_indicators.values()) >= 3
            
            return architecture_analysis
            
        except Exception as e:
            self.logger.error(f"Architecture analysis failed: {str(e)}")
            return {}
    
    async def _calculate_complexity_metrics(self, file_paths: List[str]) -> Dict[str, Any]:
        """Calculate various complexity metrics"""
        try:
            complexity_metrics = {
                "cyclomatic_complexity": {},
                "cognitive_complexity": {},
                "maintainability_index": {},
                "lines_of_code": {},
                "technical_debt_estimate": {}
            }
            
            total_loc = 0
            total_complexity = 0
            high_complexity_files = []
            
            for file_path in file_paths:
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    lines = content.split('\n')
                    loc = len([line for line in lines if line.strip() and not line.strip().startswith('//')])
                    total_loc += loc
                    
                    # Calculate complexity
                    complexity = self._calculate_cyclomatic_complexity(content)
                    total_complexity += complexity
                    
                    if complexity > 15:  # High complexity threshold
                        high_complexity_files.append({
                            "file_path": file_path,
                            "complexity": complexity,
                            "loc": loc
                        })
                
                except Exception as e:
                    continue
            
            complexity_metrics["lines_of_code"]["total"] = total_loc
            complexity_metrics["cyclomatic_complexity"]["average"] = round(
                total_complexity / len(file_paths), 2
            ) if file_paths else 0
            complexity_metrics["cyclomatic_complexity"]["high_complexity_files"] = high_complexity_files[:10]
            
            return complexity_metrics
            
        except Exception as e:
            self.logger.error(f"Complexity calculation failed: {str(e)}")
            return {}
    
    async def _check_hartford_compliance(self, file_paths: List[str]) -> Dict[str, Any]:
        """Check Hartford-specific compliance requirements"""
        try:
            compliance_check = {
                "pci_compliance_indicators": [],
                "audit_logging_coverage": 0.0,
                "security_annotations": [],
                "data_classification_patterns": [],
                "regulatory_compliance": []
            }
            
            # Check for compliance patterns
            pci_keywords = ["credit", "card", "payment", "financial", "sensitive"]
            audit_patterns = ["@Auditable", "@Audit", "audit", "log"]
            
            pci_files = []
            audit_files = []
            
            for file_path in file_paths:
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read().lower()
                    
                    # PCI compliance check
                    pci_matches = sum(1 for keyword in pci_keywords if keyword in content)
                    if pci_matches >= 2:
                        pci_files.append({
                            "file_path": file_path,
                            "pci_indicators": pci_matches
                        })
                    
                    # Audit logging check
                    audit_matches = sum(1 for pattern in audit_patterns if pattern in content)
                    if audit_matches > 0:
                        audit_files.append(file_path)
                
                except Exception as e:
                    continue
            
            compliance_check["pci_compliance_indicators"] = pci_files
            compliance_check["audit_logging_coverage"] = round(
                len(audit_files) / len(file_paths) * 100, 1
            ) if file_paths else 0.0
            
            return compliance_check
            
        except Exception as e:
            self.logger.error(f"Hartford compliance check failed: {str(e)}")
            return {}
    
    def _get_language_from_extension(self, extension: str) -> str:
        """Get programming language from file extension"""
        language_map = {
            '.py': 'Python',
            '.java': 'Java',
            '.js': 'JavaScript',
            '.jsx': 'JavaScript',
            '.ts': 'TypeScript',
            '.tsx': 'TypeScript',
            '.cs': 'C#',
            '.cpp': 'C++',
            '.c': 'C',
            '.h': 'C/C++',
            '.go': 'Go',
            '.php': 'PHP',
            '.rb': 'Ruby',
            '.scala': 'Scala',
            '.kt': 'Kotlin',
            '.swift': 'Swift',
            '.m': 'Objective-C',
            '.mm': 'Objective-C++'
        }
        
        return language_map.get(extension.lower(), 'Unknown')
    
    def _calculate_cyclomatic_complexity(self, content: str) -> int:
        """Calculate cyclomatic complexity (simplified version)"""
        # Count decision points
        decision_keywords = [
            r'\bif\b', r'\belse\b', r'\belif\b', r'\bwhile\b', r'\bfor\b',
            r'\bswitch\b', r'\bcase\b', r'\btry\b', r'\bcatch\b', r'\b&&\b', r'\b\|\|\b'
        ]
        
        complexity = 1  # Base complexity
        
        for keyword in decision_keywords:
            matches = re.findall(keyword, content, re.IGNORECASE)
            complexity += len(matches)
        
        return complexity
    
    def _deduplicate_patterns(self, patterns: List[CodePattern]) -> List[dict]:
        """Remove duplicate patterns and convert to dict"""
        seen = set()
        unique_patterns = []
        
        for pattern in patterns:
            # Create a hash of the pattern for deduplication
            pattern_hash = hashlib.md5(
                f"{pattern.pattern_type}:{pattern.pattern_name}:{pattern.file_path}:{pattern.line_number}".encode()
            ).hexdigest()
            
            if pattern_hash not in seen:
                seen.add(pattern_hash)
                unique_patterns.append(pattern.__dict__)
        
        # Sort by confidence score and Hartford relevance
        unique_patterns.sort(
            key=lambda x: (x["confidence_score"], x["hartford_relevance"]), 
            reverse=True
        )
        
        return unique_patterns
    
    def _generate_scan_summary(self, scan_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive scan summary"""
        summary = {
            "total_files_scanned": 0,
            "patterns_detected": 0,
            "hartford_patterns_found": 0,
            "security_issues_found": 0,
            "code_quality_score": 0.0,
            "complexity_level": "unknown",
            "hartford_compliance_score": 0.0,
            "recommendations": []
        }
        
        # Extract metrics from scan results
        if "file_analysis" in scan_results:
            summary["total_files_scanned"] = scan_results["file_analysis"].get("total_files", 0)
        
        if "pattern_detection" in scan_results:
            pattern_detection = scan_results["pattern_detection"]
            summary["patterns_detected"] = sum(
                len(patterns) for patterns in pattern_detection.values()
            )
            summary["hartford_patterns_found"] = len(pattern_detection.get("hartford_patterns", []))
        
        if "security_analysis" in scan_results:
            security_analysis = scan_results["security_analysis"]
            summary["security_issues_found"] = len(security_analysis.get("potential_vulnerabilities", []))
        
        # Generate recommendations
        recommendations = []
        
        if summary["hartford_patterns_found"] > 10:
            recommendations.append("Strong Hartford business domain presence detected")
        
        if summary["security_issues_found"] > 5:
            recommendations.append("Security review recommended due to multiple security patterns")
        
        if "code_quality" in scan_results:
            quality = scan_results["code_quality"]
            if quality.get("documentation_coverage", 0) < 30:
                recommendations.append("Improve code documentation coverage")
        
        summary["recommendations"] = recommendations
        
        return summary
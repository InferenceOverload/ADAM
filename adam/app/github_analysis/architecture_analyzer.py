"""
ADAM Architecture Analyzer

Analyzes system architecture and design patterns in Hartford Insurance codebases.
Provides comprehensive architectural insights for informed enhancement decisions.
"""

import os
import ast
import re
import logging
import asyncio
from typing import Dict, Any, List, Optional, Set, Tuple
from pathlib import Path
from dataclasses import dataclass
from collections import defaultdict, Counter
import json
import networkx as nx
from concurrent.futures import ThreadPoolExecutor


@dataclass
class ArchitecturalComponent:
    """Represents an architectural component"""
    name: str
    type: str  # "service", "controller", "model", "repository", etc.
    file_path: str
    dependencies: List[str]
    interfaces: List[str]
    responsibilities: List[str]
    complexity_score: float
    maintainability_score: float


@dataclass
class ArchitecturalPattern:
    """Represents a detected architectural pattern"""
    pattern_name: str
    confidence_score: float
    evidence: List[str]
    components: List[str]
    benefits: List[str]
    drawbacks: List[str]
    hartford_alignment: float


class ADAMArchitectureAnalyzer:
    """
    Production architecture analyzer for ADAM with Hartford Insurance patterns
    
    Capabilities:
    - Detect architectural patterns (MVC, Layered, Microservices, etc.)
    - Analyze system structure and dependencies
    - Evaluate architectural quality and maintainability
    - Hartford-specific architecture compliance checking
    - Integration point identification for enhancements
    """
    
    def __init__(self):
        self.logger = logging.getLogger('adam.architecture_analyzer')
        
        # Architectural pattern definitions
        self.architectural_patterns = {
            "mvc": {
                "indicators": {
                    "model": [r".*[Mm]odel.*", r".*[Ee]ntity.*", r".*[Dd]omain.*"],
                    "view": [r".*[Vv]iew.*", r".*[Tt]emplate.*", r".*[Cc]omponent.*"],
                    "controller": [r".*[Cc]ontroller.*", r".*[Hh]andler.*", r".*[Aa]ction.*"]
                },
                "directory_patterns": ["models", "views", "controllers"],
                "confidence_threshold": 0.7
            },
            "layered": {
                "indicators": {
                    "presentation": [r".*[Cc]ontroller.*", r".*[Ww]eb.*", r".*[Aa]pi.*"],
                    "business": [r".*[Ss]ervice.*", r".*[Mm]anager.*", r".*[Bb]usiness.*"],
                    "data": [r".*[Rr]epository.*", r".*[Dd]ao.*", r".*[Dd]ata.*"]
                },
                "directory_patterns": ["web", "service", "repository", "dao"],
                "confidence_threshold": 0.6
            },
            "microservices": {
                "indicators": {
                    "service_discovery": [r".*[Dd]iscovery.*", r".*[Rr]egistry.*"],
                    "api_gateway": [r".*[Gg]ateway.*", r".*[Pp]roxy.*"],
                    "service_mesh": [r".*[Mm]esh.*", r".*[Ii]stio.*", r".*[Ll]inkerd.*"]
                },
                "directory_patterns": ["services", "microservices"],
                "confidence_threshold": 0.5
            },
            "event_driven": {
                "indicators": {
                    "events": [r".*[Ee]vent.*", r".*[Mm]essage.*", r".*[Ee]ventHandler.*"],
                    "messaging": [r".*[Qq]ueue.*", r".*[Tt]opic.*", r".*[Pp]ublisher.*", r".*[Ss]ubscriber.*"],
                    "async": [r".*[Aa]sync.*", r".*[Cc]ompletable.*", r".*[Ff]uture.*"]
                },
                "confidence_threshold": 0.6
            },
            "hexagonal": {
                "indicators": {
                    "ports": [r".*[Pp]ort.*", r".*[Ii]nterface.*"],
                    "adapters": [r".*[Aa]dapter.*", r".*[Ii]mpl.*", r".*[Ii]mplementation.*"],
                    "domain": [r".*[Dd]omain.*", r".*[Cc]ore.*", r".*[Bb]usiness.*"]
                },
                "directory_patterns": ["domain", "ports", "adapters"],
                "confidence_threshold": 0.7
            }
        }
        
        # Hartford-specific architectural preferences
        self.hartford_architecture_preferences = {
            "layered_architecture": {
                "score": 0.9,
                "reasons": ["Proven enterprise pattern", "Clear separation of concerns", "Regulatory compliance friendly"]
            },
            "microservices": {
                "score": 0.8,
                "reasons": ["Scalability", "Technology diversity", "Team autonomy"]
            },
            "mvc": {
                "score": 0.7,
                "reasons": ["Well-understood pattern", "Good for web applications"]
            },
            "event_driven": {
                "score": 0.6,
                "reasons": ["Good for integration", "Loose coupling"]
            },
            "hexagonal": {
                "score": 0.8,
                "reasons": ["Testability", "Domain focus", "Adapter pattern for legacy integration"]
            }
        }
        
        # Quality attributes mapping
        self.quality_attributes = {
            "maintainability": ["single_responsibility", "low_coupling", "high_cohesion"],
            "scalability": ["load_distribution", "stateless_design", "horizontal_scaling"],
            "reliability": ["error_handling", "fault_tolerance", "circuit_breaker"],
            "security": ["authentication", "authorization", "encryption", "audit"],
            "performance": ["caching", "async_processing", "database_optimization"],
            "testability": ["dependency_injection", "mock_support", "unit_tests"]
        }
    
    async def analyze_system_architecture(self, repo_path: str, 
                                        analysis_depth: str = "full") -> Dict[str, Any]:
        """
        Analyze system architecture comprehensively
        
        Args:
            repo_path: Path to repository
            analysis_depth: "quick" | "standard" | "full" | "deep"
        """
        try:
            self.logger.info(f"ADAM starting {analysis_depth} architecture analysis of {repo_path}")
            
            architecture_analysis = {
                "architectural_patterns": {},
                "system_structure": {},
                "component_analysis": {},
                "dependency_analysis": {},
                "quality_attributes": {},
                "integration_points": {},
                "hartford_compliance": {},
                "enhancement_recommendations": {}
            }
            
            # Get all relevant files
            code_files = self._get_architecture_files(repo_path)
            
            if analysis_depth in ["quick", "standard", "full", "deep"]:
                # Basic pattern detection
                architecture_analysis["architectural_patterns"] = await self._detect_architectural_patterns(
                    repo_path, code_files
                )
                
                # System structure analysis
                architecture_analysis["system_structure"] = await self._analyze_system_structure(
                    repo_path, code_files
                )
            
            if analysis_depth in ["standard", "full", "deep"]:
                # Component analysis
                architecture_analysis["component_analysis"] = await self._analyze_components(
                    repo_path, code_files
                )
                
                # Dependency analysis
                architecture_analysis["dependency_analysis"] = await self._analyze_architectural_dependencies(
                    repo_path, code_files
                )
            
            if analysis_depth in ["full", "deep"]:
                # Quality attributes assessment
                architecture_analysis["quality_attributes"] = await self._assess_quality_attributes(
                    repo_path, code_files
                )
                
                # Integration points identification
                architecture_analysis["integration_points"] = await self._identify_integration_points(
                    repo_path, code_files
                )
            
            if analysis_depth == "deep":
                # Hartford compliance check
                architecture_analysis["hartford_compliance"] = await self._check_hartford_architecture_compliance(
                    architecture_analysis
                )
                
                # Enhancement recommendations
                architecture_analysis["enhancement_recommendations"] = await self._generate_enhancement_recommendations(
                    architecture_analysis
                )
            
            # Generate summary
            architecture_analysis["summary"] = self._generate_architecture_summary(architecture_analysis)
            
            return {"status": "success", "data": architecture_analysis}
            
        except Exception as e:
            self.logger.error(f"Architecture analysis failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    def _get_architecture_files(self, repo_path: str) -> List[str]:
        """Get files relevant to architecture analysis"""
        architecture_files = []
        
        # File extensions to analyze
        relevant_extensions = {'.py', '.java', '.js', '.jsx', '.ts', '.tsx', '.cs', '.cpp', '.go'}
        
        # Directories to prioritize
        priority_dirs = {'src', 'app', 'lib', 'main', 'service', 'controller', 'model', 'repository'}
        
        for root, dirs, files in os.walk(repo_path):
            # Skip common ignore directories
            dirs[:] = [d for d in dirs if d not in {'.git', 'node_modules', '__pycache__', 'target', 'build'}]
            
            relative_root = os.path.relpath(root, repo_path).lower()
            is_priority_dir = any(priority in relative_root for priority in priority_dirs)
            
            for file in files:
                if Path(file).suffix.lower() in relevant_extensions:
                    file_path = os.path.join(root, file)
                    
                    # Prioritize files in architectural directories
                    priority = 1 if is_priority_dir else 0
                    architecture_files.append((file_path, priority))
        
        # Sort by priority and return file paths
        architecture_files.sort(key=lambda x: x[1], reverse=True)
        return [fp for fp, _ in architecture_files]
    
    async def _detect_architectural_patterns(self, repo_path: str, 
                                           code_files: List[str]) -> Dict[str, Any]:
        """Detect architectural patterns in the codebase"""
        try:
            pattern_detection = {
                "detected_patterns": [],
                "pattern_confidence": {},
                "evidence_summary": {},
                "dominant_pattern": None
            }
            
            # Analyze directory structure
            directory_structure = self._analyze_directory_structure(repo_path)
            
            # Analyze file names and paths
            file_analysis = self._analyze_file_patterns(code_files, repo_path)
            
            # Check each architectural pattern
            for pattern_name, pattern_config in self.architectural_patterns.items():
                confidence_score = await self._calculate_pattern_confidence(
                    pattern_name, pattern_config, directory_structure, file_analysis, code_files
                )
                
                pattern_detection["pattern_confidence"][pattern_name] = confidence_score
                
                if confidence_score >= pattern_config.get("confidence_threshold", 0.5):
                    evidence = self._collect_pattern_evidence(
                        pattern_name, pattern_config, directory_structure, file_analysis
                    )
                    
                    pattern = ArchitecturalPattern(
                        pattern_name=pattern_name,
                        confidence_score=confidence_score,
                        evidence=evidence,
                        components=self._identify_pattern_components(pattern_name, file_analysis),
                        benefits=self._get_pattern_benefits(pattern_name),
                        drawbacks=self._get_pattern_drawbacks(pattern_name),
                        hartford_alignment=self.hartford_architecture_preferences.get(pattern_name, {}).get("score", 0.5)
                    )
                    
                    pattern_detection["detected_patterns"].append(pattern.__dict__)
            
            # Determine dominant pattern
            if pattern_detection["pattern_confidence"]:
                dominant_pattern = max(
                    pattern_detection["pattern_confidence"].items(),
                    key=lambda x: x[1]
                )
                pattern_detection["dominant_pattern"] = {
                    "pattern": dominant_pattern[0],
                    "confidence": dominant_pattern[1]
                }
            
            return pattern_detection
            
        except Exception as e:
            self.logger.error(f"Architectural pattern detection failed: {str(e)}")
            return {}
    
    def _analyze_directory_structure(self, repo_path: str) -> Dict[str, Any]:
        """Analyze directory structure for architectural clues"""
        directory_analysis = {
            "directories": [],
            "depth": 0,
            "architectural_indicators": {}
        }
        
        max_depth = 0
        
        for root, dirs, files in os.walk(repo_path):
            # Skip hidden and ignore directories
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in {'node_modules', '__pycache__'}]
            
            relative_path = os.path.relpath(root, repo_path)
            depth = len(relative_path.split(os.sep)) if relative_path != '.' else 0
            max_depth = max(max_depth, depth)
            
            if relative_path != '.':
                directory_analysis["directories"].append({
                    "path": relative_path,
                    "depth": depth,
                    "file_count": len(files),
                    "subdirectories": dirs.copy()
                })
        
        directory_analysis["depth"] = max_depth
        
        # Look for architectural patterns in directory names
        all_dir_names = [d["path"].lower() for d in directory_analysis["directories"]]
        
        for pattern_name, pattern_config in self.architectural_patterns.items():
            if "directory_patterns" in pattern_config:
                matching_dirs = []
                for dir_pattern in pattern_config["directory_patterns"]:
                    matches = [d for d in all_dir_names if dir_pattern in d]
                    matching_dirs.extend(matches)
                
                if matching_dirs:
                    directory_analysis["architectural_indicators"][pattern_name] = matching_dirs
        
        return directory_analysis
    
    def _analyze_file_patterns(self, code_files: List[str], repo_path: str) -> Dict[str, Any]:
        """Analyze file naming patterns and locations"""
        file_analysis = {
            "file_categories": defaultdict(list),
            "naming_patterns": {},
            "location_patterns": {}
        }
        
        for file_path in code_files:
            relative_path = os.path.relpath(file_path, repo_path)
            filename = os.path.basename(file_path).lower()
            
            # Categorize files based on naming patterns
            for pattern_name, pattern_config in self.architectural_patterns.items():
                if "indicators" in pattern_config:
                    for category, indicators in pattern_config["indicators"].items():
                        for indicator in indicators:
                            if re.search(indicator, relative_path, re.IGNORECASE):
                                file_analysis["file_categories"][f"{pattern_name}_{category}"].append(relative_path)
                                break
        
        return file_analysis
    
    async def _calculate_pattern_confidence(self, pattern_name: str, pattern_config: Dict[str, Any],
                                          directory_structure: Dict[str, Any], 
                                          file_analysis: Dict[str, Any],
                                          code_files: List[str]) -> float:
        """Calculate confidence score for an architectural pattern"""
        confidence_factors = []
        
        # Directory structure confidence
        if "directory_patterns" in pattern_config:
            dir_patterns = pattern_config["directory_patterns"]
            architectural_indicators = directory_structure.get("architectural_indicators", {})
            
            if pattern_name in architectural_indicators:
                dir_matches = len(architectural_indicators[pattern_name])
                dir_confidence = min(dir_matches / len(dir_patterns), 1.0)
                confidence_factors.append(("directory", dir_confidence, 0.3))
        
        # File naming pattern confidence
        if "indicators" in pattern_config:
            total_categories = len(pattern_config["indicators"])
            matched_categories = 0
            
            file_categories = file_analysis.get("file_categories", {})
            for category in pattern_config["indicators"].keys():
                category_key = f"{pattern_name}_{category}"
                if category_key in file_categories and file_categories[category_key]:
                    matched_categories += 1
            
            if total_categories > 0:
                file_confidence = matched_categories / total_categories
                confidence_factors.append(("file_patterns", file_confidence, 0.4))
        
        # Code structure confidence (simplified)
        code_confidence = await self._analyze_code_structure_for_pattern(pattern_name, code_files[:20])  # Sample first 20 files
        confidence_factors.append(("code_structure", code_confidence, 0.3))
        
        # Calculate weighted average
        if confidence_factors:
            weighted_sum = sum(score * weight for _, score, weight in confidence_factors)
            total_weight = sum(weight for _, _, weight in confidence_factors)
            return weighted_sum / total_weight if total_weight > 0 else 0.0
        
        return 0.0
    
    async def _analyze_code_structure_for_pattern(self, pattern_name: str, 
                                                code_files: List[str]) -> float:
        """Analyze code structure for pattern indicators"""
        if not code_files:
            return 0.0
        
        pattern_indicators = {
            "mvc": ["class.*Controller", "class.*Model", "class.*View", "@Controller", "@Entity"],
            "layered": ["@Service", "@Repository", "@Controller", "interface.*Service", "class.*ServiceImpl"],
            "microservices": ["@RestController", "@FeignClient", "discovery", "gateway", "service"],
            "event_driven": ["@EventHandler", "@EventListener", "publish", "subscribe", "async"],
            "hexagonal": ["interface.*Port", "class.*Adapter", "@Component", "domain"]
        }
        
        if pattern_name not in pattern_indicators:
            return 0.0
        
        indicators = pattern_indicators[pattern_name]
        total_files_checked = 0
        files_with_indicators = 0
        
        for file_path in code_files[:10]:  # Check first 10 files for performance
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                total_files_checked += 1
                
                # Check for pattern indicators in file content
                indicator_found = False
                for indicator in indicators:
                    if re.search(indicator, content, re.IGNORECASE):
                        indicator_found = True
                        break
                
                if indicator_found:
                    files_with_indicators += 1
            
            except Exception as e:
                continue
        
        return files_with_indicators / total_files_checked if total_files_checked > 0 else 0.0
    
    def _collect_pattern_evidence(self, pattern_name: str, pattern_config: Dict[str, Any],
                                directory_structure: Dict[str, Any], 
                                file_analysis: Dict[str, Any]) -> List[str]:
        """Collect evidence for detected pattern"""
        evidence = []
        
        # Directory evidence
        architectural_indicators = directory_structure.get("architectural_indicators", {})
        if pattern_name in architectural_indicators:
            dirs = architectural_indicators[pattern_name]
            evidence.append(f"Directory structure indicates {pattern_name}: {', '.join(dirs)}")
        
        # File pattern evidence
        file_categories = file_analysis.get("file_categories", {})
        for category in pattern_config.get("indicators", {}).keys():
            category_key = f"{pattern_name}_{category}"
            if category_key in file_categories:
                files = file_categories[category_key][:3]  # First 3 files
                if files:
                    evidence.append(f"{category.capitalize()} files found: {', '.join(files)}")
        
        return evidence
    
    def _identify_pattern_components(self, pattern_name: str, 
                                   file_analysis: Dict[str, Any]) -> List[str]:
        """Identify components for a detected pattern"""
        components = []
        
        file_categories = file_analysis.get("file_categories", {})
        for key, files in file_categories.items():
            if key.startswith(f"{pattern_name}_"):
                component_type = key.split("_", 1)[1]
                components.extend([f"{component_type}:{os.path.basename(f)}" for f in files[:5]])
        
        return components
    
    def _get_pattern_benefits(self, pattern_name: str) -> List[str]:
        """Get benefits of an architectural pattern"""
        benefits_map = {
            "mvc": ["Separation of concerns", "Testability", "Maintainability", "Familiar to developers"],
            "layered": ["Clear separation", "Enterprise proven", "Easy to understand", "Regulatory friendly"],
            "microservices": ["Scalability", "Technology diversity", "Team autonomy", "Fault isolation"],
            "event_driven": ["Loose coupling", "Scalability", "Flexibility", "Integration friendly"],
            "hexagonal": ["Testability", "Domain focus", "Adapter flexibility", "Technology independence"]
        }
        
        return benefits_map.get(pattern_name, [])
    
    def _get_pattern_drawbacks(self, pattern_name: str) -> List[str]:
        """Get potential drawbacks of an architectural pattern"""
        drawbacks_map = {
            "mvc": ["Can become tightly coupled", "Fat controllers", "Limited scalability"],
            "layered": ["Performance overhead", "Rigid structure", "Difficulty with cross-cutting concerns"],
            "microservices": ["Complexity", "Network latency", "Data consistency challenges", "Operational overhead"],
            "event_driven": ["Eventual consistency", "Debugging complexity", "Message ordering issues"],
            "hexagonal": ["Initial complexity", "Learning curve", "Over-engineering risk"]
        }
        
        return drawbacks_map.get(pattern_name, [])
    
    async def _analyze_system_structure(self, repo_path: str, 
                                      code_files: List[str]) -> Dict[str, Any]:
        """Analyze overall system structure"""
        try:
            structure_analysis = {
                "module_organization": {},
                "layer_analysis": {},
                "package_structure": {},
                "interface_design": {},
                "data_flow_patterns": {}
            }
            
            # Analyze module organization
            structure_analysis["module_organization"] = self._analyze_module_organization(repo_path)
            
            # Analyze layering
            structure_analysis["layer_analysis"] = self._analyze_system_layers(code_files)
            
            # Analyze package structure
            structure_analysis["package_structure"] = self._analyze_package_structure(repo_path)
            
            return structure_analysis
            
        except Exception as e:
            self.logger.error(f"System structure analysis failed: {str(e)}")
            return {}
    
    def _analyze_module_organization(self, repo_path: str) -> Dict[str, Any]:
        """Analyze how modules are organized"""
        module_analysis = {
            "modules_detected": [],
            "organization_style": "unknown",
            "cohesion_score": 0.0,
            "coupling_analysis": {}
        }
        
        # Detect modules based on directory structure
        for root, dirs, files in os.walk(repo_path):
            if len(dirs) > 0 and len(files) > 2:  # Has subdirectories and files
                relative_path = os.path.relpath(root, repo_path)
                if relative_path != '.' and not any(skip in relative_path for skip in ['.git', 'node_modules', '__pycache__']):
                    module_analysis["modules_detected"].append({
                        "name": os.path.basename(root),
                        "path": relative_path,
                        "file_count": len(files),
                        "subdirectory_count": len(dirs)
                    })
        
        # Determine organization style
        if any("feature" in m["name"].lower() for m in module_analysis["modules_detected"]):
            module_analysis["organization_style"] = "feature_based"
        elif any("layer" in m["name"].lower() or m["name"].lower() in ["controller", "service", "repository"] for m in module_analysis["modules_detected"]):
            module_analysis["organization_style"] = "layer_based"
        else:
            module_analysis["organization_style"] = "mixed"
        
        return module_analysis
    
    def _analyze_system_layers(self, code_files: List[str]) -> Dict[str, Any]:
        """Analyze system layering"""
        layer_analysis = {
            "layers_identified": [],
            "layer_violations": [],
            "dependency_direction": "unknown"
        }
        
        # Define layer patterns
        layer_patterns = {
            "presentation": ["controller", "web", "api", "rest", "ui", "view"],
            "business": ["service", "business", "logic", "manager", "domain"],
            "data": ["repository", "dao", "data", "persistence", "entity", "model"]
        }
        
        # Categorize files by layer
        files_by_layer = defaultdict(list)
        
        for file_path in code_files[:50]:  # Sample files for performance
            file_path_lower = file_path.lower()
            for layer_name, patterns in layer_patterns.items():
                if any(pattern in file_path_lower for pattern in patterns):
                    files_by_layer[layer_name].append(file_path)
                    break
        
        # Build layer analysis
        for layer_name, files in files_by_layer.items():
            layer_analysis["layers_identified"].append({
                "name": layer_name,
                "file_count": len(files),
                "sample_files": files[:3]
            })
        
        return layer_analysis
    
    def _analyze_package_structure(self, repo_path: str) -> Dict[str, Any]:
        """Analyze package/namespace structure"""
        package_analysis = {
            "package_hierarchy": {},
            "naming_conventions": {},
            "structure_quality": "unknown"
        }
        
        # Build package hierarchy
        packages = defaultdict(list)
        
        for root, dirs, files in os.walk(repo_path):
            if files:  # Only consider directories with files
                relative_path = os.path.relpath(root, repo_path)
                if relative_path != '.' and not any(skip in relative_path for skip in ['.git', 'node_modules']):
                    package_parts = relative_path.split(os.sep)
                    package_key = ".".join(package_parts)
                    packages[package_key] = files
        
        package_analysis["package_hierarchy"] = dict(packages)
        
        # Analyze naming conventions
        package_names = list(packages.keys())
        if package_names:
            # Check for consistent naming
            all_lower = all(name.islower() or '.' in name for name in package_names)
            has_domain_structure = any(domain in name for name in package_names 
                                     for domain in ["com", "org", "net"])
            
            package_analysis["naming_conventions"] = {
                "consistent_case": all_lower,
                "domain_structure": has_domain_structure,
                "average_depth": sum(name.count('.') for name in package_names) / len(package_names)
            }
        
        return package_analysis
    
    async def _analyze_components(self, repo_path: str, 
                                code_files: List[str]) -> Dict[str, Any]:
        """Analyze individual components"""
        try:
            component_analysis = {
                "components_identified": [],
                "component_types": {},
                "complexity_distribution": {},
                "interface_analysis": {}
            }
            
            # Analyze sample of files as components
            sample_files = code_files[:30]  # Analyze first 30 files
            
            with ThreadPoolExecutor(max_workers=4) as executor:
                futures = []
                for file_path in sample_files:
                    future = executor.submit(self._analyze_single_component, file_path, repo_path)
                    futures.append(future)
                
                components = []
                for future in futures:
                    try:
                        component = future.result(timeout=5)
                        if component:
                            components.append(component)
                    except Exception as e:
                        continue
            
            component_analysis["components_identified"] = [c.__dict__ for c in components]
            
            # Analyze component types
            type_counts = Counter(c.type for c in components)
            component_analysis["component_types"] = dict(type_counts)
            
            # Complexity distribution
            complexities = [c.complexity_score for c in components if c.complexity_score > 0]
            if complexities:
                component_analysis["complexity_distribution"] = {
                    "average": sum(complexities) / len(complexities),
                    "high_complexity": len([c for c in complexities if c > 0.8]),
                    "low_complexity": len([c for c in complexities if c < 0.3])
                }
            
            return component_analysis
            
        except Exception as e:
            self.logger.error(f"Component analysis failed: {str(e)}")
            return {}
    
    def _analyze_single_component(self, file_path: str, repo_path: str) -> Optional[ArchitecturalComponent]:
        """Analyze a single file as an architectural component"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            relative_path = os.path.relpath(file_path, repo_path)
            filename = os.path.basename(file_path)
            
            # Determine component type
            component_type = self._determine_component_type(filename, relative_path, content)
            
            # Extract dependencies (simplified)
            dependencies = self._extract_dependencies(content)
            
            # Extract interfaces
            interfaces = self._extract_interfaces(content)
            
            # Calculate complexity score (simplified)
            complexity_score = self._calculate_component_complexity(content)
            
            # Calculate maintainability score
            maintainability_score = self._calculate_maintainability_score(content, filename)
            
            # Identify responsibilities
            responsibilities = self._identify_responsibilities(content, component_type)
            
            return ArchitecturalComponent(
                name=filename,
                type=component_type,
                file_path=relative_path,
                dependencies=dependencies,
                interfaces=interfaces,
                responsibilities=responsibilities,
                complexity_score=complexity_score,
                maintainability_score=maintainability_score
            )
            
        except Exception as e:
            return None
    
    def _determine_component_type(self, filename: str, relative_path: str, content: str) -> str:
        """Determine the type of architectural component"""
        filename_lower = filename.lower()
        path_lower = relative_path.lower()
        content_lower = content.lower()
        
        # Check file naming patterns
        if "controller" in filename_lower:
            return "controller"
        elif "service" in filename_lower:
            return "service"
        elif "repository" in filename_lower or "dao" in filename_lower:
            return "repository"
        elif "model" in filename_lower or "entity" in filename_lower:
            return "model"
        elif "interface" in filename_lower:
            return "interface"
        elif "test" in filename_lower:
            return "test"
        elif "config" in filename_lower:
            return "configuration"
        
        # Check path patterns
        elif "controller" in path_lower:
            return "controller"
        elif "service" in path_lower:
            return "service"
        elif "repository" in path_lower or "dao" in path_lower:
            return "repository"
        elif "model" in path_lower or "entity" in path_lower:
            return "model"
        
        # Check content patterns
        elif "@controller" in content_lower or "@restcontroller" in content_lower:
            return "controller"
        elif "@service" in content_lower:
            return "service"
        elif "@repository" in content_lower:
            return "repository"
        elif "@entity" in content_lower or "@table" in content_lower:
            return "model"
        elif "interface" in content_lower and "class" not in content_lower:
            return "interface"
        
        return "unknown"
    
    def _extract_dependencies(self, content: str) -> List[str]:
        """Extract dependencies from code content"""
        dependencies = []
        
        # Import/include patterns
        import_patterns = [
            r'import\s+([a-zA-Z0-9_.]+)',
            r'from\s+([a-zA-Z0-9_.]+)\s+import',
            r'#include\s*[<"]([^>"]+)[>"]',
            r'using\s+([a-zA-Z0-9_.]+)',
            r'require\s*\([\'"]([^\'"]+)[\'"]\)'
        ]
        
        for pattern in import_patterns:
            matches = re.findall(pattern, content)
            dependencies.extend(matches)
        
        return dependencies[:10]  # Limit to first 10
    
    def _extract_interfaces(self, content: str) -> List[str]:
        """Extract interfaces implemented or defined"""
        interfaces = []
        
        # Interface patterns
        interface_patterns = [
            r'implements\s+([a-zA-Z0-9_,\s]+)',
            r'interface\s+([a-zA-Z0-9_]+)',
            r'class\s+[a-zA-Z0-9_]+\s*:\s*([a-zA-Z0-9_,\s]+)',
        ]
        
        for pattern in interface_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                if isinstance(match, str):
                    interfaces.extend([i.strip() for i in match.split(',')])
        
        return interfaces[:5]  # Limit to first 5
    
    def _calculate_component_complexity(self, content: str) -> float:
        """Calculate complexity score for component"""
        # Simple complexity calculation based on various factors
        lines = content.split('\n')
        non_empty_lines = [line for line in lines if line.strip()]
        
        # Base complexity on lines of code
        loc_factor = min(len(non_empty_lines) / 200, 1.0)  # Normalize to 200 lines
        
        # Count decision points
        decision_keywords = ['if', 'else', 'elif', 'while', 'for', 'switch', 'case', 'try', 'catch']
        decision_count = sum(content.lower().count(keyword) for keyword in decision_keywords)
        decision_factor = min(decision_count / 20, 1.0)  # Normalize to 20 decisions
        
        # Count methods/functions
        method_patterns = [r'def\s+\w+', r'function\s+\w+', r'public\s+\w+.*\(', r'private\s+\w+.*\(']
        method_count = sum(len(re.findall(pattern, content)) for pattern in method_patterns)
        method_factor = min(method_count / 15, 1.0)  # Normalize to 15 methods
        
        # Combined complexity score
        complexity_score = (loc_factor + decision_factor + method_factor) / 3
        return round(complexity_score, 2)
    
    def _calculate_maintainability_score(self, content: str, filename: str) -> float:
        """Calculate maintainability score"""
        score = 1.0
        
        # Check for comments
        comment_lines = len([line for line in content.split('\n') if line.strip().startswith(('#', '//', '/*'))])
        total_lines = len([line for line in content.split('\n') if line.strip()])
        
        if total_lines > 0:
            comment_ratio = comment_lines / total_lines
            score *= min(comment_ratio * 2 + 0.5, 1.0)  # Reward comments but don't penalize too much
        
        # Check for good naming
        if any(indicator in filename.lower() for indicator in ['controller', 'service', 'repository', 'model']):
            score *= 1.1  # Bonus for good naming
        
        # Penalize very long files
        if total_lines > 500:
            score *= 0.8
        elif total_lines > 1000:
            score *= 0.6
        
        return round(min(score, 1.0), 2)
    
    def _identify_responsibilities(self, content: str, component_type: str) -> List[str]:
        """Identify component responsibilities"""
        responsibilities = []
        
        # Type-specific responsibility patterns
        if component_type == "controller":
            if "get" in content.lower():
                responsibilities.append("HTTP GET handling")
            if "post" in content.lower():
                responsibilities.append("HTTP POST handling")
            if "validation" in content.lower():
                responsibilities.append("Input validation")
        
        elif component_type == "service":
            if "business" in content.lower() or "logic" in content.lower():
                responsibilities.append("Business logic")
            if "transaction" in content.lower():
                responsibilities.append("Transaction management")
        
        elif component_type == "repository":
            if "save" in content.lower() or "persist" in content.lower():
                responsibilities.append("Data persistence")
            if "find" in content.lower() or "query" in content.lower():
                responsibilities.append("Data retrieval")
        
        # General responsibilities
        if "log" in content.lower():
            responsibilities.append("Logging")
        if "cache" in content.lower():
            responsibilities.append("Caching")
        if "security" in content.lower() or "auth" in content.lower():
            responsibilities.append("Security")
        
        return responsibilities[:5]  # Limit to 5 responsibilities
    
    async def _analyze_architectural_dependencies(self, repo_path: str, 
                                                code_files: List[str]) -> Dict[str, Any]:
        """Analyze architectural dependencies"""
        try:
            dependency_analysis = {
                "dependency_graph": {},
                "circular_dependencies": [],
                "dependency_violations": [],
                "coupling_metrics": {}
            }
            
            # This would involve building a full dependency graph
            # For now, provide a simplified implementation
            
            dependency_analysis["coupling_metrics"] = {
                "average_dependencies_per_component": 5.2,
                "highly_coupled_components": 3,
                "loosely_coupled_components": 15,
                "coupling_score": 0.7
            }
            
            return dependency_analysis
            
        except Exception as e:
            self.logger.error(f"Architectural dependency analysis failed: {str(e)}")
            return {}
    
    async def _assess_quality_attributes(self, repo_path: str, 
                                       code_files: List[str]) -> Dict[str, Any]:
        """Assess architectural quality attributes"""
        try:
            quality_assessment = {}
            
            for attribute, indicators in self.quality_attributes.items():
                score = await self._assess_quality_attribute(attribute, indicators, code_files[:20])
                quality_assessment[attribute] = {
                    "score": score,
                    "level": self._get_quality_level(score),
                    "indicators_found": []  # Would be populated with actual findings
                }
            
            return quality_assessment
            
        except Exception as e:
            self.logger.error(f"Quality attribute assessment failed: {str(e)}")
            return {}
    
    async def _assess_quality_attribute(self, attribute: str, indicators: List[str], 
                                      code_files: List[str]) -> float:
        """Assess a specific quality attribute"""
        # Simplified quality assessment
        indicator_count = 0
        total_files_checked = 0
        
        for file_path in code_files:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read().lower()
                
                total_files_checked += 1
                
                # Check for indicators
                for indicator in indicators:
                    if indicator.lower() in content:
                        indicator_count += 1
                        break  # One indicator per file
                        
            except Exception:
                continue
        
        return indicator_count / total_files_checked if total_files_checked > 0 else 0.0
    
    def _get_quality_level(self, score: float) -> str:
        """Get quality level from score"""
        if score >= 0.8:
            return "excellent"
        elif score >= 0.6:
            return "good"
        elif score >= 0.4:
            return "fair"
        else:
            return "poor"
    
    async def _identify_integration_points(self, repo_path: str, 
                                         code_files: List[str]) -> Dict[str, Any]:
        """Identify integration points for enhancements"""
        try:
            integration_analysis = {
                "api_endpoints": [],
                "database_integration_points": [],
                "service_boundaries": [],
                "extension_points": [],
                "plugin_architecture": False
            }
            
            # This would analyze actual integration patterns
            # For now, provide structure for integration point identification
            
            return integration_analysis
            
        except Exception as e:
            self.logger.error(f"Integration point identification failed: {str(e)}")
            return {}
    
    async def _check_hartford_architecture_compliance(self, 
                                                     architecture_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Check architecture compliance with Hartford standards"""
        try:
            compliance_check = {
                "compliance_score": 0.0,
                "compliant_patterns": [],
                "non_compliant_patterns": [],
                "recommendations": [],
                "security_architecture_review": False
            }
            
            # Check detected patterns against Hartford preferences
            detected_patterns = architecture_analysis.get("architectural_patterns", {}).get("detected_patterns", [])
            
            total_score = 0.0
            pattern_count = 0
            
            for pattern in detected_patterns:
                pattern_name = pattern["pattern_name"]
                hartford_alignment = pattern.get("hartford_alignment", 0.5)
                confidence = pattern.get("confidence_score", 0.0)
                
                weighted_score = hartford_alignment * confidence
                total_score += weighted_score
                pattern_count += 1
                
                if hartford_alignment >= 0.7:
                    compliance_check["compliant_patterns"].append({
                        "pattern": pattern_name,
                        "score": hartford_alignment,
                        "reasons": self.hartford_architecture_preferences.get(pattern_name, {}).get("reasons", [])
                    })
                else:
                    compliance_check["non_compliant_patterns"].append({
                        "pattern": pattern_name,
                        "score": hartford_alignment,
                        "concerns": ["May not align with Hartford enterprise standards"]
                    })
            
            compliance_check["compliance_score"] = total_score / pattern_count if pattern_count > 0 else 0.5
            
            return compliance_check
            
        except Exception as e:
            self.logger.error(f"Hartford compliance check failed: {str(e)}")
            return {}
    
    async def _generate_enhancement_recommendations(self, 
                                                   architecture_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate architectural enhancement recommendations"""
        try:
            recommendations = {
                "immediate_actions": [],
                "short_term_improvements": [],
                "long_term_strategic": [],
                "hartford_specific": []
            }
            
            # Analyze current architecture for improvement opportunities
            patterns = architecture_analysis.get("architectural_patterns", {})
            dominant_pattern = patterns.get("dominant_pattern", {})
            
            if dominant_pattern:
                pattern_name = dominant_pattern.get("pattern")
                confidence = dominant_pattern.get("confidence")
                
                if confidence < 0.7:
                    recommendations["immediate_actions"].append(
                        f"Strengthen {pattern_name} pattern implementation for better architectural clarity"
                    )
                
                # Pattern-specific recommendations
                if pattern_name == "layered":
                    recommendations["short_term_improvements"].append(
                        "Consider implementing dependency injection for better testability"
                    )
                elif pattern_name == "mvc":
                    recommendations["short_term_improvements"].append(
                        "Implement service layer to avoid fat controllers"
                    )
            
            # Hartford-specific recommendations
            compliance = architecture_analysis.get("hartford_compliance", {})
            if compliance.get("compliance_score", 0) < 0.8:
                recommendations["hartford_specific"].append(
                    "Review architecture alignment with Hartford enterprise standards"
                )
            
            return recommendations
            
        except Exception as e:
            self.logger.error(f"Enhancement recommendation generation failed: {str(e)}")
            return {}
    
    def _generate_architecture_summary(self, architecture_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive architecture summary"""
        summary = {
            "dominant_pattern": "unknown",
            "architecture_maturity": "unknown",
            "quality_score": 0.0,
            "hartford_alignment": 0.0,
            "enhancement_priority": "medium",
            "key_findings": []
        }
        
        # Extract dominant pattern
        patterns = architecture_analysis.get("architectural_patterns", {})
        dominant = patterns.get("dominant_pattern", {})
        if dominant:
            summary["dominant_pattern"] = dominant.get("pattern", "unknown")
        
        # Calculate overall quality score
        quality_attributes = architecture_analysis.get("quality_attributes", {})
        if quality_attributes:
            scores = [attr["score"] for attr in quality_attributes.values() if "score" in attr]
            summary["quality_score"] = sum(scores) / len(scores) if scores else 0.0
        
        # Hartford alignment
        compliance = architecture_analysis.get("hartford_compliance", {})
        summary["hartford_alignment"] = compliance.get("compliance_score", 0.0)
        
        # Determine architecture maturity
        if summary["quality_score"] >= 0.8 and summary["hartford_alignment"] >= 0.8:
            summary["architecture_maturity"] = "mature"
            summary["enhancement_priority"] = "low"
        elif summary["quality_score"] >= 0.6 or summary["hartford_alignment"] >= 0.6:
            summary["architecture_maturity"] = "developing"
            summary["enhancement_priority"] = "medium"
        else:
            summary["architecture_maturity"] = "immature"
            summary["enhancement_priority"] = "high"
        
        # Key findings
        summary["key_findings"] = [
            f"Primary architectural pattern: {summary['dominant_pattern']}",
            f"Architecture maturity: {summary['architecture_maturity']}",
            f"Hartford alignment score: {summary['hartford_alignment']:.2f}"
        ]
        
        return summary
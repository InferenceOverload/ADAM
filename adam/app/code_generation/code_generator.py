"""
ADAM Code Generator
Core code generation engine with Hartford Insurance enterprise standards
"""

import asyncio
import json
import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import re
from pathlib import Path

from google.cloud import secretmanager
from google.cloud import storage
from google.cloud import vertexai
from vertexai.generative_models import GenerativeModel

logger = logging.getLogger(__name__)

class GenerationStrategy(Enum):
    """Code generation strategies"""
    TEMPLATE_BASED = "template_based"
    AI_POWERED = "ai_powered"
    HYBRID = "hybrid"
    PATTERN_BASED = "pattern_based"

class CodeComplexity(Enum):
    """Code complexity levels"""
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"
    ENTERPRISE = "enterprise"

@dataclass
class GenerationRequest:
    """Code generation request structure"""
    story_id: str
    requirements: Dict[str, Any]
    language: str
    framework: Optional[str] = None
    target_repo: Optional[str] = None
    integration_points: List[Dict[str, Any]] = field(default_factory=list)
    hartford_standards: bool = True
    include_tests: bool = True
    include_documentation: bool = True
    security_level: str = "internal"
    compliance_requirements: List[str] = field(default_factory=list)

@dataclass
class GeneratedCode:
    """Generated code result structure"""
    file_path: str
    content: str
    language: str
    complexity: CodeComplexity
    quality_score: float
    tests: Optional[str] = None
    documentation: Optional[str] = None
    dependencies: List[str] = field(default_factory=list)
    security_notes: List[str] = field(default_factory=list)

class ADAMCodeGenerator:
    """
    ADAM's intelligent code generation engine
    Generates production-ready code following Hartford standards
    """
    
    def __init__(self, mode: str = "development"):
        """
        Initialize ADAM Code Generator
        
        Args:
            mode: Configuration mode (development, staging, production)
        """
        self.mode = mode
        self.config = self._load_config(mode)
        self.vertex_model = None
        self.templates = {}
        self.patterns = {}
        self.generation_history = []
        self._initialize()
    
    def _load_config(self, mode: str) -> Dict[str, Any]:
        """Load configuration for specified mode"""
        return {
            "mode": mode,
            "vertex_ai": {
                "project": "hartford-adam-dev" if mode == "development" else "hartford-adam-prod",
                "location": "us-central1",
                "model": "gemini-1.5-pro-latest"
            },
            "generation": {
                "max_tokens": 8192,
                "temperature": 0.3,
                "top_p": 0.95,
                "timeout": 300
            },
            "quality": {
                "min_score": 0.8,
                "security_check": True,
                "compliance_check": True,
                "performance_check": True
            },
            "hartford": {
                "coding_standards": True,
                "security_patterns": True,
                "compliance_patterns": True,
                "architecture_patterns": True
            }
        }
    
    def _initialize(self):
        """Initialize generator components"""
        try:
            # Initialize Vertex AI for AI-powered generation
            if self.config["vertex_ai"]["project"]:
                vertexai.init(
                    project=self.config["vertex_ai"]["project"],
                    location=self.config["vertex_ai"]["location"]
                )
                self.vertex_model = GenerativeModel(
                    self.config["vertex_ai"]["model"]
                )
            
            # Load Hartford templates and patterns
            self._load_templates()
            self._load_patterns()
            
            logger.info(f"ADAM Code Generator initialized in {self.mode} mode")
            
        except Exception as e:
            logger.error(f"Failed to initialize Code Generator: {str(e)}")
            raise
    
    def _load_templates(self):
        """Load Hartford-approved code templates"""
        self.templates = {
            "java": {
                "controller": self._get_java_controller_template(),
                "service": self._get_java_service_template(),
                "repository": self._get_java_repository_template(),
                "entity": self._get_java_entity_template(),
                "test": self._get_java_test_template()
            },
            "python": {
                "api": self._get_python_api_template(),
                "service": self._get_python_service_template(),
                "model": self._get_python_model_template(),
                "test": self._get_python_test_template()
            },
            "javascript": {
                "component": self._get_js_component_template(),
                "service": self._get_js_service_template(),
                "test": self._get_js_test_template()
            }
        }
    
    def _load_patterns(self):
        """Load Hartford architecture patterns"""
        self.patterns = {
            "microservices": {
                "api_gateway": self._get_api_gateway_pattern(),
                "service_mesh": self._get_service_mesh_pattern(),
                "event_driven": self._get_event_driven_pattern()
            },
            "security": {
                "authentication": self._get_auth_pattern(),
                "authorization": self._get_authz_pattern(),
                "encryption": self._get_encryption_pattern()
            },
            "compliance": {
                "audit_logging": self._get_audit_pattern(),
                "data_privacy": self._get_privacy_pattern(),
                "retention": self._get_retention_pattern()
            }
        }
    
    async def generate_code(
        self,
        request: GenerationRequest
    ) -> Dict[str, Any]:
        """
        Generate production-ready code based on requirements
        
        Args:
            request: Code generation request
        
        Returns:
            Dictionary containing generated code and metadata
        """
        try:
            logger.info(f"Generating code for story {request.story_id}")
            
            # Analyze requirements
            analysis = await self._analyze_requirements(request)
            
            # Select generation strategy
            strategy = self._select_strategy(analysis)
            
            # Generate code based on strategy
            if strategy == GenerationStrategy.TEMPLATE_BASED:
                generated = await self._generate_template_based(request, analysis)
            elif strategy == GenerationStrategy.AI_POWERED:
                generated = await self._generate_ai_powered(request, analysis)
            elif strategy == GenerationStrategy.HYBRID:
                generated = await self._generate_hybrid(request, analysis)
            else:
                generated = await self._generate_pattern_based(request, analysis)
            
            # Apply Hartford standards
            if request.hartford_standards:
                generated = await self._apply_hartford_standards(generated, request)
            
            # Generate tests if requested
            if request.include_tests:
                tests = await self._generate_tests(generated, request)
                generated["tests"] = tests
            
            # Generate documentation if requested
            if request.include_documentation:
                docs = await self._generate_documentation(generated, request)
                generated["documentation"] = docs
            
            # Quality check
            quality_results = await self._check_quality(generated, request)
            generated["quality"] = quality_results
            
            # Security check
            security_results = await self._check_security(generated, request)
            generated["security"] = security_results
            
            # Save generation history
            self._save_generation_history(request, generated)
            
            return {
                "status": "success",
                "story_id": request.story_id,
                "generated_files": generated["files"],
                "tests": generated.get("tests", []),
                "documentation": generated.get("documentation", {}),
                "quality_score": quality_results["score"],
                "security_status": security_results["status"],
                "dependencies": generated.get("dependencies", []),
                "integration_instructions": generated.get("integration_instructions", ""),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Code generation failed: {str(e)}")
            return {
                "status": "failed",
                "story_id": request.story_id,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def _analyze_requirements(
        self,
        request: GenerationRequest
    ) -> Dict[str, Any]:
        """Analyze requirements to determine generation approach"""
        analysis = {
            "complexity": self._assess_complexity(request.requirements),
            "patterns_needed": self._identify_patterns(request.requirements),
            "components_needed": self._identify_components(request.requirements),
            "integration_complexity": len(request.integration_points),
            "compliance_level": self._assess_compliance(request.compliance_requirements),
            "estimated_loc": self._estimate_lines_of_code(request.requirements)
        }
        
        logger.info(f"Requirements analysis complete: {analysis['complexity']}")
        return analysis
    
    def _select_strategy(self, analysis: Dict[str, Any]) -> GenerationStrategy:
        """Select optimal generation strategy based on analysis"""
        if analysis["complexity"] == CodeComplexity.SIMPLE:
            return GenerationStrategy.TEMPLATE_BASED
        elif analysis["complexity"] == CodeComplexity.ENTERPRISE:
            return GenerationStrategy.HYBRID
        elif len(analysis["patterns_needed"]) > 3:
            return GenerationStrategy.PATTERN_BASED
        else:
            return GenerationStrategy.AI_POWERED
    
    async def _generate_template_based(
        self,
        request: GenerationRequest,
        analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate code using templates"""
        generated_files = []
        
        for component in analysis["components_needed"]:
            template = self.templates.get(request.language, {}).get(component)
            if template:
                code = self._fill_template(template, request.requirements)
                generated_files.append(GeneratedCode(
                    file_path=f"{component}.{self._get_extension(request.language)}",
                    content=code,
                    language=request.language,
                    complexity=analysis["complexity"],
                    quality_score=0.9
                ))
        
        return {
            "files": generated_files,
            "strategy": "template_based",
            "dependencies": self._extract_dependencies(generated_files)
        }
    
    async def _generate_ai_powered(
        self,
        request: GenerationRequest,
        analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate code using AI model"""
        if not self.vertex_model:
            return await self._generate_template_based(request, analysis)
        
        generated_files = []
        
        # Prepare prompt with Hartford context
        prompt = self._build_ai_prompt(request, analysis)
        
        # Generate code with AI
        response = await self._call_vertex_ai(prompt)
        
        # Parse and structure generated code
        parsed_code = self._parse_ai_response(response, request.language)
        
        for file_data in parsed_code:
            generated_files.append(GeneratedCode(
                file_path=file_data["path"],
                content=file_data["content"],
                language=request.language,
                complexity=analysis["complexity"],
                quality_score=0.85
            ))
        
        return {
            "files": generated_files,
            "strategy": "ai_powered",
            "dependencies": self._extract_dependencies(generated_files)
        }
    
    async def _generate_hybrid(
        self,
        request: GenerationRequest,
        analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate code using hybrid approach (templates + AI)"""
        # Start with templates
        template_result = await self._generate_template_based(request, analysis)
        
        # Enhance with AI
        if self.vertex_model:
            enhanced_files = []
            for file in template_result["files"]:
                enhanced_content = await self._enhance_with_ai(
                    file.content,
                    request.requirements
                )
                file.content = enhanced_content
                enhanced_files.append(file)
            
            template_result["files"] = enhanced_files
            template_result["strategy"] = "hybrid"
        
        return template_result
    
    async def _generate_pattern_based(
        self,
        request: GenerationRequest,
        analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate code using architectural patterns"""
        generated_files = []
        
        for pattern_name in analysis["patterns_needed"]:
            pattern = self._get_pattern(pattern_name)
            if pattern:
                code = self._apply_pattern(pattern, request.requirements)
                generated_files.append(GeneratedCode(
                    file_path=f"{pattern_name}.{self._get_extension(request.language)}",
                    content=code,
                    language=request.language,
                    complexity=analysis["complexity"],
                    quality_score=0.88
                ))
        
        return {
            "files": generated_files,
            "strategy": "pattern_based",
            "dependencies": self._extract_dependencies(generated_files)
        }
    
    async def _apply_hartford_standards(
        self,
        generated: Dict[str, Any],
        request: GenerationRequest
    ) -> Dict[str, Any]:
        """Apply Hartford Insurance coding standards"""
        for file in generated["files"]:
            # Add Hartford headers
            file.content = self._add_hartford_header(file.content, request)
            
            # Apply security patterns
            file.content = self._apply_security_patterns(file.content, request)
            
            # Apply compliance patterns
            file.content = self._apply_compliance_patterns(file.content, request)
            
            # Add Hartford logging
            file.content = self._add_hartford_logging(file.content, request)
        
        return generated
    
    async def _generate_tests(
        self,
        generated: Dict[str, Any],
        request: GenerationRequest
    ) -> List[Dict[str, Any]]:
        """Generate comprehensive tests for generated code"""
        tests = []
        
        for file in generated["files"]:
            test_content = self._create_test_for_file(file, request)
            tests.append({
                "file_path": f"test_{file.file_path}",
                "content": test_content,
                "type": "unit",
                "coverage_target": 0.8
            })
        
        # Add integration tests if needed
        if len(request.integration_points) > 0:
            integration_test = self._create_integration_test(generated, request)
            tests.append({
                "file_path": "test_integration.py",
                "content": integration_test,
                "type": "integration",
                "coverage_target": 0.7
            })
        
        return tests
    
    async def _generate_documentation(
        self,
        generated: Dict[str, Any],
        request: GenerationRequest
    ) -> Dict[str, Any]:
        """Generate comprehensive documentation"""
        return {
            "readme": self._generate_readme(generated, request),
            "api_docs": self._generate_api_docs(generated, request),
            "architecture": self._generate_architecture_docs(generated, request),
            "deployment": self._generate_deployment_docs(generated, request),
            "hartford_compliance": self._generate_compliance_docs(request)
        }
    
    async def _check_quality(
        self,
        generated: Dict[str, Any],
        request: GenerationRequest
    ) -> Dict[str, Any]:
        """Check code quality against Hartford standards"""
        quality_checks = {
            "complexity": self._check_complexity(generated),
            "maintainability": self._check_maintainability(generated),
            "readability": self._check_readability(generated),
            "performance": self._check_performance(generated),
            "security": self._check_security_quality(generated),
            "test_coverage": self._estimate_test_coverage(generated)
        }
        
        # Calculate overall score
        score = sum(check["score"] for check in quality_checks.values()) / len(quality_checks)
        
        return {
            "score": score,
            "checks": quality_checks,
            "passed": score >= self.config["quality"]["min_score"],
            "recommendations": self._get_quality_recommendations(quality_checks)
        }
    
    async def _check_security(
        self,
        generated: Dict[str, Any],
        request: GenerationRequest
    ) -> Dict[str, Any]:
        """Security vulnerability check"""
        vulnerabilities = []
        
        for file in generated["files"]:
            # Check for common vulnerabilities
            vulns = self._scan_for_vulnerabilities(file.content)
            if vulns:
                vulnerabilities.extend(vulns)
            
            # Check for Hartford security requirements
            compliance = self._check_hartford_security(file.content, request)
            if not compliance["passed"]:
                vulnerabilities.extend(compliance["issues"])
        
        return {
            "status": "passed" if len(vulnerabilities) == 0 else "failed",
            "vulnerabilities": vulnerabilities,
            "security_score": 1.0 if len(vulnerabilities) == 0 else 0.5,
            "recommendations": self._get_security_recommendations(vulnerabilities)
        }
    
    # Template methods
    def _get_java_controller_template(self) -> str:
        """Java controller template"""
        return """
package com.hartford.{{package_name}};

import org.springframework.web.bind.annotation.*;
import org.springframework.http.ResponseEntity;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;

@RestController
@RequestMapping("/api/v1/{{endpoint}}")
@RequiredArgsConstructor
@Slf4j
public class {{class_name}}Controller {
    
    private final {{class_name}}Service service;
    
    @PostMapping
    public ResponseEntity<{{response_type}}> create(@RequestBody @Valid {{request_type}} request) {
        log.info("Creating {{entity_name}}: {}", request);
        var result = service.create(request);
        return ResponseEntity.ok(result);
    }
    
    @GetMapping("/{id}")
    public ResponseEntity<{{response_type}}> get(@PathVariable String id) {
        log.info("Retrieving {{entity_name}}: {}", id);
        var result = service.get(id);
        return ResponseEntity.ok(result);
    }
}
"""
    
    def _get_java_service_template(self) -> str:
        """Java service template"""
        return """
package com.hartford.{{package_name}};

import org.springframework.stereotype.Service;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;

@Service
@RequiredArgsConstructor
@Slf4j
public class {{class_name}}Service {
    
    private final {{class_name}}Repository repository;
    
    public {{response_type}} create({{request_type}} request) {
        // Hartford business logic implementation
        var entity = mapToEntity(request);
        var saved = repository.save(entity);
        return mapToResponse(saved);
    }
}
"""
    
    def _get_python_api_template(self) -> str:
        """Python API template"""
        return '''
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/{{endpoint}}", tags=["{{tag}}"])

@router.post("/", response_model={{response_model}})
async def create_{{entity}}(request: {{request_model}}, db: Database = Depends(get_db)):
    """Create new {{entity}} - Hartford compliant"""
    logger.info(f"Creating {{entity}}: {request.dict()}")
    return await service.create_{{entity}}(request, db)

@router.get("/{id}", response_model={{response_model}})
async def get_{{entity}}(id: str, db: Database = Depends(get_db)):
    """Get {{entity}} by ID - Hartford compliant"""
    logger.info(f"Retrieving {{entity}}: {id}")
    return await service.get_{{entity}}(id, db)
'''
    
    # Helper methods
    def _assess_complexity(self, requirements: Dict[str, Any]) -> CodeComplexity:
        """Assess code complexity from requirements"""
        # Simple heuristic based on requirements
        if len(requirements.get("functional_requirements", [])) < 3:
            return CodeComplexity.SIMPLE
        elif len(requirements.get("functional_requirements", [])) < 10:
            return CodeComplexity.MODERATE
        elif len(requirements.get("functional_requirements", [])) < 20:
            return CodeComplexity.COMPLEX
        else:
            return CodeComplexity.ENTERPRISE
    
    def _get_extension(self, language: str) -> str:
        """Get file extension for language"""
        extensions = {
            "java": "java",
            "python": "py",
            "javascript": "js",
            "typescript": "ts",
            "go": "go",
            "csharp": "cs"
        }
        return extensions.get(language, "txt")
    
    def _save_generation_history(self, request: GenerationRequest, result: Dict[str, Any]):
        """Save generation history for audit"""
        self.generation_history.append({
            "timestamp": datetime.utcnow().isoformat(),
            "story_id": request.story_id,
            "language": request.language,
            "files_generated": len(result.get("files", [])),
            "quality_score": result.get("quality", {}).get("score", 0)
        })

    # Stub methods for templates and patterns
    def _get_java_repository_template(self) -> str:
        return "// Java repository template"
    
    def _get_java_entity_template(self) -> str:
        return "// Java entity template"
    
    def _get_java_test_template(self) -> str:
        return "// Java test template"
    
    def _get_python_service_template(self) -> str:
        return "# Python service template"
    
    def _get_python_model_template(self) -> str:
        return "# Python model template"
    
    def _get_python_test_template(self) -> str:
        return "# Python test template"
    
    def _get_js_component_template(self) -> str:
        return "// JavaScript component template"
    
    def _get_js_service_template(self) -> str:
        return "// JavaScript service template"
    
    def _get_js_test_template(self) -> str:
        return "// JavaScript test template"
    
    def _get_api_gateway_pattern(self) -> str:
        return "// API Gateway pattern"
    
    def _get_service_mesh_pattern(self) -> str:
        return "// Service mesh pattern"
    
    def _get_event_driven_pattern(self) -> str:
        return "// Event-driven pattern"
    
    def _get_auth_pattern(self) -> str:
        return "// Authentication pattern"
    
    def _get_authz_pattern(self) -> str:
        return "// Authorization pattern"
    
    def _get_encryption_pattern(self) -> str:
        return "// Encryption pattern"
    
    def _get_audit_pattern(self) -> str:
        return "// Audit logging pattern"
    
    def _get_privacy_pattern(self) -> str:
        return "// Data privacy pattern"
    
    def _get_retention_pattern(self) -> str:
        return "// Data retention pattern"
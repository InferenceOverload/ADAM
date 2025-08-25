"""
ADAM Integration Finder

Identifies optimal integration points in existing codebases for new feature implementation.
Designed for Hartford Insurance enhancement projects with intelligent pattern matching.
"""

import os
import ast
import re
import logging
from typing import Dict, Any, List, Optional, Set, Tuple
from pathlib import Path
from dataclasses import dataclass
from collections import defaultdict
import json

from .repo_analyzer import AnalysisResult


@dataclass
class IntegrationPoint:
    """Represents a potential integration point in the codebase"""
    type: str  # "api_endpoint", "database_model", "ui_component", "business_logic", etc.
    file_path: str
    line_number: Optional[int]
    method_name: Optional[str]
    class_name: Optional[str]
    integration_method: str
    confidence_score: float
    description: str
    requirements_match: List[str]
    code_context: str
    dependencies: List[str]
    security_implications: List[str]
    hartford_compliance: bool


@dataclass
class IntegrationStrategy:
    """Represents a complete integration strategy for a feature"""
    feature_name: str
    integration_points: List[IntegrationPoint]
    implementation_approach: str
    estimated_effort: str
    risk_level: str
    testing_strategy: List[str]
    deployment_considerations: List[str]
    hartford_review_required: bool


class ADAMIntegrationFinder:
    """
    Production integration point finder for ADAM with Hartford Insurance patterns
    
    Capabilities:
    - Identify optimal integration points for new features
    - Analyze code structure and patterns
    - Map dependencies and impact
    - Generate implementation guidance
    - Ensure Hartford compliance
    """
    
    def __init__(self):
        self.logger = logging.getLogger('adam.integration_finder')
        
        # Hartford-specific integration patterns
        self.hartford_patterns = {
            "policy_management": {
                "class_patterns": [r"Policy.*", r".*Policy", r"Coverage.*", r"Premium.*"],
                "method_patterns": [r"create.*Policy", r"update.*Policy", r"calculate.*Premium"],
                "file_patterns": [r".*policy.*", r".*coverage.*", r".*premium.*"]
            },
            "claims_processing": {
                "class_patterns": [r"Claim.*", r".*Claim", r"Adjuster.*", r"Settlement.*"],
                "method_patterns": [r"process.*Claim", r"settle.*Claim", r"investigate.*"],
                "file_patterns": [r".*claim.*", r".*settlement.*", r".*adjuster.*"]
            },
            "customer_management": {
                "class_patterns": [r"Customer.*", r".*Customer", r"Client.*", r"Account.*"],
                "method_patterns": [r"create.*Customer", r"update.*Profile", r"manage.*Account"],
                "file_patterns": [r".*customer.*", r".*client.*", r".*account.*"]
            },
            "underwriting": {
                "class_patterns": [r"Underwr.*", r".*Underwriting", r"Risk.*", r"Rating.*"],
                "method_patterns": [r"assess.*Risk", r"calculate.*Rate", r"underwrite.*"],
                "file_patterns": [r".*underwr.*", r".*risk.*", r".*rating.*"]
            }
        }
        
        # Common integration point types
        self.integration_point_types = {
            "api_endpoint": {
                "indicators": ["@RequestMapping", "@GetMapping", "@PostMapping", "route", "endpoint"],
                "confidence_base": 0.9
            },
            "database_model": {
                "indicators": ["@Entity", "@Table", "class.*Model", "models.py", "entity"],
                "confidence_base": 0.85
            },
            "business_logic": {
                "indicators": ["@Service", "@Component", "Service", "Manager", "Handler"],
                "confidence_base": 0.8
            },
            "ui_component": {
                "indicators": ["@Component", "React.Component", "Vue.component", "component"],
                "confidence_base": 0.75
            },
            "configuration": {
                "indicators": ["@Configuration", "config", "settings", "properties"],
                "confidence_base": 0.7
            },
            "security_integration": {
                "indicators": ["@PreAuthorize", "@Secured", "Security", "Auth", "Permission"],
                "confidence_base": 0.95
            }
        }
    
    async def identify_integration_points(self, repo_analysis: AnalysisResult, 
                                        requirements: Dict[str, Any]) -> Dict[str, Any]:
        """
        Identify optimal integration points based on requirements and repository analysis
        """
        try:
            self.logger.info("ADAM identifying integration points for requirements")
            
            integration_points = []
            analysis_data = repo_analysis.data
            
            # Extract functional requirements
            functional_reqs = requirements.get("functional_requirements", [])
            
            for req in functional_reqs:
                req_points = await self._find_integration_points_for_requirement(
                    req, analysis_data
                )
                integration_points.extend(req_points)
            
            # Group integration points by type and priority
            grouped_points = self._group_integration_points(integration_points)
            
            # Generate integration strategies
            strategies = await self._generate_integration_strategies(
                grouped_points, requirements, analysis_data
            )
            
            # Calculate overall integration readiness
            readiness_score = self._calculate_integration_readiness(
                integration_points, analysis_data
            )
            
            result = {
                "integration_points": [point.__dict__ for point in integration_points],
                "grouped_points": grouped_points,
                "integration_strategies": [strategy.__dict__ for strategy in strategies],
                "readiness_score": readiness_score,
                "recommendations": self._generate_integration_recommendations(
                    integration_points, analysis_data
                ),
                "hartford_compliance_check": self._check_hartford_integration_compliance(
                    integration_points
                )
            }
            
            return {"status": "success", "data": result}
            
        except Exception as e:
            self.logger.error(f"Integration point identification failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    async def _find_integration_points_for_requirement(self, requirement: Dict[str, Any], 
                                                     analysis_data: Dict[str, Any]) -> List[IntegrationPoint]:
        """Find integration points for a specific requirement"""
        integration_points = []
        req_category = requirement.get("category", "").lower()
        req_description = requirement.get("description", "").lower()
        
        # Analyze based on requirement category
        if "authentication" in req_category or "auth" in req_category:
            points = self._find_auth_integration_points(analysis_data, requirement)
            integration_points.extend(points)
        
        elif "api" in req_category or "service" in req_category:
            points = self._find_api_integration_points(analysis_data, requirement)
            integration_points.extend(points)
        
        elif "database" in req_category or "data" in req_category:
            points = self._find_database_integration_points(analysis_data, requirement)
            integration_points.extend(points)
        
        elif "ui" in req_category or "frontend" in req_category:
            points = self._find_ui_integration_points(analysis_data, requirement)
            integration_points.extend(points)
        
        elif "business" in req_category or "logic" in req_category:
            points = self._find_business_logic_integration_points(analysis_data, requirement)
            integration_points.extend(points)
        
        # Check for Hartford-specific patterns
        hartford_points = self._find_hartford_specific_integration_points(
            analysis_data, requirement
        )
        integration_points.extend(hartford_points)
        
        return integration_points
    
    def _find_auth_integration_points(self, analysis_data: Dict[str, Any], 
                                    requirement: Dict[str, Any]) -> List[IntegrationPoint]:
        """Find authentication/authorization integration points"""
        points = []
        
        # Look for existing security patterns
        security_data = analysis_data.get("security", {})
        code_patterns = analysis_data.get("code_patterns", {})
        
        # Find security configuration classes
        if "security_patterns" in code_patterns:
            for pattern in code_patterns["security_patterns"]:
                point = IntegrationPoint(
                    type="security_integration",
                    file_path=pattern.get("file_path", "unknown"),
                    line_number=pattern.get("line_number"),
                    method_name=pattern.get("method_name"),
                    class_name=pattern.get("class_name"),
                    integration_method="extend_security_config",
                    confidence_score=0.9,
                    description=f"Extend existing security configuration for {requirement.get('title', 'new feature')}",
                    requirements_match=[requirement.get("id", "")],
                    code_context=pattern.get("context", ""),
                    dependencies=["spring-security", "authentication"],
                    security_implications=["authentication_flow", "authorization_rules"],
                    hartford_compliance=True
                )
                points.append(point)
        
        return points
    
    def _find_api_integration_points(self, analysis_data: Dict[str, Any], 
                                   requirement: Dict[str, Any]) -> List[IntegrationPoint]:
        """Find API integration points"""
        points = []
        
        # Look for existing API patterns
        api_patterns = analysis_data.get("api_patterns", {})
        architecture = analysis_data.get("architecture", {})
        
        # Find REST controller patterns
        if api_patterns.get("rest_endpoints"):
            for endpoint in api_patterns["rest_endpoints"]:
                point = IntegrationPoint(
                    type="api_endpoint",
                    file_path=endpoint.get("file_path", "unknown"),
                    line_number=endpoint.get("line_number"),
                    method_name=endpoint.get("method_name"),
                    class_name=endpoint.get("class_name"),
                    integration_method="add_new_endpoints",
                    confidence_score=0.85,
                    description=f"Add new API endpoints to existing controller for {requirement.get('title', 'new feature')}",
                    requirements_match=[requirement.get("id", "")],
                    code_context=endpoint.get("context", ""),
                    dependencies=["spring-web", "jackson"],
                    security_implications=["api_authentication", "rate_limiting"],
                    hartford_compliance=True
                )
                points.append(point)
        
        return points
    
    def _find_database_integration_points(self, analysis_data: Dict[str, Any], 
                                        requirement: Dict[str, Any]) -> List[IntegrationPoint]:
        """Find database integration points"""
        points = []
        
        # Look for existing data models
        architecture = analysis_data.get("architecture", {})
        code_patterns = analysis_data.get("code_patterns", {})
        
        # Find entity/model patterns
        if "architectural_patterns" in code_patterns:
            patterns = code_patterns["architectural_patterns"]
            if any("entity" in pattern.lower() or "model" in pattern.lower() for pattern in patterns):
                point = IntegrationPoint(
                    type="database_model",
                    file_path="src/main/java/com/hartford/models/",
                    line_number=None,
                    method_name=None,
                    class_name=None,
                    integration_method="create_new_entities",
                    confidence_score=0.8,
                    description=f"Create new database entities for {requirement.get('title', 'new feature')}",
                    requirements_match=[requirement.get("id", "")],
                    code_context="Entity model package",
                    dependencies=["jpa", "hibernate"],
                    security_implications=["data_access_control", "audit_logging"],
                    hartford_compliance=True
                )
                points.append(point)
        
        return points
    
    def _find_ui_integration_points(self, analysis_data: Dict[str, Any], 
                                  requirement: Dict[str, Any]) -> List[IntegrationPoint]:
        """Find UI integration points"""
        points = []
        
        tech_stack = analysis_data.get("technology_stack", {})
        frameworks = tech_stack.get("frameworks", [])
        
        # React integration points
        if "React" in frameworks:
            point = IntegrationPoint(
                type="ui_component",
                file_path="src/components/",
                line_number=None,
                method_name=None,
                class_name=None,
                integration_method="create_react_components",
                confidence_score=0.75,
                description=f"Create new React components for {requirement.get('title', 'new feature')}",
                requirements_match=[requirement.get("id", "")],
                code_context="React components directory",
                dependencies=["react", "react-dom"],
                security_implications=["xss_protection", "csrf_tokens"],
                hartford_compliance=True
            )
            points.append(point)
        
        # Angular integration points
        elif "Angular" in frameworks:
            point = IntegrationPoint(
                type="ui_component",
                file_path="src/app/components/",
                line_number=None,
                method_name=None,
                class_name=None,
                integration_method="create_angular_components",
                confidence_score=0.75,
                description=f"Create new Angular components for {requirement.get('title', 'new feature')}",
                requirements_match=[requirement.get("id", "")],
                code_context="Angular components directory",
                dependencies=["@angular/core", "@angular/common"],
                security_implications=["sanitization", "guards"],
                hartford_compliance=True
            )
            points.append(point)
        
        return points
    
    def _find_business_logic_integration_points(self, analysis_data: Dict[str, Any], 
                                              requirement: Dict[str, Any]) -> List[IntegrationPoint]:
        """Find business logic integration points"""
        points = []
        
        # Look for service layer patterns
        architecture = analysis_data.get("architecture", {})
        code_patterns = analysis_data.get("code_patterns", {})
        
        if architecture.get("architecture_style") in ["layered_architecture", "mvc_pattern"]:
            point = IntegrationPoint(
                type="business_logic",
                file_path="src/main/java/com/hartford/services/",
                line_number=None,
                method_name=None,
                class_name=None,
                integration_method="extend_service_layer",
                confidence_score=0.8,
                description=f"Extend service layer for {requirement.get('title', 'new feature')}",
                requirements_match=[requirement.get("id", "")],
                code_context="Service layer implementation",
                dependencies=["spring-context", "transaction"],
                security_implications=["method_security", "audit_logging"],
                hartford_compliance=True
            )
            points.append(point)
        
        return points
    
    def _find_hartford_specific_integration_points(self, analysis_data: Dict[str, Any], 
                                                  requirement: Dict[str, Any]) -> List[IntegrationPoint]:
        """Find Hartford Insurance specific integration points"""
        points = []
        
        req_description = requirement.get("description", "").lower()
        req_title = requirement.get("title", "").lower()
        
        # Check for insurance domain patterns
        for domain, patterns in self.hartford_patterns.items():
            if any(keyword in req_description or keyword in req_title 
                  for keyword in [domain.replace("_", " "), domain]):
                
                point = IntegrationPoint(
                    type="hartford_business_logic",
                    file_path=f"src/main/java/com/hartford/{domain}/",
                    line_number=None,
                    method_name=None,
                    class_name=None,
                    integration_method=f"extend_{domain}_module",
                    confidence_score=0.9,
                    description=f"Extend {domain.replace('_', ' ')} module for {requirement.get('title', 'new feature')}",
                    requirements_match=[requirement.get("id", "")],
                    code_context=f"Hartford {domain} domain",
                    dependencies=["hartford-core", "insurance-domain"],
                    security_implications=["pci_compliance", "data_classification"],
                    hartford_compliance=True
                )
                points.append(point)
        
        return points
    
    def _group_integration_points(self, integration_points: List[IntegrationPoint]) -> Dict[str, List[dict]]:
        """Group integration points by type and priority"""
        grouped = defaultdict(list)
        
        for point in integration_points:
            grouped[point.type].append(point.__dict__)
        
        # Sort each group by confidence score
        for point_type in grouped:
            grouped[point_type].sort(key=lambda x: x["confidence_score"], reverse=True)
        
        return dict(grouped)
    
    async def _generate_integration_strategies(self, grouped_points: Dict[str, List[dict]], 
                                             requirements: Dict[str, Any], 
                                             analysis_data: Dict[str, Any]) -> List[IntegrationStrategy]:
        """Generate comprehensive integration strategies"""
        strategies = []
        
        # Generate strategy for each major requirement
        functional_reqs = requirements.get("functional_requirements", [])
        
        for req in functional_reqs:
            # Find relevant integration points for this requirement
            relevant_points = []
            req_id = req.get("id", "")
            
            for point_type, points in grouped_points.items():
                for point_dict in points:
                    if req_id in point_dict.get("requirements_match", []):
                        point = IntegrationPoint(**point_dict)
                        relevant_points.append(point)
            
            if relevant_points:
                strategy = IntegrationStrategy(
                    feature_name=req.get("title", "Unknown Feature"),
                    integration_points=relevant_points,
                    implementation_approach=self._determine_implementation_approach(
                        relevant_points, analysis_data
                    ),
                    estimated_effort=self._estimate_implementation_effort(relevant_points),
                    risk_level=self._assess_implementation_risk(relevant_points),
                    testing_strategy=self._generate_testing_strategy(relevant_points),
                    deployment_considerations=self._generate_deployment_considerations(relevant_points),
                    hartford_review_required=any(point.hartford_compliance for point in relevant_points)
                )
                strategies.append(strategy)
        
        return strategies
    
    def _calculate_integration_readiness(self, integration_points: List[IntegrationPoint], 
                                       analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate overall integration readiness score"""
        if not integration_points:
            return {"score": 0.0, "level": "not_ready", "blockers": ["No integration points identified"]}
        
        # Calculate average confidence score
        avg_confidence = sum(point.confidence_score for point in integration_points) / len(integration_points)
        
        # Check for architectural readiness
        architecture = analysis_data.get("architecture", {})
        architecture_score = 0.8 if architecture.get("architecture_style") != "unknown" else 0.3
        
        # Check for Hartford compliance
        compliance_score = 0.9 if all(point.hartford_compliance for point in integration_points) else 0.5
        
        # Calculate overall score
        overall_score = (avg_confidence + architecture_score + compliance_score) / 3
        
        # Determine readiness level
        if overall_score >= 0.8:
            level = "ready"
        elif overall_score >= 0.6:
            level = "mostly_ready"
        elif overall_score >= 0.4:
            level = "needs_preparation"
        else:
            level = "not_ready"
        
        # Identify blockers
        blockers = []
        if architecture_score < 0.5:
            blockers.append("Architecture not well-defined")
        if compliance_score < 0.7:
            blockers.append("Hartford compliance issues")
        if avg_confidence < 0.6:
            blockers.append("Low confidence in integration points")
        
        return {
            "score": round(overall_score, 2),
            "level": level,
            "confidence_score": round(avg_confidence, 2),
            "architecture_score": round(architecture_score, 2),
            "compliance_score": round(compliance_score, 2),
            "blockers": blockers
        }
    
    def _generate_integration_recommendations(self, integration_points: List[IntegrationPoint], 
                                            analysis_data: Dict[str, Any]) -> List[str]:
        """Generate integration recommendations"""
        recommendations = []
        
        # Analyze integration points for recommendations
        point_types = set(point.type for point in integration_points)
        
        if "security_integration" in point_types:
            recommendations.append(
                "Ensure all security integrations follow Hartford security standards and undergo security review"
            )
        
        if "database_model" in point_types:
            recommendations.append(
                "Plan database migrations and consider backward compatibility for database changes"
            )
        
        if "api_endpoint" in point_types:
            recommendations.append(
                "Follow Hartford API versioning guidelines and implement proper error handling"
            )
        
        if len(integration_points) > 10:
            recommendations.append(
                "Consider breaking down the implementation into smaller, manageable phases"
            )
        
        # Check for high-risk integration points
        high_risk_points = [p for p in integration_points if "security" in p.security_implications]
        if high_risk_points:
            recommendations.append(
                "High-security impact detected - coordinate with Hartford security team"
            )
        
        return recommendations
    
    def _check_hartford_integration_compliance(self, integration_points: List[IntegrationPoint]) -> Dict[str, Any]:
        """Check Hartford compliance for integration points"""
        compliance = {
            "overall_compliant": True,
            "security_compliant": True,
            "architecture_compliant": True,
            "data_compliant": True,
            "issues": []
        }
        
        for point in integration_points:
            if not point.hartford_compliance:
                compliance["overall_compliant"] = False
                compliance["issues"].append(f"Non-compliant integration point: {point.description}")
            
            if "pci" in [impl.lower() for impl in point.security_implications]:
                if "pci_compliance" not in point.security_implications:
                    compliance["data_compliant"] = False
                    compliance["issues"].append(f"PCI compliance required for: {point.description}")
        
        return compliance
    
    def _determine_implementation_approach(self, integration_points: List[IntegrationPoint], 
                                         analysis_data: Dict[str, Any]) -> str:
        """Determine the best implementation approach"""
        architecture = analysis_data.get("architecture", {})
        
        # Analyze architecture style
        arch_style = architecture.get("architecture_style", "unknown")
        
        if arch_style == "microservices":
            return "microservice_extension"
        elif arch_style in ["layered_architecture", "mvc_pattern"]:
            return "layered_integration"
        elif len(integration_points) > 5:
            return "phased_implementation"
        else:
            return "direct_integration"
    
    def _estimate_implementation_effort(self, integration_points: List[IntegrationPoint]) -> str:
        """Estimate implementation effort based on integration points"""
        total_points = len(integration_points)
        
        # Factor in complexity
        high_complexity_types = ["security_integration", "database_model", "hartford_business_logic"]
        complex_points = sum(1 for point in integration_points if point.type in high_complexity_types)
        
        complexity_factor = 1 + (complex_points * 0.5)
        adjusted_effort = total_points * complexity_factor
        
        if adjusted_effort <= 3:
            return "small"  # 1-2 weeks
        elif adjusted_effort <= 8:
            return "medium"  # 2-6 weeks
        elif adjusted_effort <= 15:
            return "large"  # 6-12 weeks
        else:
            return "enterprise"  # 3+ months
    
    def _assess_implementation_risk(self, integration_points: List[IntegrationPoint]) -> str:
        """Assess implementation risk level"""
        risk_factors = 0
        
        for point in integration_points:
            # Security implications increase risk
            if point.security_implications:
                risk_factors += len(point.security_implications)
            
            # Database changes are risky
            if point.type == "database_model":
                risk_factors += 2
            
            # Business logic changes are moderately risky
            if point.type in ["business_logic", "hartford_business_logic"]:
                risk_factors += 1
            
            # Low confidence points increase risk
            if point.confidence_score < 0.6:
                risk_factors += 1
        
        if risk_factors <= 2:
            return "low"
        elif risk_factors <= 6:
            return "medium"
        else:
            return "high"
    
    def _generate_testing_strategy(self, integration_points: List[IntegrationPoint]) -> List[str]:
        """Generate testing strategy for integration points"""
        strategy = []
        
        point_types = set(point.type for point in integration_points)
        
        if "api_endpoint" in point_types:
            strategy.append("API integration tests with contract testing")
        
        if "database_model" in point_types:
            strategy.append("Database migration tests and data integrity validation")
        
        if "ui_component" in point_types:
            strategy.append("UI component tests and end-to-end user flows")
        
        if "security_integration" in point_types:
            strategy.append("Security testing including penetration testing")
        
        if "hartford_business_logic" in point_types:
            strategy.append("Hartford business rule validation and regression testing")
        
        # Always include these for Hartford projects
        strategy.extend([
            "Hartford compliance validation",
            "Performance impact assessment",
            "Backward compatibility verification"
        ])
        
        return strategy
    
    def _generate_deployment_considerations(self, integration_points: List[IntegrationPoint]) -> List[str]:
        """Generate deployment considerations"""
        considerations = []
        
        point_types = set(point.type for point in integration_points)
        
        if "database_model" in point_types:
            considerations.append("Database migration strategy and rollback plan")
        
        if "api_endpoint" in point_types:
            considerations.append("API versioning and backward compatibility")
        
        if "security_integration" in point_types:
            considerations.append("Security team review and approval required")
        
        if "hartford_business_logic" in point_types:
            considerations.append("Business stakeholder approval and UAT")
        
        # Check for high-impact changes
        high_impact_types = ["security_integration", "database_model", "hartford_business_logic"]
        if any(point.type in high_impact_types for point in integration_points):
            considerations.extend([
                "Phased rollout with feature flags",
                "Enhanced monitoring and alerting",
                "Immediate rollback capability"
            ])
        
        return considerations
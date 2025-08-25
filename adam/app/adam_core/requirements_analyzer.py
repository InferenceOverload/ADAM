"""
ADAM Requirements Analyzer

Intelligent requirements analysis and project classification for Hartford Insurance
"""

import re
import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
import spacy

from .models import (
    WorkflowType, Priority, SecurityLevel, HartfordContext, 
    WorkflowRequest, ADAMError, ErrorCodes
)

class RequirementType(Enum):
    """Types of requirements identified"""
    FUNCTIONAL = "functional"
    NON_FUNCTIONAL = "non_functional"
    SECURITY = "security"
    PERFORMANCE = "performance"
    COMPLIANCE = "compliance"
    INTEGRATION = "integration"
    UI_UX = "ui_ux"
    DATA = "data"
    BUSINESS = "business"

class ProjectComplexity(Enum):
    """Project complexity levels"""
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"
    ENTERPRISE = "enterprise"

@dataclass
class RequirementElement:
    """Individual requirement element"""
    text: str
    type: RequirementType
    priority: Priority
    security_implications: bool = False
    compliance_requirements: List[str] = field(default_factory=list)
    estimated_effort: str = ""  # small, medium, large, xl
    dependencies: List[str] = field(default_factory=list)

@dataclass
class ProjectClassification:
    """Project classification results"""
    project_type: WorkflowType
    confidence_score: float
    complexity: ProjectComplexity
    technology_stack: List[str]
    estimated_timeline_weeks: int
    risk_factors: List[str]
    success_criteria: List[str]

@dataclass
class RequirementsAnalysis:
    """Complete requirements analysis results"""
    original_requirements: str
    classification: ProjectClassification
    functional_requirements: List[RequirementElement]
    non_functional_requirements: List[RequirementElement]
    security_requirements: List[RequirementElement]
    compliance_requirements: List[RequirementElement]
    integration_requirements: List[RequirementElement]
    
    # Hartford specific
    hartford_compliance_check: Dict[str, bool]
    business_value_assessment: Dict[str, Any]
    resource_requirements: Dict[str, Any]
    
    # Quality metrics
    requirements_quality_score: float
    completeness_score: float
    clarity_score: float

class RequirementsAnalyzer:
    """
    Intelligent requirements analyzer for ADAM workflow engine
    Specializes in Hartford Insurance development requirements
    """
    
    def __init__(self, gcp_project_id: str):
        self.gcp_project_id = gcp_project_id
        self.logger = logging.getLogger('adam.requirements_analyzer')
        
        # Initialize NLP components
        self._initialize_nlp()
        
        # Hartford-specific patterns and vocabularies
        self._initialize_hartford_patterns()
        
        self.logger.info("ADAM Requirements Analyzer initialized")
    
    def _initialize_nlp(self):
        """Initialize NLP components"""
        try:
            # Download required NLTK data
            try:
                nltk.data.find('tokenizers/punkt')
                nltk.data.find('corpora/stopwords')
            except LookupError:
                nltk.download('punkt')
                nltk.download('stopwords')
            
            self.stemmer = PorterStemmer()
            self.stop_words = set(stopwords.words('english'))
            
            # Initialize spaCy for advanced NLP
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                self.logger.warning("spaCy English model not found. Using basic NLP features only.")
                self.nlp = None
                
        except Exception as e:
            self.logger.warning(f"NLP initialization failed: {str(e)}. Using basic text analysis.")
            self.stemmer = None
            self.stop_words = set()
            self.nlp = None
    
    def _initialize_hartford_patterns(self):
        """Initialize Hartford Insurance specific patterns"""
        
        # Project type indicators
        self.project_type_patterns = {
            WorkflowType.NEW_PROJECT: [
                r'\b(new|create|build|develop|implement|start)\b.*\b(application|system|service|platform)\b',
                r'\bfrom scratch\b',
                r'\binitial (development|implementation)\b',
                r'\b(greenfield|new project)\b'
            ],
            WorkflowType.ENHANCEMENT_PROJECT: [
                r'\b(enhance|improve|modify|update|extend|add to)\b.*\b(existing|current)\b',
                r'\b(existing|current)\b.*\b(application|system|service)\b',
                r'\benhancement\b',
                r'\bfeature addition\b',
                r'\bmigration\b',
                r'\bupgrade\b'
            ],
            WorkflowType.BUG_FIX: [
                r'\b(fix|resolve|debug|repair)\b.*\b(bug|issue|defect|problem)\b',
                r'\btroubleshoot\b',
                r'\berror\b.*\b(fix|resolution)\b'
            ],
            WorkflowType.MAINTENANCE: [
                r'\bmaintenance\b',
                r'\brefactor\b',
                r'\bcode cleanup\b',
                r'\bperformance optimization\b',
                r'\btechnical debt\b'
            ]
        }
        
        # Security requirement patterns
        self.security_patterns = [
            r'\b(security|secure|authentication|authorization|encryption)\b',
            r'\b(pci|sox|compliance|audit|gdpr)\b',
            r'\b(ssl|tls|oauth|saml|jwt)\b',
            r'\b(data protection|privacy|sensitive data)\b'
        ]
        
        # Hartford compliance patterns
        self.hartford_compliance_patterns = {
            'PCI_DSS': [
                r'\b(payment|credit card|card data|pci)\b',
                r'\bpayment processing\b',
                r'\bcardholder data\b'
            ],
            'SOX': [
                r'\b(sox|sarbanes|financial reporting|audit trail)\b',
                r'\bfinancial controls\b',
                r'\bregulatory compliance\b'
            ],
            'state_regulations': [
                r'\b(state regulation|insurance regulation|compliance)\b',
                r'\bregulatory requirement\b'
            ]
        }
        
        # Technology stack patterns
        self.technology_patterns = {
            'Python': [r'\bpython\b', r'\bdjango\b', r'\bflask\b', r'\bfastapi\b'],
            'Java': [r'\bjava\b', r'\bspring\b', r'\bspring boot\b'],
            'JavaScript': [r'\bjavascript\b', r'\bnode\.?js\b', r'\breact\b', r'\bvue\b', r'\bangular\b'],
            'GCP': [r'\bgcp\b', r'\bgoogle cloud\b', r'\bapp engine\b', r'\bcloud functions\b'],
            'Database': [r'\bdatabase\b', r'\bsql\b', r'\bmysql\b', r'\bpostgresql\b', r'\bmongo\b'],
            'Microservices': [r'\bmicroservices\b', r'\bapi\b', r'\brest\b', r'\bgraphql\b'],
            'Container': [r'\bdocker\b', r'\bkubernetes\b', r'\bcontainer\b']
        }
        
        # Complexity indicators
        self.complexity_indicators = {
            ProjectComplexity.SIMPLE: [
                r'\bsimple\b', r'\bbasic\b', r'\bstraightforward\b',
                r'\bquick\b', r'\bsmall\b'
            ],
            ProjectComplexity.MODERATE: [
                r'\bmoderate\b', r'\bstandard\b', r'\btypical\b',
                r'\bmulti-step\b'
            ],
            ProjectComplexity.COMPLEX: [
                r'\bcomplex\b', r'\badvanced\b', r'\bmultiple systems\b',
                r'\bintegration\b', r'\bmulti-tier\b'
            ],
            ProjectComplexity.ENTERPRISE: [
                r'\benterprise\b', r'\bmission critical\b', r'\bhigh availability\b',
                r'\bscalable\b', r'\bmultiple teams\b', r'\blarge scale\b'
            ]
        }
    
    def analyze_requirements(self, requirements: str, hartford_context: HartfordContext) -> RequirementsAnalysis:
        """
        Perform comprehensive requirements analysis
        
        Args:
            requirements: Raw requirements text
            hartford_context: Hartford business context
            
        Returns:
            RequirementsAnalysis: Complete analysis results
        """
        try:
            self.logger.info("ADAM analyzing requirements for Hartford project")
            
            # Validate input
            self._validate_requirements(requirements)
            
            # Clean and preprocess requirements
            cleaned_requirements = self._preprocess_requirements(requirements)
            
            # Classify project type
            classification = self._classify_project(cleaned_requirements)
            
            # Extract different types of requirements
            functional_reqs = self._extract_functional_requirements(cleaned_requirements)
            non_functional_reqs = self._extract_non_functional_requirements(cleaned_requirements)
            security_reqs = self._extract_security_requirements(cleaned_requirements)
            compliance_reqs = self._extract_compliance_requirements(cleaned_requirements)
            integration_reqs = self._extract_integration_requirements(cleaned_requirements)
            
            # Perform Hartford-specific analysis
            hartford_compliance = self._analyze_hartford_compliance(
                cleaned_requirements, hartford_context
            )
            business_value = self._assess_business_value(
                cleaned_requirements, classification, hartford_context
            )
            resources = self._estimate_resource_requirements(
                cleaned_requirements, classification
            )
            
            # Calculate quality scores
            quality_score = self._calculate_requirements_quality_score(
                functional_reqs, non_functional_reqs, security_reqs
            )
            completeness_score = self._calculate_completeness_score(
                functional_reqs, non_functional_reqs, security_reqs, compliance_reqs
            )
            clarity_score = self._calculate_clarity_score(cleaned_requirements)
            
            analysis = RequirementsAnalysis(
                original_requirements=requirements,
                classification=classification,
                functional_requirements=functional_reqs,
                non_functional_requirements=non_functional_reqs,
                security_requirements=security_reqs,
                compliance_requirements=compliance_reqs,
                integration_requirements=integration_reqs,
                hartford_compliance_check=hartford_compliance,
                business_value_assessment=business_value,
                resource_requirements=resources,
                requirements_quality_score=quality_score,
                completeness_score=completeness_score,
                clarity_score=clarity_score
            )
            
            self.logger.info(
                f"Requirements analysis completed: {classification.project_type.value} "
                f"({classification.complexity.value} complexity)"
            )
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Requirements analysis failed: {str(e)}")
            raise ADAMError(
                error_type="REQUIREMENTS_ANALYSIS_FAILED",
                error_code=ErrorCodes.WORKFLOW_PHASE_FAILED,
                message=f"Requirements analysis failed: {str(e)}",
                phase="requirements_analysis",
                recoverable=True,
                suggested_actions=[
                    "Review requirements text for clarity",
                    "Ensure requirements meet minimum length",
                    "Check for Hartford-specific requirements"
                ]
            )
    
    def _validate_requirements(self, requirements: str) -> None:
        """Validate requirements text"""
        if not requirements or not requirements.strip():
            raise ValueError("Requirements cannot be empty")
        
        if len(requirements.strip()) < 50:
            raise ValueError("Requirements must be at least 50 characters for proper analysis")
        
        # Check for basic requirement structure
        if not any(keyword in requirements.lower() for keyword in 
                  ['need', 'require', 'should', 'must', 'want', 'create', 'build', 'develop']):
            raise ValueError("Requirements should contain clear action words (need, require, should, etc.)")
    
    def _preprocess_requirements(self, requirements: str) -> str:
        """Clean and preprocess requirements text"""
        # Remove extra whitespace
        cleaned = ' '.join(requirements.split())
        
        # Normalize case for certain patterns
        cleaned = re.sub(r'\bAPI\b', 'API', cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r'\bSQL\b', 'SQL', cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r'\bPCI\b', 'PCI', cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r'\bSOX\b', 'SOX', cleaned, flags=re.IGNORECASE)
        
        return cleaned
    
    def _classify_project(self, requirements: str) -> ProjectClassification:
        """Classify project type and characteristics"""
        req_lower = requirements.lower()
        
        # Calculate scores for each project type
        type_scores = {}
        for project_type, patterns in self.project_type_patterns.items():
            score = sum(len(re.findall(pattern, req_lower, re.IGNORECASE)) for pattern in patterns)
            type_scores[project_type] = score
        
        # Determine project type
        if not any(type_scores.values()):
            # Default classification based on common keywords
            if any(word in req_lower for word in ['new', 'create', 'build', 'develop']):
                project_type = WorkflowType.NEW_PROJECT
                confidence = 0.6
            else:
                project_type = WorkflowType.ENHANCEMENT_PROJECT
                confidence = 0.5
        else:
            project_type = max(type_scores, key=type_scores.get)
            max_score = type_scores[project_type]
            total_score = sum(type_scores.values())
            confidence = max_score / max(total_score, 1) if total_score > 0 else 0.5
        
        # Determine complexity
        complexity = self._determine_complexity(requirements)
        
        # Identify technology stack
        tech_stack = self._identify_technology_stack(requirements)
        
        # Estimate timeline
        timeline = self._estimate_timeline(complexity, project_type)
        
        # Identify risk factors
        risks = self._identify_risk_factors(requirements, complexity)
        
        # Define success criteria
        success_criteria = self._extract_success_criteria(requirements)
        
        return ProjectClassification(
            project_type=project_type,
            confidence_score=confidence,
            complexity=complexity,
            technology_stack=tech_stack,
            estimated_timeline_weeks=timeline,
            risk_factors=risks,
            success_criteria=success_criteria
        )
    
    def _determine_complexity(self, requirements: str) -> ProjectComplexity:
        """Determine project complexity"""
        req_lower = requirements.lower()
        
        # Count complexity indicators
        complexity_scores = {}
        for complexity, indicators in self.complexity_indicators.items():
            score = sum(len(re.findall(indicator, req_lower, re.IGNORECASE)) for indicator in indicators)
            complexity_scores[complexity] = score
        
        # Additional complexity factors
        complexity_factors = {
            'integration_count': len(re.findall(r'\bintegrat\w*\b', req_lower)),
            'system_count': len(re.findall(r'\bsystem\w*\b', req_lower)),
            'database_mentions': len(re.findall(r'\bdatabase\b|\bdata\b', req_lower)),
            'security_mentions': len(re.findall(r'\bsecur\w*\b', req_lower)),
            'api_count': len(re.findall(r'\bapi\b', req_lower)),
            'user_types': len(re.findall(r'\buser\w*\b|\brole\w*\b', req_lower))
        }
        
        total_complexity_score = sum(complexity_factors.values())
        
        # Determine complexity based on scores and factors
        if complexity_scores.get(ProjectComplexity.ENTERPRISE, 0) > 0 or total_complexity_score > 10:
            return ProjectComplexity.ENTERPRISE
        elif complexity_scores.get(ProjectComplexity.COMPLEX, 0) > 0 or total_complexity_score > 6:
            return ProjectComplexity.COMPLEX
        elif complexity_scores.get(ProjectComplexity.MODERATE, 0) > 0 or total_complexity_score > 3:
            return ProjectComplexity.MODERATE
        else:
            return ProjectComplexity.SIMPLE
    
    def _identify_technology_stack(self, requirements: str) -> List[str]:
        """Identify mentioned technologies"""
        tech_stack = []
        req_lower = requirements.lower()
        
        for tech, patterns in self.technology_patterns.items():
            for pattern in patterns:
                if re.search(pattern, req_lower, re.IGNORECASE):
                    tech_stack.append(tech)
                    break
        
        return tech_stack
    
    def _extract_functional_requirements(self, requirements: str) -> List[RequirementElement]:
        """Extract functional requirements"""
        functional_reqs = []
        sentences = sent_tokenize(requirements)
        
        functional_keywords = [
            'should', 'must', 'shall', 'will', 'need', 'require',
            'function', 'feature', 'capability', 'allow', 'enable'
        ]
        
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in functional_keywords):
                priority = self._determine_requirement_priority(sentence)
                security_implications = any(pattern for pattern in self.security_patterns 
                                         if re.search(pattern, sentence, re.IGNORECASE))
                
                req = RequirementElement(
                    text=sentence.strip(),
                    type=RequirementType.FUNCTIONAL,
                    priority=priority,
                    security_implications=security_implications,
                    estimated_effort=self._estimate_effort(sentence)
                )
                functional_reqs.append(req)
        
        return functional_reqs
    
    def _extract_non_functional_requirements(self, requirements: str) -> List[RequirementElement]:
        """Extract non-functional requirements"""
        non_functional_reqs = []
        
        nfr_patterns = {
            'performance': [r'\bperformance\b', r'\bspeed\b', r'\bfast\b', r'\bresponse time\b'],
            'scalability': [r'\bscalab\w*\b', r'\bload\b', r'\bconcurrent\b'],
            'availability': [r'\bavailab\w*\b', r'\buptime\b', r'\b24/7\b'],
            'reliability': [r'\breliab\w*\b', r'\bfail\w*\b', r'\berror handling\b'],
            'usability': [r'\busab\w*\b', r'\buser friendly\b', r'\bintuitive\b'],
            'maintainability': [r'\bmaintain\w*\b', r'\bmodular\b', r'\bclean code\b']
        }
        
        sentences = sent_tokenize(requirements)
        
        for sentence in sentences:
            for nfr_type, patterns in nfr_patterns.items():
                if any(re.search(pattern, sentence, re.IGNORECASE) for pattern in patterns):
                    req = RequirementElement(
                        text=sentence.strip(),
                        type=RequirementType.NON_FUNCTIONAL,
                        priority=self._determine_requirement_priority(sentence),
                        estimated_effort=self._estimate_effort(sentence)
                    )
                    non_functional_reqs.append(req)
                    break
        
        return non_functional_reqs
    
    def _extract_security_requirements(self, requirements: str) -> List[RequirementElement]:
        """Extract security requirements"""
        security_reqs = []
        sentences = sent_tokenize(requirements)
        
        for sentence in sentences:
            if any(re.search(pattern, sentence, re.IGNORECASE) for pattern in self.security_patterns):
                # Identify specific compliance requirements
                compliance = []
                for compliance_type, patterns in self.hartford_compliance_patterns.items():
                    if any(re.search(pattern, sentence, re.IGNORECASE) for pattern in patterns):
                        compliance.append(compliance_type)
                
                req = RequirementElement(
                    text=sentence.strip(),
                    type=RequirementType.SECURITY,
                    priority=Priority.HIGH,  # Security is always high priority
                    security_implications=True,
                    compliance_requirements=compliance,
                    estimated_effort=self._estimate_effort(sentence)
                )
                security_reqs.append(req)
        
        return security_reqs
    
    def _extract_compliance_requirements(self, requirements: str) -> List[RequirementElement]:
        """Extract compliance requirements"""
        compliance_reqs = []
        sentences = sent_tokenize(requirements)
        
        for sentence in sentences:
            compliance_found = []
            for compliance_type, patterns in self.hartford_compliance_patterns.items():
                if any(re.search(pattern, sentence, re.IGNORECASE) for pattern in patterns):
                    compliance_found.append(compliance_type)
            
            if compliance_found:
                req = RequirementElement(
                    text=sentence.strip(),
                    type=RequirementType.COMPLIANCE,
                    priority=Priority.HIGH,
                    security_implications=True,
                    compliance_requirements=compliance_found,
                    estimated_effort="large"  # Compliance is always complex
                )
                compliance_reqs.append(req)
        
        return compliance_reqs
    
    def _extract_integration_requirements(self, requirements: str) -> List[RequirementElement]:
        """Extract integration requirements"""
        integration_reqs = []
        sentences = sent_tokenize(requirements)
        
        integration_keywords = [
            'integrat', 'connect', 'interface', 'api', 'service',
            'third party', 'external', 'legacy system'
        ]
        
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in integration_keywords):
                req = RequirementElement(
                    text=sentence.strip(),
                    type=RequirementType.INTEGRATION,
                    priority=self._determine_requirement_priority(sentence),
                    estimated_effort=self._estimate_effort(sentence)
                )
                integration_reqs.append(req)
        
        return integration_reqs
    
    def _analyze_hartford_compliance(self, requirements: str, 
                                   hartford_context: HartfordContext) -> Dict[str, bool]:
        """Analyze Hartford-specific compliance requirements"""
        compliance_check = {}
        req_lower = requirements.lower()
        
        # Check each Hartford compliance requirement
        for compliance_req in hartford_context.compliance_requirements:
            if compliance_req in self.hartford_compliance_patterns:
                patterns = self.hartford_compliance_patterns[compliance_req]
                is_required = any(re.search(pattern, req_lower, re.IGNORECASE) for pattern in patterns)
                compliance_check[compliance_req] = is_required
            else:
                compliance_check[compliance_req] = False
        
        # Always check security standards
        for standard in hartford_context.security_standards:
            if standard == "audit_logging":
                compliance_check["audit_logging"] = "audit" in req_lower or "log" in req_lower
            elif standard == "data_encryption":
                compliance_check["data_encryption"] = "encrypt" in req_lower or "secure" in req_lower
            else:
                compliance_check[standard] = standard.replace("_", " ") in req_lower
        
        return compliance_check
    
    def _assess_business_value(self, requirements: str, classification: ProjectClassification,
                              hartford_context: HartfordContext) -> Dict[str, Any]:
        """Assess business value of the project"""
        
        value_indicators = {
            'revenue_impact': self._has_revenue_keywords(requirements),
            'cost_reduction': self._has_cost_reduction_keywords(requirements),
            'efficiency_gain': self._has_efficiency_keywords(requirements),
            'risk_mitigation': self._has_risk_mitigation_keywords(requirements),
            'compliance_benefit': len(self._extract_compliance_requirements(requirements)) > 0,
            'customer_satisfaction': self._has_customer_keywords(requirements)
        }
        
        # Calculate business value score
        value_score = sum(1 for indicator, present in value_indicators.items() if present)
        max_score = len(value_indicators)
        
        return {
            'business_value_score': value_score / max_score,
            'value_indicators': value_indicators,
            'strategic_alignment': self._assess_strategic_alignment(classification, hartford_context),
            'roi_potential': self._estimate_roi_potential(classification, value_indicators)
        }
    
    def _estimate_resource_requirements(self, requirements: str, 
                                      classification: ProjectClassification) -> Dict[str, Any]:
        """Estimate resource requirements"""
        
        complexity_multipliers = {
            ProjectComplexity.SIMPLE: 1.0,
            ProjectComplexity.MODERATE: 1.5,
            ProjectComplexity.COMPLEX: 2.0,
            ProjectComplexity.ENTERPRISE: 3.0
        }
        
        base_effort = {
            WorkflowType.NEW_PROJECT: 40,  # base hours
            WorkflowType.ENHANCEMENT_PROJECT: 20,
            WorkflowType.BUG_FIX: 8,
            WorkflowType.MAINTENANCE: 16
        }
        
        multiplier = complexity_multipliers.get(classification.complexity, 1.5)
        estimated_hours = base_effort.get(classification.project_type, 20) * multiplier
        
        return {
            'estimated_hours': estimated_hours,
            'recommended_team_size': min(5, max(1, int(estimated_hours / 40))),
            'required_skills': classification.technology_stack,
            'external_dependencies': len(self._extract_integration_requirements(requirements)),
            'testing_effort_percentage': 0.3 if classification.complexity in [
                ProjectComplexity.COMPLEX, ProjectComplexity.ENTERPRISE
            ] else 0.2
        }
    
    def _determine_requirement_priority(self, requirement_text: str) -> Priority:
        """Determine priority of a requirement"""
        req_lower = requirement_text.lower()
        
        if any(word in req_lower for word in ['critical', 'must', 'essential', 'required']):
            return Priority.HIGH
        elif any(word in req_lower for word in ['should', 'important', 'needed']):
            return Priority.MEDIUM
        elif any(word in req_lower for word in ['could', 'nice', 'optional']):
            return Priority.LOW
        else:
            return Priority.MEDIUM
    
    def _estimate_effort(self, requirement_text: str) -> str:
        """Estimate effort for a requirement"""
        req_lower = requirement_text.lower()
        
        # Count complexity indicators
        complexity_words = ['integrate', 'complex', 'multiple', 'advanced', 'enterprise']
        simple_words = ['simple', 'basic', 'straightforward', 'quick']
        
        complexity_count = sum(1 for word in complexity_words if word in req_lower)
        simple_count = sum(1 for word in simple_words if word in req_lower)
        
        if complexity_count > simple_count:
            return "large" if complexity_count > 2 else "medium"
        elif simple_count > 0:
            return "small"
        else:
            return "medium"
    
    # Helper methods for business value assessment
    def _has_revenue_keywords(self, requirements: str) -> bool:
        keywords = ['revenue', 'sales', 'income', 'profit', 'monetize']
        return any(keyword in requirements.lower() for keyword in keywords)
    
    def _has_cost_reduction_keywords(self, requirements: str) -> bool:
        keywords = ['cost reduction', 'save money', 'efficiency', 'automate', 'streamline']
        return any(keyword in requirements.lower() for keyword in keywords)
    
    def _has_efficiency_keywords(self, requirements: str) -> bool:
        keywords = ['efficiency', 'productivity', 'faster', 'optimize', 'streamline']
        return any(keyword in requirements.lower() for keyword in keywords)
    
    def _has_risk_mitigation_keywords(self, requirements: str) -> bool:
        keywords = ['risk', 'security', 'compliance', 'audit', 'control']
        return any(keyword in requirements.lower() for keyword in keywords)
    
    def _has_customer_keywords(self, requirements: str) -> bool:
        keywords = ['customer', 'user experience', 'satisfaction', 'client']
        return any(keyword in requirements.lower() for keyword in keywords)
    
    def _calculate_requirements_quality_score(self, functional: List[RequirementElement],
                                            non_functional: List[RequirementElement],
                                            security: List[RequirementElement]) -> float:
        """Calculate overall requirements quality score"""
        total_reqs = len(functional) + len(non_functional) + len(security)
        if total_reqs == 0:
            return 0.0
        
        # Quality factors
        has_functional = len(functional) > 0
        has_non_functional = len(non_functional) > 0
        has_security = len(security) > 0
        
        quality_factors = [has_functional, has_non_functional, has_security]
        return sum(quality_factors) / len(quality_factors)
    
    def _calculate_completeness_score(self, functional: List[RequirementElement],
                                    non_functional: List[RequirementElement],
                                    security: List[RequirementElement],
                                    compliance: List[RequirementElement]) -> float:
        """Calculate requirements completeness score"""
        required_categories = 4  # functional, non-functional, security, compliance
        present_categories = sum([
            len(functional) > 0,
            len(non_functional) > 0,
            len(security) > 0,
            len(compliance) > 0
        ])
        
        return present_categories / required_categories
    
    def _calculate_clarity_score(self, requirements: str) -> float:
        """Calculate requirements clarity score"""
        sentences = sent_tokenize(requirements)
        
        # Factors affecting clarity
        avg_sentence_length = sum(len(sentence.split()) for sentence in sentences) / len(sentences)
        has_unclear_words = sum(1 for sentence in sentences 
                               if any(word in sentence.lower() for word in ['maybe', 'probably', 'might']))
        
        # Optimal sentence length is 15-25 words
        length_score = 1.0 if 15 <= avg_sentence_length <= 25 else 0.7
        unclear_penalty = min(0.3, has_unclear_words * 0.1)
        
        return max(0.0, length_score - unclear_penalty)
    
    def _estimate_timeline(self, complexity: ProjectComplexity, project_type: WorkflowType) -> int:
        """Estimate project timeline in weeks"""
        base_timeline = {
            WorkflowType.NEW_PROJECT: 8,
            WorkflowType.ENHANCEMENT_PROJECT: 4,
            WorkflowType.BUG_FIX: 1,
            WorkflowType.MAINTENANCE: 2
        }
        
        complexity_multiplier = {
            ProjectComplexity.SIMPLE: 0.7,
            ProjectComplexity.MODERATE: 1.0,
            ProjectComplexity.COMPLEX: 1.5,
            ProjectComplexity.ENTERPRISE: 2.5
        }
        
        base = base_timeline.get(project_type, 4)
        multiplier = complexity_multiplier.get(complexity, 1.0)
        
        return max(1, int(base * multiplier))
    
    def _identify_risk_factors(self, requirements: str, complexity: ProjectComplexity) -> List[str]:
        """Identify project risk factors"""
        risks = []
        req_lower = requirements.lower()
        
        # Technical risks
        if 'integration' in req_lower:
            risks.append("Integration complexity")
        if 'legacy' in req_lower:
            risks.append("Legacy system dependencies")
        if complexity == ProjectComplexity.ENTERPRISE:
            risks.append("High complexity project")
        
        # Business risks
        if 'tight deadline' in req_lower or 'urgent' in req_lower:
            risks.append("Time constraints")
        if 'compliance' in req_lower:
            risks.append("Regulatory compliance requirements")
        
        return risks
    
    def _extract_success_criteria(self, requirements: str) -> List[str]:
        """Extract success criteria from requirements"""
        criteria = []
        sentences = sent_tokenize(requirements)
        
        success_keywords = ['success', 'complete', 'achieve', 'accomplish', 'deliver']
        
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in success_keywords):
                criteria.append(sentence.strip())
        
        # Default success criteria if none found
        if not criteria:
            criteria = [
                "All functional requirements implemented",
                "Security requirements validated",
                "Hartford compliance verified",
                "Testing completed successfully"
            ]
        
        return criteria
    
    def _assess_strategic_alignment(self, classification: ProjectClassification,
                                  hartford_context: HartfordContext) -> str:
        """Assess strategic alignment with Hartford priorities"""
        
        # Hartford strategic priorities (example)
        if classification.complexity == ProjectComplexity.ENTERPRISE:
            return "High - Enterprise initiative"
        elif any(tech in classification.technology_stack for tech in ['GCP', 'Python', 'Microservices']):
            return "Medium - Aligns with tech stack"
        else:
            return "Low - Standard project"
    
    def _estimate_roi_potential(self, classification: ProjectClassification, 
                               value_indicators: Dict[str, bool]) -> str:
        """Estimate ROI potential"""
        
        positive_indicators = sum(value_indicators.values())
        total_indicators = len(value_indicators)
        
        roi_score = positive_indicators / total_indicators
        
        if roi_score >= 0.7:
            return "High"
        elif roi_score >= 0.4:
            return "Medium"
        else:
            return "Low"
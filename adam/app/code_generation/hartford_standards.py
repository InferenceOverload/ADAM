"""
Hartford Insurance Coding Standards
Enterprise coding standards and compliance patterns
"""

import re
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class ComplianceLevel(Enum):
    """Hartford compliance levels"""
    BASIC = "basic"
    STANDARD = "standard"
    ENHANCED = "enhanced"
    CRITICAL = "critical"

class SecurityClassification(Enum):
    """Hartford data classification"""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"

@dataclass
class HartfordStandard:
    """Hartford coding standard definition"""
    name: str
    category: str
    severity: str
    description: str
    pattern: Optional[str] = None
    required_for: List[str] = None
    example: Optional[str] = None

class HartfordCodingStandards:
    """
    Hartford Insurance enterprise coding standards
    Ensures all generated code meets Hartford compliance requirements
    """
    
    def __init__(self):
        """Initialize Hartford standards"""
        self.standards = self._load_standards()
        self.patterns = self._load_patterns()
        self.templates = self._load_templates()
        self.compliance_rules = self._load_compliance_rules()
        logger.info("Hartford coding standards initialized")
    
    def _load_standards(self) -> Dict[str, List[HartfordStandard]]:
        """Load Hartford coding standards"""
        return {
            "java": [
                HartfordStandard(
                    name="package_naming",
                    category="naming",
                    severity="error",
                    description="Packages must start with com.hartford",
                    pattern=r"^package\s+com\.hartford\.",
                    required_for=["all"]
                ),
                HartfordStandard(
                    name="class_naming",
                    category="naming",
                    severity="error",
                    description="Classes must use PascalCase",
                    pattern=r"^[A-Z][a-zA-Z0-9]*$",
                    required_for=["all"]
                ),
                HartfordStandard(
                    name="logging_required",
                    category="logging",
                    severity="error",
                    description="All public methods must have logging",
                    required_for=["production"]
                ),
                HartfordStandard(
                    name="exception_handling",
                    category="error_handling",
                    severity="error",
                    description="All exceptions must be properly handled",
                    required_for=["all"]
                ),
                HartfordStandard(
                    name="security_annotations",
                    category="security",
                    severity="warning",
                    description="Security annotations required for sensitive operations",
                    required_for=["confidential", "restricted"]
                )
            ],
            "python": [
                HartfordStandard(
                    name="module_docstring",
                    category="documentation",
                    severity="error",
                    description="All modules must have docstrings",
                    required_for=["all"]
                ),
                HartfordStandard(
                    name="type_hints",
                    category="typing",
                    severity="warning",
                    description="Type hints required for all functions",
                    required_for=["production"]
                ),
                HartfordStandard(
                    name="error_handling",
                    category="error_handling",
                    severity="error",
                    description="All exceptions must be handled with logging",
                    required_for=["all"]
                ),
                HartfordStandard(
                    name="security_validation",
                    category="security",
                    severity="error",
                    description="Input validation required for all external data",
                    required_for=["all"]
                )
            ],
            "javascript": [
                HartfordStandard(
                    name="strict_mode",
                    category="syntax",
                    severity="error",
                    description="Use strict mode",
                    pattern=r"^['\"]use strict['\"];",
                    required_for=["all"]
                ),
                HartfordStandard(
                    name="const_let",
                    category="syntax",
                    severity="warning",
                    description="Use const/let instead of var",
                    required_for=["all"]
                ),
                HartfordStandard(
                    name="error_boundaries",
                    category="error_handling",
                    severity="error",
                    description="React components must have error boundaries",
                    required_for=["react"]
                )
            ]
        }
    
    def _load_patterns(self) -> Dict[str, Dict[str, str]]:
        """Load Hartford approved patterns"""
        return {
            "security": {
                "authentication": """
// Hartford Authentication Pattern
@RequireAuth
@AuditLog
public ResponseEntity<?> secureEndpoint(@AuthUser User user) {
    logger.info("Secure access by user: {}", user.getId());
    // Implementation
}
""",
                "encryption": """
// Hartford Encryption Pattern
import com.hartford.security.EncryptionService;

@Autowired
private EncryptionService encryptionService;

public String encryptSensitiveData(String data) {
    return encryptionService.encrypt(data, EncryptionLevel.AES256);
}
""",
                "validation": """
// Hartford Input Validation Pattern
public void processInput(@Valid @NotNull InputDTO input) {
    // Sanitize input
    input = sanitizer.sanitize(input);
    // Validate business rules
    validator.validateBusinessRules(input);
    // Process
}
"""
            },
            "compliance": {
                "audit_logging": """
// Hartford Audit Logging Pattern
@AuditLog(action = "DATA_ACCESS", classification = "CONFIDENTIAL")
public void accessSensitiveData(String recordId) {
    auditLogger.log(AuditEvent.builder()
        .action("ACCESS")
        .resource(recordId)
        .user(getCurrentUser())
        .timestamp(Instant.now())
        .build());
}
""",
                "data_retention": """
// Hartford Data Retention Pattern
@DataRetention(years = 7, policy = "FINANCIAL_RECORDS")
public void storeFinancialData(FinancialRecord record) {
    record.setRetentionDate(calculateRetentionDate(7));
    repository.save(record);
}
""",
                "pci_compliance": """
// Hartford PCI Compliance Pattern
@PCICompliant
public class PaymentProcessor {
    // Never store CVV
    // Tokenize card numbers
    // Encrypt transmission
}
"""
            },
            "architecture": {
                "microservice": """
// Hartford Microservice Pattern
@SpringBootApplication
@EnableCircuitBreaker
@EnableServiceDiscovery
@EnableMetrics
public class HartfordMicroservice {
    // Service implementation
}
""",
                "event_driven": """
// Hartford Event-Driven Pattern
@EventListener
@Async
public void handleBusinessEvent(BusinessEvent event) {
    logger.info("Processing event: {}", event.getType());
    // Process event
    publishResult(event);
}
""",
                "api_gateway": """
// Hartford API Gateway Pattern
@RestController
@RequestMapping("/api/v1")
@RateLimited
@Authenticated
public class ApiGateway {
    // Route to microservices
}
"""
            }
        }
    
    def _load_templates(self) -> Dict[str, str]:
        """Load Hartford code templates"""
        return {
            "file_header": """
/*
 * Copyright (c) 2024 The Hartford Financial Services Group, Inc.
 * 
 * This source code is proprietary and confidential to The Hartford.
 * Unauthorized copying of this file is strictly prohibited.
 * 
 * Module: {module_name}
 * Author: ADAM Virtual Teammate
 * Created: {date}
 * Classification: {classification}
 */
""",
            "class_header": """
/**
 * {description}
 * 
 * @author ADAM Virtual Teammate
 * @version 1.0
 * @since {date}
 * @compliance SOX, PCI-DSS
 */
""",
            "method_header": """
/**
 * {description}
 * 
 * @param {params}
 * @return {return_type}
 * @throws {exceptions}
 * @security {security_level}
 */
"""
        }
    
    def _load_compliance_rules(self) -> Dict[str, List[Dict[str, Any]]]:
        """Load Hartford compliance rules"""
        return {
            "sox": [
                {
                    "rule": "financial_data_audit",
                    "description": "All financial data access must be audited",
                    "enforcement": "mandatory",
                    "pattern": r"@AuditLog.*financial|@SOXCompliant"
                },
                {
                    "rule": "change_control",
                    "description": "All code changes must be tracked",
                    "enforcement": "mandatory"
                }
            ],
            "pci": [
                {
                    "rule": "no_card_storage",
                    "description": "Never store card numbers or CVV",
                    "enforcement": "mandatory",
                    "pattern": r"(creditCard|cardNumber|cvv|ccv)"
                },
                {
                    "rule": "encryption_required",
                    "description": "All payment data must be encrypted",
                    "enforcement": "mandatory"
                }
            ],
            "gdpr": [
                {
                    "rule": "data_privacy",
                    "description": "Personal data must be protected",
                    "enforcement": "mandatory"
                },
                {
                    "rule": "right_to_forget",
                    "description": "Support data deletion requests",
                    "enforcement": "mandatory"
                }
            ]
        }
    
    def apply_standards(
        self,
        code: str,
        language: str,
        security_level: SecurityClassification,
        compliance_requirements: List[str]
    ) -> Dict[str, Any]:
        """
        Apply Hartford standards to code
        
        Args:
            code: Source code to check
            language: Programming language
            security_level: Security classification
            compliance_requirements: Required compliance standards
        
        Returns:
            Dictionary with applied standards and issues
        """
        try:
            # Get applicable standards
            standards = self.standards.get(language, [])
            
            # Apply standards
            issues = []
            recommendations = []
            
            for standard in standards:
                if self._is_standard_applicable(standard, security_level, compliance_requirements):
                    result = self._check_standard(code, standard)
                    if not result["compliant"]:
                        issues.append({
                            "standard": standard.name,
                            "severity": standard.severity,
                            "description": standard.description,
                            "line": result.get("line"),
                            "suggestion": result.get("suggestion")
                        })
            
            # Apply compliance rules
            for requirement in compliance_requirements:
                rules = self.compliance_rules.get(requirement.lower(), [])
                for rule in rules:
                    result = self._check_compliance_rule(code, rule)
                    if not result["compliant"]:
                        issues.append({
                            "rule": rule["rule"],
                            "severity": "error",
                            "description": rule["description"],
                            "suggestion": result.get("suggestion")
                        })
            
            # Add Hartford headers
            enhanced_code = self._add_hartford_headers(code, language, security_level)
            
            # Add security patterns if needed
            if security_level in [SecurityClassification.CONFIDENTIAL, SecurityClassification.RESTRICTED]:
                enhanced_code = self._add_security_patterns(enhanced_code, language)
            
            # Add compliance patterns
            for requirement in compliance_requirements:
                enhanced_code = self._add_compliance_patterns(enhanced_code, language, requirement)
            
            return {
                "code": enhanced_code,
                "compliant": len(issues) == 0,
                "issues": issues,
                "recommendations": recommendations,
                "standards_applied": len(standards),
                "security_level": security_level.value
            }
            
        except Exception as e:
            logger.error(f"Failed to apply Hartford standards: {str(e)}")
            return {
                "code": code,
                "compliant": False,
                "issues": [{"error": str(e)}],
                "recommendations": [],
                "standards_applied": 0
            }
    
    def validate_compliance(
        self,
        code: str,
        language: str,
        requirements: List[str]
    ) -> Dict[str, Any]:
        """
        Validate code against Hartford compliance requirements
        
        Args:
            code: Source code to validate
            language: Programming language
            requirements: Compliance requirements to check
        
        Returns:
            Validation results
        """
        results = {
            "compliant": True,
            "violations": [],
            "warnings": [],
            "score": 100
        }
        
        for requirement in requirements:
            rules = self.compliance_rules.get(requirement.lower(), [])
            for rule in rules:
                result = self._check_compliance_rule(code, rule)
                if not result["compliant"]:
                    if rule.get("enforcement") == "mandatory":
                        results["violations"].append({
                            "requirement": requirement,
                            "rule": rule["rule"],
                            "description": rule["description"]
                        })
                        results["compliant"] = False
                        results["score"] -= 10
                    else:
                        results["warnings"].append({
                            "requirement": requirement,
                            "rule": rule["rule"],
                            "description": rule["description"]
                        })
                        results["score"] -= 5
        
        return results
    
    def get_pattern(
        self,
        category: str,
        pattern_name: str
    ) -> Optional[str]:
        """
        Get Hartford approved pattern
        
        Args:
            category: Pattern category (security, compliance, architecture)
            pattern_name: Name of the pattern
        
        Returns:
            Pattern code or None
        """
        return self.patterns.get(category, {}).get(pattern_name)
    
    def get_template(self, template_name: str) -> Optional[str]:
        """
        Get Hartford code template
        
        Args:
            template_name: Name of the template
        
        Returns:
            Template or None
        """
        return self.templates.get(template_name)
    
    # Helper methods
    def _is_standard_applicable(
        self,
        standard: HartfordStandard,
        security_level: SecurityClassification,
        compliance_requirements: List[str]
    ) -> bool:
        """Check if standard is applicable"""
        if not standard.required_for:
            return True
        
        if "all" in standard.required_for:
            return True
        
        if security_level.value in standard.required_for:
            return True
        
        for req in compliance_requirements:
            if req.lower() in standard.required_for:
                return True
        
        return False
    
    def _check_standard(
        self,
        code: str,
        standard: HartfordStandard
    ) -> Dict[str, Any]:
        """Check if code meets standard"""
        if standard.pattern:
            if not re.search(standard.pattern, code):
                return {
                    "compliant": False,
                    "suggestion": f"Apply pattern: {standard.pattern}"
                }
        
        # Additional checks based on standard category
        if standard.category == "logging":
            if "logger" not in code.lower() and "log" not in code.lower():
                return {
                    "compliant": False,
                    "suggestion": "Add logging statements"
                }
        
        if standard.category == "error_handling":
            if "try" not in code and "catch" not in code and "except" not in code:
                return {
                    "compliant": False,
                    "suggestion": "Add proper error handling"
                }
        
        return {"compliant": True}
    
    def _check_compliance_rule(
        self,
        code: str,
        rule: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Check compliance rule"""
        if pattern := rule.get("pattern"):
            if re.search(pattern, code, re.IGNORECASE):
                # Found potential violation
                return {
                    "compliant": False,
                    "suggestion": f"Review for {rule['description']}"
                }
        
        return {"compliant": True}
    
    def _add_hartford_headers(
        self,
        code: str,
        language: str,
        security_level: SecurityClassification
    ) -> str:
        """Add Hartford headers to code"""
        from datetime import datetime
        
        header = self.templates["file_header"].format(
            module_name="ADAM Generated Module",
            date=datetime.now().strftime("%Y-%m-%d"),
            classification=security_level.value.upper()
        )
        
        # Adjust comment style based on language
        if language == "python":
            header = header.replace("/*", '"""').replace("*/", '"""')
            header = header.replace(" *", "")
        
        return header + "\n" + code
    
    def _add_security_patterns(self, code: str, language: str) -> str:
        """Add security patterns to code"""
        # Add security imports and patterns based on language
        if language == "java":
            security_imports = """
import com.hartford.security.*;
import com.hartford.audit.*;
import com.hartford.validation.*;
"""
            return security_imports + "\n" + code
        
        elif language == "python":
            security_imports = """
from hartford.security import validate_input, encrypt_data
from hartford.audit import audit_log
from hartford.validation import sanitize
"""
            return security_imports + "\n" + code
        
        return code
    
    def _add_compliance_patterns(
        self,
        code: str,
        language: str,
        requirement: str
    ) -> str:
        """Add compliance patterns to code"""
        # Add compliance-specific patterns
        if requirement.lower() == "sox":
            if language == "java":
                code = "@SOXCompliant\n" + code
        elif requirement.lower() == "pci":
            if language == "java":
                code = "@PCICompliant\n" + code
        
        return code
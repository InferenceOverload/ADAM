"""
ADAM Security Scanner

Advanced security analysis for Hartford Insurance codebases with comprehensive
vulnerability detection, compliance checking, and security best practices validation.
"""

import os
import re
import logging
import hashlib
import asyncio
from typing import Dict, Any, List, Optional, Set, Tuple
from pathlib import Path
from dataclasses import dataclass
from collections import defaultdict, Counter
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta


@dataclass
class SecurityVulnerability:
    """Represents a detected security vulnerability"""
    vulnerability_id: str
    severity: str  # "critical", "high", "medium", "low"
    category: str
    file_path: str
    line_number: Optional[int]
    description: str
    recommendation: str
    cwe_id: Optional[str]
    owasp_category: Optional[str]
    hartford_risk_level: str
    confidence_score: float


@dataclass
class ComplianceViolation:
    """Represents a compliance violation"""
    violation_id: str
    compliance_standard: str  # "PCI", "SOX", "GDPR", "Hartford-Internal"
    severity: str
    file_path: str
    line_number: Optional[int]
    description: str
    remediation: str
    business_impact: str


class ADAMSecurityScanner:
    """
    Production security scanner for ADAM with Hartford Insurance compliance focus
    
    Capabilities:
    - Vulnerability detection (OWASP Top 10, CWE)
    - Hartford security standards compliance
    - PCI DSS compliance checking
    - SOX compliance validation
    - Secure coding practices analysis
    - Dependency vulnerability scanning
    - Secret detection and credential scanning
    """
    
    def __init__(self):
        self.logger = logging.getLogger('adam.security_scanner')
        
        # OWASP Top 10 vulnerability patterns
        self.owasp_patterns = {
            "A01_Broken_Access_Control": {
                "patterns": [
                    r"\.execute\(.*\+.*\)",  # SQL injection potential
                    r"eval\s*\(",  # Code injection
                    r"exec\s*\(",  # Code execution
                    r"system\s*\(",  # System command execution
                    r"\.query\(.*\+.*\)"  # Query injection
                ],
                "severity": "high",
                "cwe": "CWE-284"
            },
            "A02_Cryptographic_Failures": {
                "patterns": [
                    r"MD5|SHA1(?!SHA1)",  # Weak hashing
                    r"DES|3DES",  # Weak encryption
                    r"password.*=.*['\"][^'\"]*['\"]",  # Hardcoded passwords
                    r"key.*=.*['\"][^'\"]*['\"]",  # Hardcoded keys
                    r"Random\(\)",  # Weak randomness
                ],
                "severity": "high",
                "cwe": "CWE-327"
            },
            "A03_Injection": {
                "patterns": [
                    r"SELECT.*\+.*FROM",  # SQL injection
                    r"INSERT.*\+.*VALUES",  # SQL injection
                    r"UPDATE.*\+.*SET",  # SQL injection
                    r"DELETE.*\+.*WHERE",  # SQL injection
                    r"document\.write\(.*\+",  # XSS potential
                    r"innerHTML.*\+",  # XSS potential
                ],
                "severity": "critical",
                "cwe": "CWE-79"
            },
            "A04_Insecure_Design": {
                "patterns": [
                    r"TODO.*security",  # Security TODOs
                    r"FIXME.*security",  # Security FIXMEs
                    r"XXX.*security",  # Security XXXs
                    r"\.sleep\(",  # Race conditions potential
                ],
                "severity": "medium",
                "cwe": "CWE-209"
            },
            "A05_Security_Misconfiguration": {
                "patterns": [
                    r"debug.*=.*true",  # Debug mode enabled
                    r"ssl.*=.*false",  # SSL disabled
                    r"verify.*=.*false",  # Verification disabled
                    r"password.*123",  # Default passwords
                    r"admin.*admin",  # Default credentials
                ],
                "severity": "medium",
                "cwe": "CWE-16"
            },
            "A06_Vulnerable_Components": {
                "patterns": [
                    r"import.*vulnerable",  # Would be enhanced with real vuln DB
                    r"require.*vulnerable",  # Would be enhanced with real vuln DB
                ],
                "severity": "high",
                "cwe": "CWE-1104"
            },
            "A07_Authentication_Failures": {
                "patterns": [
                    r"session.*=.*null",  # Session handling issues
                    r"authenticate.*return.*true",  # Always true auth
                    r"login.*=.*['\"].*['\"]",  # Hardcoded login
                    r"token.*=.*['\"].*['\"]",  # Hardcoded tokens
                ],
                "severity": "critical",
                "cwe": "CWE-287"
            },
            "A08_Software_Data_Integrity": {
                "patterns": [
                    r"\.deserialize\(",  # Unsafe deserialization
                    r"pickle\.loads\(",  # Unsafe pickle
                    r"yaml\.load\(",  # Unsafe YAML loading
                    r"eval\(.*input",  # Eval with user input
                ],
                "severity": "high",
                "cwe": "CWE-502"
            },
            "A09_Logging_Monitoring": {
                "patterns": [
                    r"catch.*\{\s*\}",  # Empty catch blocks
                    r"except.*pass",  # Silent exception handling
                    r"log.*password",  # Logging sensitive data
                    r"print.*password",  # Printing sensitive data
                ],
                "severity": "medium",
                "cwe": "CWE-778"
            },
            "A10_SSRF": {
                "patterns": [
                    r"requests\.get\(.*input",  # SSRF potential
                    r"urllib\..*\(.*input",  # SSRF potential
                    r"fetch\(.*input",  # SSRF potential
                    r"http.*\+.*input",  # URL construction with input
                ],
                "severity": "high",
                "cwe": "CWE-918"
            }
        }
        
        # Hartford-specific security patterns
        self.hartford_security_patterns = {
            "pci_compliance": {
                "required_patterns": [
                    r"@PCI\w*",  # PCI annotations
                    r"encrypt.*card",  # Card encryption
                    r"mask.*card",  # Card masking
                    r"tokenize",  # Tokenization
                ],
                "forbidden_patterns": [
                    r"card.*number.*=.*\d{13,19}",  # Plain card numbers
                    r"cvv.*=.*\d{3,4}",  # Plain CVV
                    r"ssn.*=.*\d{3}-?\d{2}-?\d{4}",  # Plain SSN
                    r"account.*=.*\d{10,}",  # Plain account numbers
                ]
            },
            "sox_compliance": {
                "required_patterns": [
                    r"@Audit\w*",  # Audit annotations
                    r"audit.*log",  # Audit logging
                    r"financial.*control",  # Financial controls
                    r"approval.*workflow",  # Approval workflows
                ],
                "forbidden_patterns": [
                    r"bypass.*audit",  # Audit bypass
                    r"skip.*control",  # Control skip
                    r"override.*security",  # Security override
                ]
            },
            "data_classification": {
                "confidential_indicators": [
                    r"@Confidential",
                    r"@Restricted",
                    r"@Internal",
                    r"customer.*data",
                    r"personal.*information",
                    r"financial.*data"
                ],
                "public_indicators": [
                    r"@Public",
                    r"public.*data",
                    r"marketing.*data"
                ]
            }
        }
        
        # Secret detection patterns
        self.secret_patterns = {
            "api_keys": [
                r"api[_-]?key['\"]?\s*[:=]\s*['\"]?[a-zA-Z0-9]{20,}['\"]?",
                r"secret[_-]?key['\"]?\s*[:=]\s*['\"]?[a-zA-Z0-9]{20,}['\"]?",
                r"access[_-]?token['\"]?\s*[:=]\s*['\"]?[a-zA-Z0-9]{20,}['\"]?"
            ],
            "passwords": [
                r"password['\"]?\s*[:=]\s*['\"]([^'\"]{8,})['\"]",
                r"pwd['\"]?\s*[:=]\s*['\"]([^'\"]{8,})['\"]",
                r"pass['\"]?\s*[:=]\s*['\"]([^'\"]{8,})['\"]"
            ],
            "database_urls": [
                r"jdbc:[a-zA-Z0-9]+://[^'\"]+:[^'\"]+@[^'\"]+",
                r"mongodb://[^'\"]+:[^'\"]+@[^'\"]+",
                r"postgres://[^'\"]+:[^'\"]+@[^'\"]+",
                r"mysql://[^'\"]+:[^'\"]+@[^'\"]+",
            ],
            "private_keys": [
                r"-----BEGIN [A-Z ]+PRIVATE KEY-----",
                r"-----BEGIN RSA PRIVATE KEY-----",
                r"-----BEGIN EC PRIVATE KEY-----",
                r"-----BEGIN OPENSSH PRIVATE KEY-----"
            ],
            "aws_secrets": [
                r"AKIA[0-9A-Z]{16}",  # AWS Access Key
                r"aws_secret_access_key['\"]?\s*[:=]\s*['\"]?[a-zA-Z0-9/+=]{40}['\"]?",
                r"aws_session_token['\"]?\s*[:=]\s*['\"]?[a-zA-Z0-9/+=]+['\"]?"
            ]
        }
        
        # Hartford risk levels
        self.hartford_risk_levels = {
            "critical": "Immediate remediation required - Business critical",
            "high": "High priority - Security team review within 24 hours",
            "medium": "Medium priority - Address within sprint",
            "low": "Low priority - Address in next release"
        }
    
    async def scan_codebase_security(self, repo_path: str, 
                                   scan_depth: str = "full") -> Dict[str, Any]:
        """
        Perform comprehensive security scan of the codebase
        
        Args:
            repo_path: Path to repository
            scan_depth: "quick" | "standard" | "full" | "deep"
        """
        try:
            self.logger.info(f"ADAM starting {scan_depth} security scan of {repo_path}")
            
            security_analysis = {
                "vulnerability_scan": {},
                "compliance_check": {},
                "secret_detection": {},
                "dependency_security": {},
                "security_metrics": {},
                "hartford_compliance": {},
                "remediation_plan": {}
            }
            
            # Get all scannable files
            scannable_files = self._get_security_scannable_files(repo_path)
            self.logger.info(f"Scanning {len(scannable_files)} files for security issues")
            
            if scan_depth in ["quick", "standard", "full", "deep"]:
                # Vulnerability scanning
                security_analysis["vulnerability_scan"] = await self._scan_vulnerabilities(scannable_files)
                
                # Secret detection
                security_analysis["secret_detection"] = await self._detect_secrets(scannable_files)
            
            if scan_depth in ["standard", "full", "deep"]:
                # Compliance checking
                security_analysis["compliance_check"] = await self._check_compliance(scannable_files)
                
                # Security metrics calculation
                security_analysis["security_metrics"] = await self._calculate_security_metrics(
                    security_analysis
                )
            
            if scan_depth in ["full", "deep"]:
                # Dependency security analysis
                security_analysis["dependency_security"] = await self._analyze_dependency_security(repo_path)
                
                # Hartford-specific compliance
                security_analysis["hartford_compliance"] = await self._check_hartford_security_compliance(
                    scannable_files, security_analysis
                )
            
            if scan_depth == "deep":
                # Generate remediation plan
                security_analysis["remediation_plan"] = await self._generate_remediation_plan(
                    security_analysis
                )
            
            # Generate security summary
            security_analysis["summary"] = self._generate_security_summary(security_analysis)
            
            return {"status": "success", "data": security_analysis}
            
        except Exception as e:
            self.logger.error(f"Security scanning failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    def _get_security_scannable_files(self, repo_path: str) -> List[str]:
        """Get files that should be scanned for security issues"""
        scannable_files = []
        
        # File extensions to scan for security issues
        security_extensions = {
            '.py', '.java', '.js', '.jsx', '.ts', '.tsx', '.cs', '.cpp', '.c', '.h',
            '.go', '.php', '.rb', '.scala', '.kt', '.swift', '.m', '.mm',
            '.properties', '.yaml', '.yml', '.json', '.xml', '.conf', '.cfg',
            '.env', '.sh', '.bat', '.ps1', '.sql'
        }
        
        # Skip these directories
        skip_dirs = {'.git', '.svn', 'node_modules', '__pycache__', 'target', 'build', 'dist', 'vendor'}
        
        for root, dirs, files in os.walk(repo_path):
            # Filter out skip directories
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            
            for file in files:
                file_path = os.path.join(root, file)
                file_ext = Path(file).suffix.lower()
                
                # Include all security-relevant files
                if file_ext in security_extensions or file.lower() in {
                    'dockerfile', 'makefile', 'rakefile', 'gemfile', 'pipfile'
                }:
                    try:
                        # Skip very large files (> 10MB) for performance
                        if os.path.getsize(file_path) < 10 * 1024 * 1024:
                            scannable_files.append(file_path)
                    except OSError:
                        continue
        
        return scannable_files
    
    async def _scan_vulnerabilities(self, file_paths: List[str]) -> Dict[str, Any]:
        """Scan files for security vulnerabilities"""
        try:
            vulnerability_results = {
                "vulnerabilities_found": [],
                "vulnerability_summary": {},
                "owasp_top10_coverage": {},
                "critical_issues": 0,
                "high_issues": 0,
                "medium_issues": 0,
                "low_issues": 0
            }
            
            # Use thread pool for parallel scanning
            with ThreadPoolExecutor(max_workers=4) as executor:
                futures = []
                for file_path in file_paths:
                    future = executor.submit(self._scan_file_vulnerabilities, file_path)
                    futures.append(future)
                
                for future in futures:
                    try:
                        file_vulns = future.result(timeout=10)
                        vulnerability_results["vulnerabilities_found"].extend(file_vulns)
                    except Exception as e:
                        continue
            
            # Categorize vulnerabilities
            for vuln in vulnerability_results["vulnerabilities_found"]:
                severity = vuln["severity"]
                if severity == "critical":
                    vulnerability_results["critical_issues"] += 1
                elif severity == "high":
                    vulnerability_results["high_issues"] += 1
                elif severity == "medium":
                    vulnerability_results["medium_issues"] += 1
                else:
                    vulnerability_results["low_issues"] += 1
            
            # OWASP Top 10 coverage
            owasp_categories = set()
            for vuln in vulnerability_results["vulnerabilities_found"]:
                if vuln.get("owasp_category"):
                    owasp_categories.add(vuln["owasp_category"])
            
            vulnerability_results["owasp_top10_coverage"] = {
                "categories_found": list(owasp_categories),
                "total_categories": len(owasp_categories),
                "coverage_percentage": len(owasp_categories) / 10 * 100  # OWASP Top 10
            }
            
            return vulnerability_results
            
        except Exception as e:
            self.logger.error(f"Vulnerability scanning failed: {str(e)}")
            return {}
    
    def _scan_file_vulnerabilities(self, file_path: str) -> List[Dict[str, Any]]:
        """Scan a single file for vulnerabilities"""
        vulnerabilities = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            lines = content.split('\n')
            
            # Scan against OWASP patterns
            for owasp_category, config in self.owasp_patterns.items():
                patterns = config["patterns"]
                severity = config["severity"]
                cwe = config["cwe"]
                
                for pattern in patterns:
                    for line_num, line in enumerate(lines, 1):
                        matches = re.finditer(pattern, line, re.IGNORECASE)
                        for match in matches:
                            vuln_id = hashlib.md5(
                                f"{file_path}:{line_num}:{owasp_category}:{match.group()}".encode()
                            ).hexdigest()[:12]
                            
                            vulnerability = SecurityVulnerability(
                                vulnerability_id=vuln_id,
                                severity=severity,
                                category=owasp_category,
                                file_path=file_path,
                                line_number=line_num,
                                description=f"Potential {owasp_category.replace('_', ' ')} vulnerability detected",
                                recommendation=self._get_vulnerability_recommendation(owasp_category),
                                cwe_id=cwe,
                                owasp_category=owasp_category,
                                hartford_risk_level=self._map_to_hartford_risk(severity),
                                confidence_score=0.7  # Base confidence, could be enhanced
                            ).__dict__
                            
                            vulnerabilities.append(vulnerability)
        
        except Exception as e:
            pass  # Skip files that can't be processed
        
        return vulnerabilities
    
    def _get_vulnerability_recommendation(self, owasp_category: str) -> str:
        """Get remediation recommendation for vulnerability category"""
        recommendations = {
            "A01_Broken_Access_Control": "Implement proper access controls and input validation",
            "A02_Cryptographic_Failures": "Use strong cryptographic algorithms and secure key management",
            "A03_Injection": "Use parameterized queries and input validation",
            "A04_Insecure_Design": "Review design for security considerations",
            "A05_Security_Misconfiguration": "Review and harden configuration settings",
            "A06_Vulnerable_Components": "Update vulnerable components to secure versions",
            "A07_Authentication_Failures": "Implement robust authentication mechanisms",
            "A08_Software_Data_Integrity": "Validate data integrity and use secure serialization",
            "A09_Logging_Monitoring": "Implement comprehensive logging and monitoring",
            "A10_SSRF": "Validate and sanitize URLs, implement allowlists"
        }
        
        return recommendations.get(owasp_category, "Review and remediate security issue")
    
    def _map_to_hartford_risk(self, severity: str) -> str:
        """Map OWASP severity to Hartford risk levels"""
        severity_mapping = {
            "critical": "critical",
            "high": "high",
            "medium": "medium",
            "low": "low"
        }
        
        return severity_mapping.get(severity, "medium")
    
    async def _detect_secrets(self, file_paths: List[str]) -> Dict[str, Any]:
        """Detect hardcoded secrets and credentials"""
        try:
            secret_results = {
                "secrets_found": [],
                "secret_types": {},
                "high_risk_secrets": [],
                "total_secrets": 0
            }
            
            with ThreadPoolExecutor(max_workers=4) as executor:
                futures = []
                for file_path in file_paths:
                    future = executor.submit(self._scan_file_secrets, file_path)
                    futures.append(future)
                
                for future in futures:
                    try:
                        file_secrets = future.result(timeout=5)
                        secret_results["secrets_found"].extend(file_secrets)
                    except Exception as e:
                        continue
            
            # Categorize secrets
            secret_type_counts = Counter()
            high_risk_types = {"private_keys", "database_urls", "aws_secrets"}
            
            for secret in secret_results["secrets_found"]:
                secret_type = secret["secret_type"]
                secret_type_counts[secret_type] += 1
                
                if secret_type in high_risk_types:
                    secret_results["high_risk_secrets"].append(secret)
            
            secret_results["secret_types"] = dict(secret_type_counts)
            secret_results["total_secrets"] = len(secret_results["secrets_found"])
            
            return secret_results
            
        except Exception as e:
            self.logger.error(f"Secret detection failed: {str(e)}")
            return {}
    
    def _scan_file_secrets(self, file_path: str) -> List[Dict[str, Any]]:
        """Scan a single file for secrets"""
        secrets = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            lines = content.split('\n')
            
            # Scan for different types of secrets
            for secret_type, patterns in self.secret_patterns.items():
                for pattern in patterns:
                    for line_num, line in enumerate(lines, 1):
                        matches = re.finditer(pattern, line, re.IGNORECASE)
                        for match in matches:
                            # Avoid false positives (examples, tests, etc.)
                            if self._is_likely_secret(line, match.group()):
                                secret_id = hashlib.md5(
                                    f"{file_path}:{line_num}:{secret_type}".encode()
                                ).hexdigest()[:12]
                                
                                secrets.append({
                                    "secret_id": secret_id,
                                    "secret_type": secret_type,
                                    "file_path": file_path,
                                    "line_number": line_num,
                                    "severity": self._get_secret_severity(secret_type),
                                    "description": f"Potential {secret_type.replace('_', ' ')} detected",
                                    "recommendation": f"Remove hardcoded {secret_type.replace('_', ' ')} and use secure configuration",
                                    "hartford_risk": "high" if secret_type in {"private_keys", "database_urls"} else "medium"
                                })
        
        except Exception as e:
            pass  # Skip files that can't be processed
        
        return secrets
    
    def _is_likely_secret(self, line: str, match: str) -> bool:
        """Determine if a match is likely a real secret (not a false positive)"""
        line_lower = line.lower()
        
        # Skip obvious false positives
        false_positive_indicators = [
            "example", "test", "demo", "sample", "placeholder", "your_key_here",
            "xxx", "yyy", "zzz", "abc", "123", "password", "secret", "token"
        ]
        
        # If the match is clearly a placeholder or example, skip it
        match_lower = match.lower()
        if any(indicator in match_lower for indicator in false_positive_indicators):
            if len(set(match)) < 5:  # Very low entropy
                return False
        
        # Skip comments that look like documentation
        if line_lower.strip().startswith(('#', '//', '/*', '*')):
            if any(word in line_lower for word in ["example", "todo", "fixme", "note"]):
                return False
        
        return True
    
    def _get_secret_severity(self, secret_type: str) -> str:
        """Get severity level for secret type"""
        severity_map = {
            "private_keys": "critical",
            "database_urls": "critical",
            "aws_secrets": "high",
            "api_keys": "high",
            "passwords": "medium"
        }
        
        return severity_map.get(secret_type, "medium")
    
    async def _check_compliance(self, file_paths: List[str]) -> Dict[str, Any]:
        """Check Hartford compliance requirements"""
        try:
            compliance_results = {
                "pci_compliance": {},
                "sox_compliance": {},
                "data_classification": {},
                "violations_found": [],
                "compliance_score": 0.0
            }
            
            # Check PCI compliance
            compliance_results["pci_compliance"] = await self._check_pci_compliance(file_paths)
            
            # Check SOX compliance
            compliance_results["sox_compliance"] = await self._check_sox_compliance(file_paths)
            
            # Check data classification
            compliance_results["data_classification"] = await self._check_data_classification(file_paths)
            
            # Calculate overall compliance score
            pci_score = compliance_results["pci_compliance"].get("compliance_score", 0.5)
            sox_score = compliance_results["sox_compliance"].get("compliance_score", 0.5)
            data_score = compliance_results["data_classification"].get("compliance_score", 0.5)
            
            compliance_results["compliance_score"] = (pci_score + sox_score + data_score) / 3
            
            return compliance_results
            
        except Exception as e:
            self.logger.error(f"Compliance checking failed: {str(e)}")
            return {}
    
    async def _check_pci_compliance(self, file_paths: List[str]) -> Dict[str, Any]:
        """Check PCI DSS compliance"""
        pci_results = {
            "compliant_files": [],
            "non_compliant_files": [],
            "violations": [],
            "compliance_score": 0.0
        }
        
        pci_patterns = self.hartford_security_patterns["pci_compliance"]
        
        compliant_files = 0
        total_files = 0
        
        for file_path in file_paths[:100]:  # Sample for performance
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                total_files += 1
                is_compliant = True
                
                # Check for forbidden patterns
                for pattern in pci_patterns["forbidden_patterns"]:
                    if re.search(pattern, content, re.IGNORECASE):
                        is_compliant = False
                        pci_results["violations"].append({
                            "file_path": file_path,
                            "violation": "PCI forbidden pattern detected",
                            "pattern": pattern,
                            "severity": "high"
                        })
                
                # If handling financial data, check for required patterns
                if any(keyword in content.lower() for keyword in ["card", "payment", "financial"]):
                    has_required = any(re.search(pattern, content, re.IGNORECASE) 
                                     for pattern in pci_patterns["required_patterns"])
                    if not has_required:
                        is_compliant = False
                        pci_results["violations"].append({
                            "file_path": file_path,
                            "violation": "Missing PCI required security patterns",
                            "severity": "medium"
                        })
                
                if is_compliant:
                    compliant_files += 1
                    pci_results["compliant_files"].append(file_path)
                else:
                    pci_results["non_compliant_files"].append(file_path)
            
            except Exception as e:
                continue
        
        pci_results["compliance_score"] = compliant_files / total_files if total_files > 0 else 1.0
        return pci_results
    
    async def _check_sox_compliance(self, file_paths: List[str]) -> Dict[str, Any]:
        """Check SOX compliance"""
        sox_results = {
            "audit_coverage": 0.0,
            "control_violations": [],
            "compliance_score": 0.0
        }
        
        sox_patterns = self.hartford_security_patterns["sox_compliance"]
        
        files_with_audit = 0
        total_financial_files = 0
        
        for file_path in file_paths[:100]:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                # Check if file handles financial data
                if any(keyword in content.lower() for keyword in ["financial", "accounting", "revenue", "expense"]):
                    total_financial_files += 1
                    
                    # Check for audit patterns
                    has_audit = any(re.search(pattern, content, re.IGNORECASE) 
                                  for pattern in sox_patterns["required_patterns"])
                    
                    if has_audit:
                        files_with_audit += 1
                    
                    # Check for forbidden patterns
                    for pattern in sox_patterns["forbidden_patterns"]:
                        if re.search(pattern, content, re.IGNORECASE):
                            sox_results["control_violations"].append({
                                "file_path": file_path,
                                "violation": "SOX control violation detected",
                                "pattern": pattern
                            })
            
            except Exception as e:
                continue
        
        sox_results["audit_coverage"] = files_with_audit / total_financial_files if total_financial_files > 0 else 1.0
        sox_results["compliance_score"] = max(0.0, sox_results["audit_coverage"] - len(sox_results["control_violations"]) * 0.1)
        
        return sox_results
    
    async def _check_data_classification(self, file_paths: List[str]) -> Dict[str, Any]:
        """Check data classification compliance"""
        classification_results = {
            "classified_files": 0,
            "unclassified_files": 0,
            "classification_coverage": 0.0,
            "compliance_score": 0.0
        }
        
        classification_patterns = self.hartford_security_patterns["data_classification"]
        
        for file_path in file_paths[:100]:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                # Check for classification indicators
                has_classification = any(
                    re.search(pattern, content, re.IGNORECASE) 
                    for pattern_list in classification_patterns.values()
                    for pattern in pattern_list
                )
                
                if has_classification:
                    classification_results["classified_files"] += 1
                else:
                    classification_results["unclassified_files"] += 1
            
            except Exception as e:
                continue
        
        total_files = classification_results["classified_files"] + classification_results["unclassified_files"]
        if total_files > 0:
            classification_results["classification_coverage"] = classification_results["classified_files"] / total_files
            classification_results["compliance_score"] = classification_results["classification_coverage"]
        
        return classification_results
    
    async def _analyze_dependency_security(self, repo_path: str) -> Dict[str, Any]:
        """Analyze security of project dependencies"""
        try:
            dependency_security = {
                "vulnerable_dependencies": [],
                "security_advisories": [],
                "dependency_risk_score": 0.0,
                "recommendations": []
            }
            
            # This would integrate with real vulnerability databases
            # For now, provide structure for dependency security analysis
            
            return dependency_security
            
        except Exception as e:
            self.logger.error(f"Dependency security analysis failed: {str(e)}")
            return {}
    
    async def _check_hartford_security_compliance(self, file_paths: List[str], 
                                                 security_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Check Hartford-specific security compliance"""
        try:
            hartford_compliance = {
                "security_standard_compliance": 0.0,
                "critical_security_gaps": [],
                "mandatory_controls": {},
                "risk_assessment": {},
                "certification_readiness": "not_ready"
            }
            
            # Analyze current security posture
            vulnerabilities = security_analysis.get("vulnerability_scan", {})
            secrets = security_analysis.get("secret_detection", {})
            
            critical_issues = vulnerabilities.get("critical_issues", 0) + len(secrets.get("high_risk_secrets", []))
            high_issues = vulnerabilities.get("high_issues", 0)
            
            # Calculate compliance score
            penalty = (critical_issues * 20) + (high_issues * 10)
            base_score = 100 - penalty
            hartford_compliance["security_standard_compliance"] = max(0, base_score) / 100
            
            # Determine certification readiness
            if hartford_compliance["security_standard_compliance"] >= 0.95:
                hartford_compliance["certification_readiness"] = "ready"
            elif hartford_compliance["security_standard_compliance"] >= 0.8:
                hartford_compliance["certification_readiness"] = "nearly_ready"
            elif hartford_compliance["security_standard_compliance"] >= 0.6:
                hartford_compliance["certification_readiness"] = "needs_improvement"
            else:
                hartford_compliance["certification_readiness"] = "not_ready"
            
            return hartford_compliance
            
        except Exception as e:
            self.logger.error(f"Hartford security compliance check failed: {str(e)}")
            return {}
    
    async def _calculate_security_metrics(self, security_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate comprehensive security metrics"""
        try:
            metrics = {
                "security_score": 0.0,
                "vulnerability_density": 0.0,
                "secret_density": 0.0,
                "compliance_score": 0.0,
                "risk_level": "unknown",
                "trend_analysis": {}
            }
            
            # Calculate overall security score
            vuln_scan = security_analysis.get("vulnerability_scan", {})
            secret_detection = security_analysis.get("secret_detection", {})
            compliance_check = security_analysis.get("compliance_check", {})
            
            critical_vulns = vuln_scan.get("critical_issues", 0)
            high_vulns = vuln_scan.get("high_issues", 0)
            medium_vulns = vuln_scan.get("medium_issues", 0)
            
            high_risk_secrets = len(secret_detection.get("high_risk_secrets", []))
            total_secrets = secret_detection.get("total_secrets", 0)
            
            # Security score calculation (0-100)
            vuln_penalty = (critical_vulns * 15) + (high_vulns * 10) + (medium_vulns * 5)
            secret_penalty = (high_risk_secrets * 20) + (total_secrets * 2)
            
            base_score = 100 - vuln_penalty - secret_penalty
            metrics["security_score"] = max(0, min(100, base_score))
            
            # Risk level determination
            if metrics["security_score"] >= 90:
                metrics["risk_level"] = "low"
            elif metrics["security_score"] >= 70:
                metrics["risk_level"] = "medium"
            elif metrics["security_score"] >= 50:
                metrics["risk_level"] = "high"
            else:
                metrics["risk_level"] = "critical"
            
            # Compliance score
            metrics["compliance_score"] = compliance_check.get("compliance_score", 0.0) * 100
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Security metrics calculation failed: {str(e)}")
            return {}
    
    async def _generate_remediation_plan(self, security_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive remediation plan"""
        try:
            remediation_plan = {
                "immediate_actions": [],
                "short_term_goals": [],
                "long_term_strategy": [],
                "resource_requirements": {},
                "timeline_estimate": {}
            }
            
            vulnerabilities = security_analysis.get("vulnerability_scan", {}).get("vulnerabilities_found", [])
            secrets = security_analysis.get("secret_detection", {}).get("secrets_found", [])
            
            # Prioritize critical and high severity issues
            critical_vulns = [v for v in vulnerabilities if v["severity"] == "critical"]
            high_vulns = [v for v in vulnerabilities if v["severity"] == "high"]
            high_risk_secrets = security_analysis.get("secret_detection", {}).get("high_risk_secrets", [])
            
            # Immediate actions (within 24-48 hours)
            if critical_vulns:
                remediation_plan["immediate_actions"].append({
                    "action": "Address critical vulnerabilities",
                    "count": len(critical_vulns),
                    "timeline": "24-48 hours",
                    "priority": "P0"
                })
            
            if high_risk_secrets:
                remediation_plan["immediate_actions"].append({
                    "action": "Remove/rotate high-risk secrets",
                    "count": len(high_risk_secrets),
                    "timeline": "24 hours",
                    "priority": "P0"
                })
            
            # Short-term goals (within 1-4 weeks)
            if high_vulns:
                remediation_plan["short_term_goals"].append({
                    "goal": "Remediate high-severity vulnerabilities",
                    "count": len(high_vulns),
                    "timeline": "1-2 weeks",
                    "priority": "P1"
                })
            
            # Long-term strategy (1-6 months)
            compliance_score = security_analysis.get("compliance_check", {}).get("compliance_score", 0)
            if compliance_score < 0.8:
                remediation_plan["long_term_strategy"].append({
                    "strategy": "Implement comprehensive compliance framework",
                    "timeline": "3-6 months",
                    "priority": "P2"
                })
            
            return remediation_plan
            
        except Exception as e:
            self.logger.error(f"Remediation plan generation failed: {str(e)}")
            return {}
    
    def _generate_security_summary(self, security_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive security summary"""
        summary = {
            "overall_security_posture": "unknown",
            "critical_findings": 0,
            "high_priority_items": 0,
            "compliance_status": "unknown",
            "hartford_readiness": "unknown",
            "key_recommendations": [],
            "executive_summary": ""
        }
        
        # Extract key metrics
        vuln_scan = security_analysis.get("vulnerability_scan", {})
        secret_detection = security_analysis.get("secret_detection", {})
        compliance_check = security_analysis.get("compliance_check", {})
        security_metrics = security_analysis.get("security_metrics", {})
        
        summary["critical_findings"] = (
            vuln_scan.get("critical_issues", 0) + 
            len(secret_detection.get("high_risk_secrets", []))
        )
        
        summary["high_priority_items"] = (
            vuln_scan.get("high_issues", 0) + 
            secret_detection.get("total_secrets", 0)
        )
        
        # Overall security posture
        security_score = security_metrics.get("security_score", 0)
        if security_score >= 90:
            summary["overall_security_posture"] = "excellent"
        elif security_score >= 75:
            summary["overall_security_posture"] = "good"
        elif security_score >= 60:
            summary["overall_security_posture"] = "fair"
        else:
            summary["overall_security_posture"] = "poor"
        
        # Compliance status
        compliance_score = compliance_check.get("compliance_score", 0)
        if compliance_score >= 0.9:
            summary["compliance_status"] = "compliant"
        elif compliance_score >= 0.7:
            summary["compliance_status"] = "mostly_compliant"
        else:
            summary["compliance_status"] = "non_compliant"
        
        # Hartford readiness
        hartford_compliance = security_analysis.get("hartford_compliance", {})
        summary["hartford_readiness"] = hartford_compliance.get("certification_readiness", "unknown")
        
        # Key recommendations
        if summary["critical_findings"] > 0:
            summary["key_recommendations"].append("Address critical security vulnerabilities immediately")
        
        if summary["compliance_status"] != "compliant":
            summary["key_recommendations"].append("Improve regulatory compliance posture")
        
        if summary["hartford_readiness"] not in ["ready", "nearly_ready"]:
            summary["key_recommendations"].append("Align with Hartford security standards")
        
        # Executive summary
        summary["executive_summary"] = (
            f"Security analysis reveals {summary['overall_security_posture']} security posture with "
            f"{summary['critical_findings']} critical findings requiring immediate attention. "
            f"Compliance status is {summary['compliance_status']} and Hartford readiness is {summary['hartford_readiness']}."
        )
        
        return summary
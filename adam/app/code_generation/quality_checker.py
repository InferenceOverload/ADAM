"""
Code Quality Checker for ADAM
Ensures generated code meets Hartford Insurance quality standards
"""

import re
import ast
import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class QualityMetric(Enum):
    """Quality metrics"""
    COMPLEXITY = "complexity"
    MAINTAINABILITY = "maintainability"
    READABILITY = "readability"
    SECURITY = "security"
    PERFORMANCE = "performance"
    TEST_COVERAGE = "test_coverage"

@dataclass
class QualityIssue:
    """Quality issue definition"""
    metric: QualityMetric
    severity: str  # "error", "warning", "info"
    message: str
    line: Optional[int] = None
    suggestion: Optional[str] = None

class CodeQualityChecker:
    """
    Comprehensive code quality checker
    Validates generated code against Hartford standards
    """
    
    def __init__(self):
        """Initialize quality checker"""
        self.thresholds = self._load_thresholds()
        self.patterns = self._load_patterns()
        self.metrics = {}
        logger.info("Code quality checker initialized")
    
    def _load_thresholds(self) -> Dict[str, float]:
        """Load Hartford quality thresholds"""
        return {
            "max_complexity": 10,  # Cyclomatic complexity
            "max_line_length": 120,
            "max_file_length": 500,
            "max_function_length": 50,
            "max_parameters": 5,
            "min_test_coverage": 0.8,
            "min_documentation": 0.7,
            "max_nesting": 4
        }
    
    def _load_patterns(self) -> Dict[str, List[str]]:
        """Load quality check patterns"""
        return {
            "security_vulnerabilities": [
                r"eval\s*\(",  # Dangerous eval
                r"exec\s*\(",  # Dangerous exec
                r"__import__",  # Dynamic imports
                r"os\.system",  # System commands
                r"subprocess\.call\(",  # Subprocess without shell=False
                r"pickle\.loads",  # Unsafe deserialization
                r"yaml\.load\(",  # Unsafe YAML loading
                r"SQL\s*=.*%s",  # SQL injection risk
                r"password\s*=\s*['\"]",  # Hardcoded password
                r"api_key\s*=\s*['\"]",  # Hardcoded API key
            ],
            "performance_issues": [
                r"for.*for.*for",  # Triple nested loops
                r"\.append\(.*\)\s*in\s*for",  # Inefficient list building
                r"time\.sleep\(",  # Blocking sleep
                r"requests\.get\(.*timeout",  # Missing timeout
                r"open\(.*\)(?!.*with)",  # File not using context manager
            ],
            "code_smells": [
                r"except\s*:",  # Bare except
                r"except\s+Exception",  # Too broad exception
                r"print\(",  # Debug print statements
                r"TODO|FIXME|XXX",  # Unresolved todos
                r"pass\s*$",  # Empty implementation
                r"import\s+\*",  # Wildcard imports
            ],
            "hartford_violations": [
                r"(?<!com\.)hartford",  # Incorrect package naming
                r"(?<!Hartford)",  # Missing Hartford prefix
                r"(?<!@AuditLog)",  # Missing audit logging
                r"(?<!@Authorize)",  # Missing authorization
            ]
        }
    
    def check_quality(
        self,
        code: str,
        language: str,
        file_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive quality check
        
        Args:
            code: Source code to check
            language: Programming language
            file_path: Optional file path for context
        
        Returns:
            Quality check results
        """
        try:
            issues = []
            metrics = {}
            
            # Language-specific checks
            if language == "python":
                python_results = self._check_python_quality(code)
                issues.extend(python_results["issues"])
                metrics.update(python_results["metrics"])
            elif language == "java":
                java_results = self._check_java_quality(code)
                issues.extend(java_results["issues"])
                metrics.update(java_results["metrics"])
            elif language in ["javascript", "typescript"]:
                js_results = self._check_javascript_quality(code)
                issues.extend(js_results["issues"])
                metrics.update(js_results["metrics"])
            
            # Common checks for all languages
            common_results = self._check_common_quality(code)
            issues.extend(common_results["issues"])
            metrics.update(common_results["metrics"])
            
            # Security checks
            security_results = self._check_security(code)
            issues.extend(security_results["issues"])
            metrics["security_score"] = security_results["score"]
            
            # Performance checks
            performance_results = self._check_performance(code)
            issues.extend(performance_results["issues"])
            metrics["performance_score"] = performance_results["score"]
            
            # Hartford compliance checks
            compliance_results = self._check_hartford_compliance(code, language)
            issues.extend(compliance_results["issues"])
            metrics["compliance_score"] = compliance_results["score"]
            
            # Calculate overall score
            overall_score = self._calculate_overall_score(metrics, issues)
            
            return {
                "passed": overall_score >= 0.8,
                "score": overall_score,
                "metrics": metrics,
                "issues": issues,
                "suggestions": self._generate_suggestions(issues),
                "summary": self._generate_summary(metrics, issues)
            }
            
        except Exception as e:
            logger.error(f"Quality check failed: {str(e)}")
            return {
                "passed": False,
                "score": 0,
                "metrics": {},
                "issues": [QualityIssue(
                    metric=QualityMetric.MAINTAINABILITY,
                    severity="error",
                    message=f"Quality check failed: {str(e)}"
                )],
                "suggestions": [],
                "summary": "Quality check failed"
            }
    
    def _check_python_quality(self, code: str) -> Dict[str, Any]:
        """Check Python-specific quality"""
        issues = []
        metrics = {}
        
        try:
            # Parse Python AST
            tree = ast.parse(code)
            
            # Calculate complexity
            complexity = self._calculate_python_complexity(tree)
            metrics["complexity"] = complexity
            
            if complexity > self.thresholds["max_complexity"]:
                issues.append(QualityIssue(
                    metric=QualityMetric.COMPLEXITY,
                    severity="warning",
                    message=f"High cyclomatic complexity: {complexity}",
                    suggestion="Consider breaking down complex functions"
                ))
            
            # Check function lengths
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    func_length = len(node.body)
                    if func_length > self.thresholds["max_function_length"]:
                        issues.append(QualityIssue(
                            metric=QualityMetric.MAINTAINABILITY,
                            severity="warning",
                            message=f"Function '{node.name}' is too long: {func_length} lines",
                            line=node.lineno,
                            suggestion="Consider splitting into smaller functions"
                        ))
                    
                    # Check parameter count
                    param_count = len(node.args.args)
                    if param_count > self.thresholds["max_parameters"]:
                        issues.append(QualityIssue(
                            metric=QualityMetric.MAINTAINABILITY,
                            severity="warning",
                            message=f"Function '{node.name}' has too many parameters: {param_count}",
                            line=node.lineno,
                            suggestion="Consider using a configuration object"
                        ))
            
            # Check for docstrings
            doc_coverage = self._calculate_documentation_coverage(tree)
            metrics["documentation_coverage"] = doc_coverage
            
            if doc_coverage < self.thresholds["min_documentation"]:
                issues.append(QualityIssue(
                    metric=QualityMetric.READABILITY,
                    severity="warning",
                    message=f"Low documentation coverage: {doc_coverage:.1%}",
                    suggestion="Add docstrings to functions and classes"
                ))
            
        except SyntaxError as e:
            issues.append(QualityIssue(
                metric=QualityMetric.MAINTAINABILITY,
                severity="error",
                message=f"Python syntax error: {str(e)}",
                line=e.lineno
            ))
        
        return {"issues": issues, "metrics": metrics}
    
    def _check_java_quality(self, code: str) -> Dict[str, Any]:
        """Check Java-specific quality"""
        issues = []
        metrics = {}
        
        # Check for Java-specific patterns
        lines = code.split('\n')
        
        # Check class naming
        class_pattern = r"public\s+class\s+([a-z][a-zA-Z0-9]*)"
        if re.search(class_pattern, code):
            issues.append(QualityIssue(
                metric=QualityMetric.MAINTAINABILITY,
                severity="error",
                message="Class name should start with uppercase",
                suggestion="Follow Java naming conventions"
            ))
        
        # Check for proper exception handling
        try_count = code.count("try {")
        catch_count = code.count("catch (")
        if try_count > catch_count:
            issues.append(QualityIssue(
                metric=QualityMetric.MAINTAINABILITY,
                severity="warning",
                message="Missing catch blocks for try statements",
                suggestion="Add proper exception handling"
            ))
        
        # Check for Hartford annotations
        if "@AuditLog" not in code and "public" in code:
            issues.append(QualityIssue(
                metric=QualityMetric.SECURITY,
                severity="warning",
                message="Missing @AuditLog annotation",
                suggestion="Add Hartford audit logging"
            ))
        
        metrics["exception_handling"] = catch_count / max(try_count, 1)
        
        return {"issues": issues, "metrics": metrics}
    
    def _check_javascript_quality(self, code: str) -> Dict[str, Any]:
        """Check JavaScript/TypeScript quality"""
        issues = []
        metrics = {}
        
        # Check for var usage (should use const/let)
        if "var " in code:
            issues.append(QualityIssue(
                metric=QualityMetric.MAINTAINABILITY,
                severity="warning",
                message="Use const/let instead of var",
                suggestion="Replace var with const or let"
            ))
        
        # Check for console.log in production code
        console_count = code.count("console.log")
        if console_count > 0:
            issues.append(QualityIssue(
                metric=QualityMetric.MAINTAINABILITY,
                severity="info",
                message=f"Found {console_count} console.log statements",
                suggestion="Use proper logging library"
            ))
        
        # Check for async/await usage
        if "async" in code and "await" not in code:
            issues.append(QualityIssue(
                metric=QualityMetric.PERFORMANCE,
                severity="warning",
                message="Async function without await",
                suggestion="Remove async or add await"
            ))
        
        metrics["modern_syntax"] = 1.0 if "const" in code or "let" in code else 0.0
        
        return {"issues": issues, "metrics": metrics}
    
    def _check_common_quality(self, code: str) -> Dict[str, Any]:
        """Check common quality issues across languages"""
        issues = []
        metrics = {}
        
        lines = code.split('\n')
        
        # Check line length
        long_lines = [i for i, line in enumerate(lines, 1) 
                     if len(line) > self.thresholds["max_line_length"]]
        if long_lines:
            issues.append(QualityIssue(
                metric=QualityMetric.READABILITY,
                severity="warning",
                message=f"Lines exceeding {self.thresholds['max_line_length']} characters",
                line=long_lines[0],
                suggestion="Break long lines for better readability"
            ))
        
        # Check file length
        if len(lines) > self.thresholds["max_file_length"]:
            issues.append(QualityIssue(
                metric=QualityMetric.MAINTAINABILITY,
                severity="warning",
                message=f"File too long: {len(lines)} lines",
                suggestion="Consider splitting into multiple files"
            ))
        
        # Check for code smells
        for pattern_name, patterns in self.patterns["code_smells"]:
            for pattern in patterns:
                if re.search(pattern, code):
                    issues.append(QualityIssue(
                        metric=QualityMetric.MAINTAINABILITY,
                        severity="warning",
                        message=f"Code smell detected: {pattern_name}",
                        suggestion="Refactor to improve code quality"
                    ))
        
        # Calculate metrics
        metrics["file_length"] = len(lines)
        metrics["avg_line_length"] = sum(len(line) for line in lines) / max(len(lines), 1)
        
        return {"issues": issues, "metrics": metrics}
    
    def _check_security(self, code: str) -> Dict[str, Any]:
        """Check security vulnerabilities"""
        issues = []
        vulnerability_count = 0
        
        for pattern in self.patterns["security_vulnerabilities"]:
            matches = re.findall(pattern, code, re.IGNORECASE)
            if matches:
                vulnerability_count += len(matches)
                issues.append(QualityIssue(
                    metric=QualityMetric.SECURITY,
                    severity="error",
                    message=f"Security vulnerability: {pattern}",
                    suggestion="Review and fix security issue"
                ))
        
        score = 1.0 - (vulnerability_count * 0.1)
        score = max(0, score)
        
        return {"issues": issues, "score": score}
    
    def _check_performance(self, code: str) -> Dict[str, Any]:
        """Check performance issues"""
        issues = []
        performance_issue_count = 0
        
        for pattern in self.patterns["performance_issues"]:
            if re.search(pattern, code):
                performance_issue_count += 1
                issues.append(QualityIssue(
                    metric=QualityMetric.PERFORMANCE,
                    severity="warning",
                    message=f"Performance issue: {pattern}",
                    suggestion="Optimize for better performance"
                ))
        
        score = 1.0 - (performance_issue_count * 0.15)
        score = max(0, score)
        
        return {"issues": issues, "score": score}
    
    def _check_hartford_compliance(
        self,
        code: str,
        language: str
    ) -> Dict[str, Any]:
        """Check Hartford-specific compliance"""
        issues = []
        compliance_score = 1.0
        
        # Check for Hartford patterns
        if language == "java":
            if "com.hartford" not in code:
                issues.append(QualityIssue(
                    metric=QualityMetric.MAINTAINABILITY,
                    severity="error",
                    message="Missing Hartford package declaration",
                    suggestion="Use com.hartford package namespace"
                ))
                compliance_score -= 0.2
        
        # Check for required annotations
        if language in ["java", "csharp"]:
            if "@AuditLog" not in code and "public" in code:
                issues.append(QualityIssue(
                    metric=QualityMetric.SECURITY,
                    severity="warning",
                    message="Missing audit logging",
                    suggestion="Add @AuditLog annotation"
                ))
                compliance_score -= 0.1
        
        # Check for security headers
        if "Copyright" not in code and "Hartford" not in code:
            issues.append(QualityIssue(
                metric=QualityMetric.MAINTAINABILITY,
                severity="info",
                message="Missing Hartford copyright header",
                suggestion="Add Hartford copyright header"
            ))
            compliance_score -= 0.05
        
        return {"issues": issues, "score": max(0, compliance_score)}
    
    def _calculate_python_complexity(self, tree: ast.AST) -> int:
        """Calculate cyclomatic complexity for Python code"""
        complexity = 1
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.If, ast.While, ast.For)):
                complexity += 1
            elif isinstance(node, ast.ExceptHandler):
                complexity += 1
            elif isinstance(node, ast.With):
                complexity += 1
            elif isinstance(node, ast.Assert):
                complexity += 1
            elif isinstance(node, ast.BoolOp):
                complexity += len(node.values) - 1
        
        return complexity
    
    def _calculate_documentation_coverage(self, tree: ast.AST) -> float:
        """Calculate documentation coverage for Python code"""
        total_items = 0
        documented_items = 0
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                total_items += 1
                if ast.get_docstring(node):
                    documented_items += 1
        
        if total_items == 0:
            return 1.0
        
        return documented_items / total_items
    
    def _calculate_overall_score(
        self,
        metrics: Dict[str, Any],
        issues: List[QualityIssue]
    ) -> float:
        """Calculate overall quality score"""
        # Base score from metrics
        base_score = 1.0
        
        # Deduct for issues based on severity
        for issue in issues:
            if issue.severity == "error":
                base_score -= 0.1
            elif issue.severity == "warning":
                base_score -= 0.05
            elif issue.severity == "info":
                base_score -= 0.01
        
        # Factor in specific metrics
        if "security_score" in metrics:
            base_score = base_score * 0.7 + metrics["security_score"] * 0.3
        
        if "compliance_score" in metrics:
            base_score = base_score * 0.8 + metrics["compliance_score"] * 0.2
        
        return max(0, min(1, base_score))
    
    def _generate_suggestions(
        self,
        issues: List[QualityIssue]
    ) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = []
        
        # Group issues by metric
        metric_issues = {}
        for issue in issues:
            if issue.metric not in metric_issues:
                metric_issues[issue.metric] = []
            metric_issues[issue.metric].append(issue)
        
        # Generate suggestions based on issue patterns
        if QualityMetric.COMPLEXITY in metric_issues:
            suggestions.append("Consider refactoring complex functions into smaller, more focused units")
        
        if QualityMetric.SECURITY in metric_issues:
            suggestions.append("Review and address all security vulnerabilities before deployment")
        
        if QualityMetric.PERFORMANCE in metric_issues:
            suggestions.append("Optimize performance-critical sections of code")
        
        if QualityMetric.READABILITY in metric_issues:
            suggestions.append("Improve code readability with better naming and documentation")
        
        return suggestions
    
    def _generate_summary(
        self,
        metrics: Dict[str, Any],
        issues: List[QualityIssue]
    ) -> str:
        """Generate quality summary"""
        error_count = sum(1 for i in issues if i.severity == "error")
        warning_count = sum(1 for i in issues if i.severity == "warning")
        info_count = sum(1 for i in issues if i.severity == "info")
        
        summary = f"Quality Check Summary: "
        summary += f"{error_count} errors, {warning_count} warnings, {info_count} info. "
        
        if error_count == 0 and warning_count == 0:
            summary += "Code meets Hartford quality standards."
        elif error_count > 0:
            summary += "Critical issues must be addressed."
        else:
            summary += "Minor improvements recommended."
        
        return summary
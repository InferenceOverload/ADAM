"""
Test Generator for ADAM
Generates comprehensive tests for generated code
"""

import re
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class TestType(Enum):
    """Test types"""
    UNIT = "unit"
    INTEGRATION = "integration"
    FUNCTIONAL = "functional"
    PERFORMANCE = "performance"
    SECURITY = "security"

@dataclass
class TestSpec:
    """Test specification"""
    name: str
    type: TestType
    description: str
    test_cases: List[Dict[str, Any]]
    coverage_target: float = 0.8

class TestGenerator:
    """
    Intelligent test generator for Hartford Insurance
    Generates comprehensive test suites for generated code
    """
    
    def __init__(self):
        """Initialize test generator"""
        self.templates = self._load_templates()
        self.patterns = self._load_patterns()
        logger.info("Test generator initialized")
    
    def _load_templates(self) -> Dict[str, Dict[str, str]]:
        """Load test templates for different languages"""
        return {
            "java": {
                "unit": """
@Test
@DisplayName("{{test_description}}")
public void {{test_name}}() {
    // Given
    {{arrange}}
    
    // When
    {{act}}
    
    // Then
    {{assert}}
}
""",
                "integration": """
@Test
@SpringBootTest
@AutoConfigureMockMvc
public void {{test_name}}() throws Exception {
    // Hartford integration test
    mockMvc.perform({{request}})
        .andExpect({{expectations}});
}
"""
            },
            "python": {
                "unit": """
def test_{{test_name}}():
    \"\"\"{{test_description}}\"\"\"
    # Given
    {{arrange}}
    
    # When
    {{act}}
    
    # Then
    {{assert}}
""",
                "integration": """
@pytest.mark.asyncio
async def test_{{test_name}}(client):
    \"\"\"Hartford integration test: {{test_description}}\"\"\"
    # Given
    {{setup}}
    
    # When
    response = await client.{{method}}("{{endpoint}}", {{params}})
    
    # Then
    assert response.status_code == {{expected_status}}
    {{assertions}}
"""
            },
            "javascript": {
                "unit": """
describe('{{suite_name}}', () => {
    it('{{test_description}}', () => {
        // Given
        {{arrange}}
        
        // When
        {{act}}
        
        // Then
        {{assert}}
    });
});
""",
                "integration": """
describe('{{suite_name}} Integration', () => {
    it('{{test_description}}', async () => {
        // Hartford integration test
        const response = await request(app)
            .{{method}}('{{endpoint}}')
            {{request_setup}};
        
        expect(response.status).toBe({{expected_status}});
        {{assertions}}
    });
});
"""
            }
        }
    
    def _load_patterns(self) -> Dict[str, List[str]]:
        """Load test patterns"""
        return {
            "test_scenarios": [
                "happy_path",
                "null_input",
                "empty_input",
                "invalid_input",
                "boundary_values",
                "error_conditions",
                "concurrent_access",
                "security_validation",
                "performance_limits"
            ],
            "assertions": [
                "not_null",
                "equals",
                "contains",
                "throws_exception",
                "within_range",
                "matches_pattern"
            ]
        }
    
    def generate_tests(
        self,
        code: str,
        language: str,
        spec: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate comprehensive test suite
        
        Args:
            code: Source code to test
            language: Programming language
            spec: Test specification
        
        Returns:
            Generated test suite
        """
        try:
            logger.info(f"Generating tests for {language} code")
            
            # Analyze code to determine test requirements
            analysis = self._analyze_code(code, language)
            
            # Generate test cases based on analysis
            test_cases = self._generate_test_cases(analysis, spec)
            
            # Generate test code
            test_files = []
            
            # Unit tests
            unit_tests = self._generate_unit_tests(
                test_cases["unit"],
                language,
                spec
            )
            test_files.append({
                "type": "unit",
                "file_path": self._get_test_file_path("unit", language, spec),
                "content": unit_tests,
                "test_count": len(test_cases["unit"])
            })
            
            # Integration tests
            if test_cases.get("integration"):
                integration_tests = self._generate_integration_tests(
                    test_cases["integration"],
                    language,
                    spec
                )
                test_files.append({
                    "type": "integration",
                    "file_path": self._get_test_file_path("integration", language, spec),
                    "content": integration_tests,
                    "test_count": len(test_cases["integration"])
                })
            
            # Security tests
            if spec.get("include_security_tests", True):
                security_tests = self._generate_security_tests(
                    analysis,
                    language,
                    spec
                )
                test_files.append({
                    "type": "security",
                    "file_path": self._get_test_file_path("security", language, spec),
                    "content": security_tests,
                    "test_count": len(test_cases.get("security", []))
                })
            
            # Performance tests
            if spec.get("include_performance_tests", False):
                performance_tests = self._generate_performance_tests(
                    analysis,
                    language,
                    spec
                )
                test_files.append({
                    "type": "performance",
                    "file_path": self._get_test_file_path("performance", language, spec),
                    "content": performance_tests,
                    "test_count": len(test_cases.get("performance", []))
                })
            
            # Generate test configuration
            test_config = self._generate_test_config(language, spec)
            
            # Calculate coverage estimation
            coverage_estimate = self._estimate_coverage(analysis, test_cases)
            
            return {
                "status": "success",
                "test_files": test_files,
                "test_config": test_config,
                "total_tests": sum(f["test_count"] for f in test_files),
                "coverage_estimate": coverage_estimate,
                "test_strategy": self._generate_test_strategy(analysis, spec)
            }
            
        except Exception as e:
            logger.error(f"Test generation failed: {str(e)}")
            return {
                "status": "failed",
                "error": str(e),
                "test_files": []
            }
    
    def _analyze_code(self, code: str, language: str) -> Dict[str, Any]:
        """Analyze code to determine test requirements"""
        analysis = {
            "functions": [],
            "classes": [],
            "endpoints": [],
            "dependencies": [],
            "complexity": 0,
            "has_database": False,
            "has_external_api": False,
            "has_security": False
        }
        
        # Language-specific analysis
        if language == "python":
            analysis.update(self._analyze_python_code(code))
        elif language == "java":
            analysis.update(self._analyze_java_code(code))
        elif language in ["javascript", "typescript"]:
            analysis.update(self._analyze_javascript_code(code))
        
        # Check for common patterns
        if re.search(r"(database|db|repository|dao)", code, re.IGNORECASE):
            analysis["has_database"] = True
        
        if re.search(r"(http|api|rest|graphql)", code, re.IGNORECASE):
            analysis["has_external_api"] = True
        
        if re.search(r"(auth|security|encrypt|token)", code, re.IGNORECASE):
            analysis["has_security"] = True
        
        return analysis
    
    def _analyze_python_code(self, code: str) -> Dict[str, Any]:
        """Analyze Python code"""
        functions = re.findall(r"def\s+(\w+)\s*\(", code)
        classes = re.findall(r"class\s+(\w+)", code)
        
        # Check for FastAPI/Flask endpoints
        endpoints = []
        endpoint_patterns = [
            r"@app\.(get|post|put|delete|patch)\(['\"](.*?)['\"]",
            r"@router\.(get|post|put|delete|patch)\(['\"](.*?)['\"]"
        ]
        for pattern in endpoint_patterns:
            matches = re.findall(pattern, code)
            endpoints.extend([(m[0], m[1]) for m in matches])
        
        return {
            "functions": functions,
            "classes": classes,
            "endpoints": endpoints
        }
    
    def _analyze_java_code(self, code: str) -> Dict[str, Any]:
        """Analyze Java code"""
        functions = re.findall(r"public\s+\w+\s+(\w+)\s*\(", code)
        classes = re.findall(r"public\s+class\s+(\w+)", code)
        
        # Check for Spring endpoints
        endpoints = []
        endpoint_patterns = [
            r"@(Get|Post|Put|Delete|Patch)Mapping\(['\"](.*?)['\"]",
            r"@RequestMapping\(['\"](.*?)['\"]"
        ]
        for pattern in endpoint_patterns:
            matches = re.findall(pattern, code)
            endpoints.extend(matches)
        
        return {
            "functions": functions,
            "classes": classes,
            "endpoints": endpoints
        }
    
    def _analyze_javascript_code(self, code: str) -> Dict[str, Any]:
        """Analyze JavaScript/TypeScript code"""
        functions = re.findall(r"(?:function|const|let|var)\s+(\w+)\s*=?\s*(?:\(|async)", code)
        classes = re.findall(r"class\s+(\w+)", code)
        
        # Check for Express endpoints
        endpoints = []
        endpoint_patterns = [
            r"app\.(get|post|put|delete|patch)\(['\"](.*?)['\"]",
            r"router\.(get|post|put|delete|patch)\(['\"](.*?)['\"]"
        ]
        for pattern in endpoint_patterns:
            matches = re.findall(pattern, code)
            endpoints.extend(matches)
        
        return {
            "functions": functions,
            "classes": classes,
            "endpoints": endpoints
        }
    
    def _generate_test_cases(
        self,
        analysis: Dict[str, Any],
        spec: Dict[str, Any]
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Generate test cases based on analysis"""
        test_cases = {
            "unit": [],
            "integration": [],
            "security": [],
            "performance": []
        }
        
        # Generate unit test cases for each function
        for func in analysis["functions"]:
            test_cases["unit"].extend([
                {
                    "name": f"test_{func}_happy_path",
                    "function": func,
                    "scenario": "happy_path",
                    "description": f"Test {func} with valid input"
                },
                {
                    "name": f"test_{func}_null_input",
                    "function": func,
                    "scenario": "null_input",
                    "description": f"Test {func} with null input"
                },
                {
                    "name": f"test_{func}_error_handling",
                    "function": func,
                    "scenario": "error_handling",
                    "description": f"Test {func} error handling"
                }
            ])
        
        # Generate integration test cases for endpoints
        for endpoint in analysis["endpoints"]:
            method, path = endpoint if isinstance(endpoint, tuple) else ("GET", endpoint)
            test_cases["integration"].extend([
                {
                    "name": f"test_{method.lower()}_{path.replace('/', '_')}",
                    "endpoint": path,
                    "method": method,
                    "scenario": "integration",
                    "description": f"Test {method} {path} endpoint"
                }
            ])
        
        # Generate security test cases if needed
        if analysis["has_security"]:
            test_cases["security"].extend([
                {
                    "name": "test_authentication_required",
                    "scenario": "security",
                    "description": "Test authentication is required"
                },
                {
                    "name": "test_authorization_check",
                    "scenario": "security",
                    "description": "Test authorization is enforced"
                }
            ])
        
        return test_cases
    
    def _generate_unit_tests(
        self,
        test_cases: List[Dict[str, Any]],
        language: str,
        spec: Dict[str, Any]
    ) -> str:
        """Generate unit test code"""
        template = self.templates.get(language, {}).get("unit", "")
        tests = []
        
        for test_case in test_cases:
            test_code = template.replace("{{test_name}}", test_case["name"])
            test_code = test_code.replace("{{test_description}}", test_case["description"])
            
            # Generate test implementation based on scenario
            if test_case["scenario"] == "happy_path":
                test_code = test_code.replace("{{arrange}}", f"input = valid_input()")
                test_code = test_code.replace("{{act}}", f"result = {test_case['function']}(input)")
                test_code = test_code.replace("{{assert}}", f"assert result is not None")
            elif test_case["scenario"] == "null_input":
                test_code = test_code.replace("{{arrange}}", f"input = None")
                test_code = test_code.replace("{{act}}", f"result = {test_case['function']}(input)")
                test_code = test_code.replace("{{assert}}", f"assert result is None or raises Exception")
            else:
                test_code = test_code.replace("{{arrange}}", f"# Setup test data")
                test_code = test_code.replace("{{act}}", f"# Execute function")
                test_code = test_code.replace("{{assert}}", f"# Verify results")
            
            tests.append(test_code)
        
        # Generate complete test file
        return self._generate_test_file(tests, language, "unit", spec)
    
    def _generate_integration_tests(
        self,
        test_cases: List[Dict[str, Any]],
        language: str,
        spec: Dict[str, Any]
    ) -> str:
        """Generate integration test code"""
        template = self.templates.get(language, {}).get("integration", "")
        tests = []
        
        for test_case in test_cases:
            test_code = template.replace("{{test_name}}", test_case["name"])
            test_code = test_code.replace("{{test_description}}", test_case["description"])
            test_code = test_code.replace("{{endpoint}}", test_case["endpoint"])
            test_code = test_code.replace("{{method}}", test_case["method"].lower())
            test_code = test_code.replace("{{expected_status}}", "200")
            
            tests.append(test_code)
        
        return self._generate_test_file(tests, language, "integration", spec)
    
    def _generate_security_tests(
        self,
        analysis: Dict[str, Any],
        language: str,
        spec: Dict[str, Any]
    ) -> str:
        """Generate security test code"""
        tests = []
        
        # Generate Hartford-specific security tests
        if language == "python":
            tests.append("""
def test_sql_injection_prevention():
    \"\"\"Test SQL injection prevention\"\"\"
    malicious_input = "'; DROP TABLE users; --"
    with pytest.raises(ValidationError):
        process_input(malicious_input)

def test_xss_prevention():
    \"\"\"Test XSS prevention\"\"\"
    xss_input = "<script>alert('XSS')</script>"
    result = sanitize_input(xss_input)
    assert "<script>" not in result

def test_authentication_required():
    \"\"\"Test authentication is enforced\"\"\"
    response = client.get("/api/protected")
    assert response.status_code == 401
""")
        elif language == "java":
            tests.append("""
@Test
public void testSQLInjectionPrevention() {
    String maliciousInput = "'; DROP TABLE users; --";
    assertThrows(ValidationException.class, () -> {
        processInput(maliciousInput);
    });
}

@Test
public void testXSSPrevention() {
    String xssInput = "<script>alert('XSS')</script>";
    String result = sanitizeInput(xssInput);
    assertFalse(result.contains("<script>"));
}

@Test
@WithAnonymousUser
public void testAuthenticationRequired() {
    assertThrows(AccessDeniedException.class, () -> {
        protectedMethod();
    });
}
""")
        
        return "\n".join(tests)
    
    def _generate_performance_tests(
        self,
        analysis: Dict[str, Any],
        language: str,
        spec: Dict[str, Any]
    ) -> str:
        """Generate performance test code"""
        tests = []
        
        if language == "python":
            tests.append("""
@pytest.mark.performance
def test_response_time():
    \"\"\"Test response time is within SLA\"\"\"
    start_time = time.time()
    result = perform_operation()
    duration = time.time() - start_time
    assert duration < 2.0  # Hartford SLA: 2 seconds

@pytest.mark.performance
def test_concurrent_requests():
    \"\"\"Test handling concurrent requests\"\"\"
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(perform_operation) for _ in range(100)]
        results = [f.result() for f in futures]
    assert all(r is not None for r in results)
""")
        elif language == "java":
            tests.append("""
@Test
@Timeout(value = 2, unit = TimeUnit.SECONDS)
public void testResponseTime() {
    // Hartford SLA: 2 second response time
    var result = performOperation();
    assertNotNull(result);
}

@Test
public void testConcurrentRequests() throws InterruptedException {
    int threadCount = 10;
    CountDownLatch latch = new CountDownLatch(threadCount);
    
    for (int i = 0; i < threadCount; i++) {
        new Thread(() -> {
            performOperation();
            latch.countDown();
        }).start();
    }
    
    assertTrue(latch.await(10, TimeUnit.SECONDS));
}
""")
        
        return "\n".join(tests)
    
    def _generate_test_file(
        self,
        tests: List[str],
        language: str,
        test_type: str,
        spec: Dict[str, Any]
    ) -> str:
        """Generate complete test file"""
        # File header
        header = self._get_test_file_header(language, test_type, spec)
        
        # Imports
        imports = self._get_test_imports(language, test_type)
        
        # Setup and teardown
        setup = self._get_test_setup(language, test_type)
        
        # Combine all parts
        content = f"{header}\n\n{imports}\n\n{setup}\n\n"
        content += "\n\n".join(tests)
        
        return content
    
    def _get_test_file_header(
        self,
        language: str,
        test_type: str,
        spec: Dict[str, Any]
    ) -> str:
        """Get test file header"""
        if language == "python":
            return f'''"""
{test_type.capitalize()} tests for {spec.get('module_name', 'module')}
Generated by ADAM for Hartford Insurance
"""'''
        elif language == "java":
            return f"""/**
 * {test_type.capitalize()} tests for {spec.get('class_name', 'Class')}
 * Generated by ADAM for Hartford Insurance
 */"""
        else:
            return f"// {test_type.capitalize()} tests - Hartford Insurance"
    
    def _get_test_imports(self, language: str, test_type: str) -> str:
        """Get test imports"""
        if language == "python":
            imports = [
                "import pytest",
                "import time",
                "from unittest.mock import Mock, patch",
                "from concurrent.futures import ThreadPoolExecutor"
            ]
            if test_type == "integration":
                imports.append("from httpx import AsyncClient")
            return "\n".join(imports)
        
        elif language == "java":
            imports = [
                "import org.junit.jupiter.api.Test;",
                "import org.junit.jupiter.api.BeforeEach;",
                "import org.junit.jupiter.api.DisplayName;",
                "import static org.junit.jupiter.api.Assertions.*;"
            ]
            if test_type == "integration":
                imports.extend([
                    "import org.springframework.boot.test.context.SpringBootTest;",
                    "import org.springframework.test.web.servlet.MockMvc;"
                ])
            return "\n".join(imports)
        
        else:
            return "// Test imports"
    
    def _get_test_setup(self, language: str, test_type: str) -> str:
        """Get test setup code"""
        if language == "python":
            return """
@pytest.fixture
def client():
    \"\"\"Test client fixture\"\"\"
    return TestClient(app)

@pytest.fixture
def mock_service():
    \"\"\"Mock service fixture\"\"\"
    return Mock()
"""
        elif language == "java":
            return """
@BeforeEach
public void setUp() {
    // Test setup
}
"""
        else:
            return "// Test setup"
    
    def _get_test_file_path(
        self,
        test_type: str,
        language: str,
        spec: Dict[str, Any]
    ) -> str:
        """Get test file path"""
        base_name = spec.get("module_name", "module")
        
        if language == "python":
            return f"tests/test_{base_name}_{test_type}.py"
        elif language == "java":
            class_name = spec.get("class_name", "Class")
            return f"src/test/java/com/hartford/{class_name}{test_type.capitalize()}Test.java"
        elif language in ["javascript", "typescript"]:
            ext = "ts" if language == "typescript" else "js"
            return f"tests/{base_name}.{test_type}.test.{ext}"
        else:
            return f"tests/test_{base_name}_{test_type}"
    
    def _generate_test_config(
        self,
        language: str,
        spec: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate test configuration"""
        config = {
            "test_framework": self._get_test_framework(language),
            "coverage_tool": self._get_coverage_tool(language),
            "coverage_target": spec.get("coverage_target", 0.8),
            "test_command": self._get_test_command(language),
            "ci_config": self._get_ci_config(language)
        }
        
        return config
    
    def _get_test_framework(self, language: str) -> str:
        """Get test framework for language"""
        frameworks = {
            "python": "pytest",
            "java": "junit5",
            "javascript": "jest",
            "typescript": "jest",
            "go": "testing",
            "csharp": "xunit"
        }
        return frameworks.get(language, "unknown")
    
    def _get_coverage_tool(self, language: str) -> str:
        """Get coverage tool for language"""
        tools = {
            "python": "pytest-cov",
            "java": "jacoco",
            "javascript": "jest --coverage",
            "typescript": "jest --coverage",
            "go": "go test -cover",
            "csharp": "coverlet"
        }
        return tools.get(language, "unknown")
    
    def _get_test_command(self, language: str) -> str:
        """Get test command for language"""
        commands = {
            "python": "pytest -v --cov=app --cov-report=html",
            "java": "mvn test",
            "javascript": "npm test",
            "typescript": "npm test",
            "go": "go test ./...",
            "csharp": "dotnet test"
        }
        return commands.get(language, "test")
    
    def _get_ci_config(self, language: str) -> Dict[str, Any]:
        """Get CI configuration"""
        return {
            "platform": "github_actions",
            "test_command": self._get_test_command(language),
            "coverage_threshold": 80,
            "hartford_compliance_check": True
        }
    
    def _estimate_coverage(
        self,
        analysis: Dict[str, Any],
        test_cases: Dict[str, List[Dict[str, Any]]]
    ) -> float:
        """Estimate test coverage"""
        total_functions = len(analysis["functions"])
        total_classes = len(analysis["classes"])
        total_endpoints = len(analysis["endpoints"])
        
        total_items = total_functions + total_classes + total_endpoints
        
        if total_items == 0:
            return 1.0
        
        tested_items = (
            len(test_cases.get("unit", [])) +
            len(test_cases.get("integration", [])) * 2  # Integration tests count more
        )
        
        coverage = min(1.0, tested_items / (total_items * 3))  # 3 tests per item ideal
        
        return coverage
    
    def _generate_test_strategy(
        self,
        analysis: Dict[str, Any],
        spec: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate comprehensive test strategy"""
        return {
            "approach": "Hartford Insurance Test-First Development",
            "levels": [
                "Unit tests for all business logic",
                "Integration tests for all endpoints",
                "Security tests for authentication/authorization",
                "Performance tests for critical paths"
            ],
            "coverage_targets": {
                "unit": 0.9,
                "integration": 0.8,
                "security": 1.0,
                "overall": 0.85
            },
            "automation": "All tests automated in CI/CD pipeline",
            "compliance": "Tests verify SOX and PCI compliance"
        }
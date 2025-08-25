"""
Language-specific handlers for ADAM Code Generation
Provides specialized generation logic for different programming languages
"""

import re
import logging
from typing import Dict, Any, List, Optional
from abc import ABC, abstractmethod
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class LanguageConfig:
    """Language configuration"""
    name: str
    extensions: List[str]
    comment_style: str
    naming_convention: str
    package_manager: Optional[str] = None
    test_framework: Optional[str] = None
    build_tool: Optional[str] = None

class BaseLanguageHandler(ABC):
    """Base class for language handlers"""
    
    def __init__(self):
        self.config = self._get_config()
    
    @abstractmethod
    def _get_config(self) -> LanguageConfig:
        """Get language configuration"""
        pass
    
    @abstractmethod
    def generate_class(self, spec: Dict[str, Any]) -> str:
        """Generate a class/type definition"""
        pass
    
    @abstractmethod
    def generate_function(self, spec: Dict[str, Any]) -> str:
        """Generate a function/method"""
        pass
    
    @abstractmethod
    def generate_test(self, code: str, spec: Dict[str, Any]) -> str:
        """Generate tests for code"""
        pass
    
    @abstractmethod
    def format_code(self, code: str) -> str:
        """Format code according to language standards"""
        pass

class JavaHandler(BaseLanguageHandler):
    """Java language handler"""
    
    def _get_config(self) -> LanguageConfig:
        return LanguageConfig(
            name="java",
            extensions=[".java"],
            comment_style="//",
            naming_convention="PascalCase",
            package_manager="maven",
            test_framework="junit",
            build_tool="maven"
        )
    
    def generate_class(self, spec: Dict[str, Any]) -> str:
        """Generate Java class"""
        return f"""
public class {spec['name']} {{
    // Hartford Insurance generated class
    private final String id;
    
    public {spec['name']}(String id) {{
        this.id = id;
    }}
    
    public String getId() {{
        return id;
    }}
}}
"""
    
    def generate_function(self, spec: Dict[str, Any]) -> str:
        """Generate Java method"""
        return f"""
public {spec.get('return_type', 'void')} {spec['name']}({spec.get('params', '')}) {{
    // Hartford business logic
    logger.info("Executing {spec['name']}");
    {spec.get('body', '// Implementation')}
}}
"""
    
    def generate_test(self, code: str, spec: Dict[str, Any]) -> str:
        """Generate JUnit test"""
        return f"""
@Test
public void test{spec['name']}() {{
    // Arrange
    var instance = new {spec['class_name']}();
    
    // Act
    var result = instance.{spec['method_name']}();
    
    // Assert
    assertNotNull(result);
}}
"""
    
    def format_code(self, code: str) -> str:
        """Format Java code"""
        # Basic formatting
        lines = code.split('\n')
        formatted = []
        indent = 0
        
        for line in lines:
            stripped = line.strip()
            if stripped.endswith('{'):
                formatted.append('    ' * indent + stripped)
                indent += 1
            elif stripped.startswith('}'):
                indent -= 1
                formatted.append('    ' * indent + stripped)
            else:
                formatted.append('    ' * indent + stripped)
        
        return '\n'.join(formatted)

class PythonHandler(BaseLanguageHandler):
    """Python language handler"""
    
    def _get_config(self) -> LanguageConfig:
        return LanguageConfig(
            name="python",
            extensions=[".py"],
            comment_style="#",
            naming_convention="snake_case",
            package_manager="pip",
            test_framework="pytest",
            build_tool="setuptools"
        )
    
    def generate_class(self, spec: Dict[str, Any]) -> str:
        """Generate Python class"""
        return f'''
class {spec['name']}:
    """Hartford Insurance generated class"""
    
    def __init__(self, id: str):
        self.id = id
        self.logger = logging.getLogger(__name__)
    
    def get_id(self) -> str:
        """Get instance ID"""
        return self.id
'''
    
    def generate_function(self, spec: Dict[str, Any]) -> str:
        """Generate Python function"""
        return f'''
def {spec['name']}({spec.get('params', '')}) -> {spec.get('return_type', 'None')}:
    """
    {spec.get('description', 'Hartford business logic')}
    """
    logger.info(f"Executing {spec['name']}")
    {spec.get('body', '# Implementation')}
'''
    
    def generate_test(self, code: str, spec: Dict[str, Any]) -> str:
        """Generate pytest test"""
        return f'''
def test_{spec['name']}():
    """Test {spec['name']}"""
    # Arrange
    instance = {spec['class_name']}("test-id")
    
    # Act
    result = instance.{spec['method_name']}()
    
    # Assert
    assert result is not None
'''
    
    def format_code(self, code: str) -> str:
        """Format Python code with black-like formatting"""
        # Basic formatting
        import textwrap
        return textwrap.dedent(code).strip()

class JavaScriptHandler(BaseLanguageHandler):
    """JavaScript language handler"""
    
    def _get_config(self) -> LanguageConfig:
        return LanguageConfig(
            name="javascript",
            extensions=[".js", ".jsx"],
            comment_style="//",
            naming_convention="camelCase",
            package_manager="npm",
            test_framework="jest",
            build_tool="webpack"
        )
    
    def generate_class(self, spec: Dict[str, Any]) -> str:
        """Generate JavaScript class"""
        return f"""
class {spec['name']} {{
    constructor(id) {{
        this.id = id;
        this.logger = console;
    }}
    
    getId() {{
        return this.id;
    }}
}}

export default {spec['name']};
"""
    
    def generate_function(self, spec: Dict[str, Any]) -> str:
        """Generate JavaScript function"""
        return f"""
const {spec['name']} = ({spec.get('params', '')}) => {{
    console.log('Executing {spec['name']}');
    {spec.get('body', '// Implementation')}
}};

export {{ {spec['name']} }};
"""
    
    def generate_test(self, code: str, spec: Dict[str, Any]) -> str:
        """Generate Jest test"""
        return f"""
describe('{spec['name']}', () => {{
    it('should work correctly', () => {{
        // Arrange
        const instance = new {spec['class_name']}('test-id');
        
        // Act
        const result = instance.{spec['method_name']}();
        
        // Assert
        expect(result).toBeDefined();
    }});
}});
"""
    
    def format_code(self, code: str) -> str:
        """Format JavaScript code"""
        # Basic formatting with proper indentation
        lines = code.split('\n')
        formatted = []
        indent = 0
        
        for line in lines:
            stripped = line.strip()
            if stripped.endswith('{'):
                formatted.append('  ' * indent + stripped)
                indent += 1
            elif stripped.startswith('}'):
                indent -= 1
                formatted.append('  ' * indent + stripped)
            else:
                formatted.append('  ' * indent + stripped)
        
        return '\n'.join(formatted)

class TypeScriptHandler(JavaScriptHandler):
    """TypeScript language handler"""
    
    def _get_config(self) -> LanguageConfig:
        return LanguageConfig(
            name="typescript",
            extensions=[".ts", ".tsx"],
            comment_style="//",
            naming_convention="camelCase",
            package_manager="npm",
            test_framework="jest",
            build_tool="webpack"
        )
    
    def generate_class(self, spec: Dict[str, Any]) -> str:
        """Generate TypeScript class"""
        return f"""
export class {spec['name']} {{
    private readonly id: string;
    private readonly logger: Console;
    
    constructor(id: string) {{
        this.id = id;
        this.logger = console;
    }}
    
    public getId(): string {{
        return this.id;
    }}
}}
"""
    
    def generate_function(self, spec: Dict[str, Any]) -> str:
        """Generate TypeScript function"""
        return f"""
export const {spec['name']} = ({spec.get('params', '')}): {spec.get('return_type', 'void')} => {{
    console.log('Executing {spec['name']}');
    {spec.get('body', '// Implementation')}
}};
"""

class GoHandler(BaseLanguageHandler):
    """Go language handler"""
    
    def _get_config(self) -> LanguageConfig:
        return LanguageConfig(
            name="go",
            extensions=[".go"],
            comment_style="//",
            naming_convention="camelCase",
            package_manager="go mod",
            test_framework="testing",
            build_tool="go"
        )
    
    def generate_class(self, spec: Dict[str, Any]) -> str:
        """Generate Go struct (Go doesn't have classes)"""
        return f"""
type {spec['name']} struct {{
    ID     string
    Logger *zap.Logger
}}

func New{spec['name']}(id string) *{spec['name']} {{
    return &{spec['name']}{{
        ID:     id,
        Logger: zap.NewNop(),
    }}
}}

func (s *{spec['name']}) GetID() string {{
    return s.ID
}}
"""
    
    def generate_function(self, spec: Dict[str, Any]) -> str:
        """Generate Go function"""
        return f"""
func {spec['name']}({spec.get('params', '')}) {spec.get('return_type', '')} {{
    log.Printf("Executing {spec['name']}")
    {spec.get('body', '// Implementation')}
}}
"""
    
    def generate_test(self, code: str, spec: Dict[str, Any]) -> str:
        """Generate Go test"""
        return f"""
func Test{spec['name']}(t *testing.T) {{
    // Arrange
    instance := New{spec['class_name']}("test-id")
    
    // Act
    result := instance.{spec['method_name']}()
    
    // Assert
    if result == nil {{
        t.Error("Expected non-nil result")
    }}
}}
"""
    
    def format_code(self, code: str) -> str:
        """Format Go code"""
        # Go has gofmt, but we'll do basic formatting here
        lines = code.split('\n')
        formatted = []
        indent = 0
        
        for line in lines:
            stripped = line.strip()
            if stripped.endswith('{'):
                formatted.append('\t' * indent + stripped)
                indent += 1
            elif stripped.startswith('}'):
                indent -= 1
                formatted.append('\t' * indent + stripped)
            else:
                formatted.append('\t' * indent + stripped)
        
        return '\n'.join(formatted)

class CSharpHandler(BaseLanguageHandler):
    """C# language handler"""
    
    def _get_config(self) -> LanguageConfig:
        return LanguageConfig(
            name="csharp",
            extensions=[".cs"],
            comment_style="//",
            naming_convention="PascalCase",
            package_manager="nuget",
            test_framework="xunit",
            build_tool="dotnet"
        )
    
    def generate_class(self, spec: Dict[str, Any]) -> str:
        """Generate C# class"""
        return f"""
public class {spec['name']}
{{
    private readonly string _id;
    private readonly ILogger<{spec['name']}> _logger;
    
    public {spec['name']}(string id, ILogger<{spec['name']}> logger)
    {{
        _id = id;
        _logger = logger;
    }}
    
    public string GetId()
    {{
        return _id;
    }}
}}
"""
    
    def generate_function(self, spec: Dict[str, Any]) -> str:
        """Generate C# method"""
        return f"""
public {spec.get('return_type', 'void')} {spec['name']}({spec.get('params', '')})
{{
    _logger.LogInformation("Executing {spec['name']}");
    {spec.get('body', '// Implementation')}
}}
"""
    
    def generate_test(self, code: str, spec: Dict[str, Any]) -> str:
        """Generate xUnit test"""
        return f"""
[Fact]
public void Test{spec['name']}()
{{
    // Arrange
    var logger = new Mock<ILogger<{spec['class_name']}>>();
    var instance = new {spec['class_name']}("test-id", logger.Object);
    
    // Act
    var result = instance.{spec['method_name']}();
    
    // Assert
    Assert.NotNull(result);
}}
"""
    
    def format_code(self, code: str) -> str:
        """Format C# code"""
        # Basic formatting with proper indentation
        lines = code.split('\n')
        formatted = []
        indent = 0
        
        for line in lines:
            stripped = line.strip()
            if stripped.endswith('{'):
                formatted.append('    ' * indent + stripped)
                indent += 1
            elif stripped.startswith('}'):
                indent -= 1
                formatted.append('    ' * indent + stripped)
            else:
                formatted.append('    ' * indent + stripped)
        
        return '\n'.join(formatted)
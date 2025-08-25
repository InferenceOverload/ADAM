"""
ADAM Code Generation Module
Production-ready code generation with Hartford Insurance standards
"""

from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

from .code_generator import ADAMCodeGenerator
from .hartford_standards import HartfordCodingStandards
from .template_engine import TemplateEngine
from .language_handlers import (
    JavaHandler,
    PythonHandler,
    JavaScriptHandler,
    TypeScriptHandler,
    GoHandler,
    CSharpHandler
)
from .quality_checker import CodeQualityChecker
from .test_generator import TestGenerator

__version__ = "1.0.0"

def get_adam_code_generation(mode: str = "development") -> Dict[str, Any]:
    """
    Get all ADAM code generation components
    
    Args:
        mode: Configuration mode (development, staging, production)
    
    Returns:
        Dictionary containing all code generation components
    """
    try:
        components = {
            "generator": ADAMCodeGenerator(mode=mode),
            "standards": HartfordCodingStandards(),
            "template_engine": TemplateEngine(),
            "quality_checker": CodeQualityChecker(),
            "test_generator": TestGenerator(),
            "language_handlers": {
                "java": JavaHandler(),
                "python": PythonHandler(),
                "javascript": JavaScriptHandler(),
                "typescript": TypeScriptHandler(),
                "go": GoHandler(),
                "csharp": CSharpHandler()
            }
        }
        
        logger.info(f"ADAM Code Generation initialized in {mode} mode")
        return components
        
    except Exception as e:
        logger.error(f"Failed to initialize ADAM Code Generation: {str(e)}")
        raise

__all__ = [
    "ADAMCodeGenerator",
    "HartfordCodingStandards",
    "TemplateEngine",
    "CodeQualityChecker",
    "TestGenerator",
    "get_adam_code_generation",
    "__version__"
]
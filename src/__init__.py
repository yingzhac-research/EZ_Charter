"""
M2 Charter - Agentic Chart Generation with Reflection Pattern

A simplified, production-ready implementation of the reflection pattern
for automated data visualization improvement.
"""

__version__ = "1.0.0"

from .workflow import ChartWorkflow
from .agents import CodeGeneratorAgent, ReflectorAgent
from .llm_client import LLMClient

__all__ = [
    "ChartWorkflow",
    "CodeGeneratorAgent",
    "ReflectorAgent",
    "LLMClient",
]


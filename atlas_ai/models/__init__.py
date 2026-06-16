"""
Core models for ATLAS-AI

Provides:
- Causal reasoning model wrappers
- Prompt templates for causal chains
- Response formatting for educational contexts
"""

from .causal_reasoner import CausalReasoner

__all__ = [
    "CausalReasoner",
]

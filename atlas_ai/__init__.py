"""
ATLAS-AI: Fine-tuned Language Model for Causal AI Reasoning

A specialized language model fine-tuned to understand and explain the causal
evolution of artificial intelligence, grounded in the ATLAS curriculum.

Key Features:
- Causal reasoning about AI evolution
- Educational interactions
- Prerequisite dependency tracking
- Breakthrough prediction
- Interactive tutoring

Related Project: ATLAS-SDK (system generation from causal understanding)
See: https://github.com/Altruva-Labs/atlas-sdk
"""

__version__ = "0.1.0"
__author__ = "Abdulhakeem Muhammed"
__description__ = "Fine-tuned model for causal AI reasoning and education"

# Core imports
from .models import CausalReasoner
from .fine_tuning import FineTuningConfig, AtlasAIFineTuner
from .data import (
    CausalGraph,
    CausalNode,
    CausalEdge,
    CausalDataset,
    TrainingExample,
    CausalQAPair,
)
from .utils import CausalReasoningEvaluator

__all__ = [
    # Models
    "CausalReasoner",
    # Fine-tuning
    "FineTuningConfig",
    "AtlasAIFineTuner",
    # Data structures
    "CausalGraph",
    "CausalNode",
    "CausalEdge",
    "CausalDataset",
    "TrainingExample",
    "CausalQAPair",
    # Utils
    "CausalReasoningEvaluator",
]

"""
Test configuration and fixtures for Atlas SDK tests
"""

import pytest
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


@pytest.fixture(scope="session")
def sample_intents():
    """Sample problem intents for testing."""
    return {
        "fraud_detection": (
            "Build a fraud detection system for credit card transactions "
            "with real-time processing"
        ),
        "recommendation": (
            "Build a customer product recommendation engine "
            "using collaborative filtering"
        ),
        "medical_diagnosis": (
            "Build an AI system to assist in medical diagnosis "
            "from patient symptoms and history"
        ),
        "research_assistant": (
            "Build an autonomous research assistant "
            "that can search and summarize academic papers"
        ),
    }

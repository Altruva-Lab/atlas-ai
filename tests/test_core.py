"""
Tests for Atlas SDK Core Components
"""

import pytest
from atlas_sdk.core.system_classifier import SystemClassifier, ProblemType
from atlas_sdk.core.lineage_mapper import LineageMapper, LineageStage
from atlas_sdk.core.constraint_analyzer import ConstraintAnalyzer
from atlas_sdk.utils.validators import validate_input


class TestSystemClassifier:
    """Test suite for SystemClassifier."""
    
    @pytest.fixture
    def classifier(self):
        return SystemClassifier()
    
    def test_classify_fraud_detection(self, classifier):
        """Test classification of fraud detection problem."""
        intent = "Build a fraud detection system for credit card transactions"
        classification = classifier.classify(intent)
        
        assert classification.problem_type in [
            ProblemType.CLASSIFICATION,
            ProblemType.ANOMALY_DETECTION
        ]
        assert classification.domain == "finance"
    
    def test_classify_nlp_task(self, classifier):
        """Test classification of NLP task."""
        intent = "Build a sentiment analysis system for customer reviews"
        classification = classifier.classify(intent)
        
        assert classification.problem_type == ProblemType.CLASSIFICATION
        assert classification.domain == "nlp"
    
    def test_classify_vision_task(self, classifier):
        """Test classification of computer vision task."""
        intent = "Build an image recognition system for medical diagnosis"
        classification = classifier.classify(intent)
        
        assert classification.domain == "vision"


class TestLineageMapper:
    """Test suite for LineageMapper."""
    
    @pytest.fixture
    def mapper(self):
        return LineageMapper()
    
    def test_map_simple_classification(self, mapper):
        """Test mapping simple classification problem."""
        mapping = mapper.map_problem(
            problem_type="classification",
            domain="finance",
            constraints={},
            requirements=["accuracy"],
        )
        
        assert mapping.primary_stage in [
            LineageStage.CLASSICAL_ML,
            LineageStage.DEEP_LEARNING,
        ]
        assert len(mapping.secondary_stages) > 0
    
    def test_map_with_interpretability_constraint(self, mapper):
        """Test that interpretability constraint favors simpler stages."""
        mapping = mapper.map_problem(
            problem_type="classification",
            domain="healthcare",
            constraints={"interpretability_required": True},
            requirements=[],
        )
        
        # Should prefer GOFAI or Classical ML
        assert mapping.primary_stage in [
            LineageStage.GOFAI,
            LineageStage.CLASSICAL_ML,
        ]
    
    def test_map_with_large_scale_constraint(self, mapper):
        """Test that large-scale constraint favors deep learning."""
        mapping = mapper.map_problem(
            problem_type="classification",
            domain="general",
            constraints={"large_scale_data": True},
            requirements=["scalability"],
        )
        
        # Should prefer Deep Learning or higher
        assert mapping.primary_stage in [
            LineageStage.DEEP_LEARNING,
            LineageStage.REINFORCEMENT_LEARNING,
            LineageStage.MCP_ORCHESTRATION,
        ]


class TestConstraintAnalyzer:
    """Test suite for ConstraintAnalyzer."""
    
    @pytest.fixture
    def analyzer(self):
        return ConstraintAnalyzer()
    
    def test_analyze_empty_constraints(self, analyzer):
        """Test analyzing system with no constraints."""
        analysis = analyzer.analyze({})
        
        assert len(analysis.critical_constraints) == 0
        assert len(analysis.architectural_implications) == 0
    
    def test_analyze_interpretability_constraint(self, analyzer):
        """Test interpretability constraint analysis."""
        analysis = analyzer.analyze({"interpretability_required": True})
        
        assert "interpretability_required" in analysis.critical_constraints
        assert len(analysis.recommendations) > 0


class TestInputValidation:
    """Test suite for input validation."""
    
    def test_valid_input(self):
        """Test that valid input passes validation."""
        valid_input = "This is a valid problem description for building an AI system"
        assert validate_input(valid_input) is True
    
    def test_too_short_input(self):
        """Test that too short input fails validation."""
        with pytest.raises(ValueError):
            validate_input("Too short")
    
    def test_too_long_input(self):
        """Test that too long input fails validation."""
        long_input = "A" * 10000
        with pytest.raises(ValueError):
            validate_input(long_input)
    
    def test_non_string_input(self):
        """Test that non-string input fails validation."""
        with pytest.raises(TypeError):
            validate_input(12345)


class TestSystemGenerator:
    """Test suite for SystemGenerator."""
    
    @pytest.fixture
    def generator(self):
        from atlas_sdk.generator.system_generator import SystemGenerator
        return SystemGenerator()
    
    def test_generate_simple_system(self, generator):
        """Test generating a simple system design."""
        design = generator.generate(
            "Build a simple fraud detection system for transactions"
        )
        
        assert design.problem_interpretation is not None
        assert design.lineage_mapping is not None
        assert design.design_assumptions is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

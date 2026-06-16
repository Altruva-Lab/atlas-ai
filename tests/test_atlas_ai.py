"""
Unit tests for ATLAS-AI core functionality.
"""

import pytest
import tempfile
import json
from pathlib import Path

from atlas_ai import (
    CausalGraph,
    CausalNode,
    CausalEdge,
    CausalDataset,
    CausalDatasetBuilder,
    TrainingExample,
    EdgeType,
)


class TestCausalGraph:
    """Tests for CausalGraph functionality."""
    
    def test_add_node(self):
        """Test adding nodes to graph."""
        graph = CausalGraph()
        node = CausalNode("test", "Test", "A test node", "test_cat")
        graph.add_node(node)
        assert "test" in graph.nodes
        assert graph.nodes["test"].name == "Test"
    
    def test_add_edge(self):
        """Test adding edges to graph."""
        graph = CausalGraph()
        node1 = CausalNode("node1", "Node 1", "First", "cat")
        node2 = CausalNode("node2", "Node 2", "Second", "cat")
        
        graph.add_node(node1)
        graph.add_node(node2)
        
        edge = CausalEdge("node1", "node2", EdgeType.PREREQUISITE)
        graph.add_edge(edge)
        
        assert len(graph.edges) == 1
        assert graph.edges[0].source_id == "node1"
    
    def test_get_prerequisites(self):
        """Test retrieving prerequisites."""
        graph = CausalGraph()
        
        math = CausalNode("math", "Math", "Math foundation", "math")
        nn = CausalNode("nn", "NN", "Neural networks", "ai", prerequisites=["math"])
        
        graph.add_node(math)
        graph.add_node(nn)
        graph.add_edge(CausalEdge("math", "nn", EdgeType.PREREQUISITE))
        
        prereqs = graph.get_prerequisites("nn")
        assert len(prereqs) == 1
        assert prereqs[0].id == "math"
    
    def test_get_enables(self):
        """Test retrieving enabled concepts."""
        graph = CausalGraph()
        
        nn = CausalNode("nn", "NN", "Neural networks", "ai")
        dl = CausalNode("dl", "DL", "Deep learning", "ai")
        
        graph.add_node(nn)
        graph.add_node(dl)
        graph.add_edge(CausalEdge("nn", "dl", EdgeType.ENABLES))
        
        enabled = graph.get_enables("nn")
        assert len(enabled) == 1
        assert enabled[0].id == "dl"
    
    def test_causal_path(self):
        """Test finding causal paths."""
        graph = CausalGraph()
        
        # Create linear chain: A -> B -> C
        nodes = {
            "a": CausalNode("a", "A", "Concept A", "cat"),
            "b": CausalNode("b", "B", "Concept B", "cat"),
            "c": CausalNode("c", "C", "Concept C", "cat"),
        }
        
        for node in nodes.values():
            graph.add_node(node)
        
        graph.add_edge(CausalEdge("a", "b", EdgeType.PREREQUISITE))
        graph.add_edge(CausalEdge("b", "c", EdgeType.PREREQUISITE))
        
        path = graph.get_causal_path("a", "c")
        assert path == ["a", "b", "c"]
    
    def test_json_serialization(self):
        """Test JSON save/load."""
        graph = CausalGraph()
        
        node = CausalNode("test", "Test", "Test node", "test_cat")
        graph.add_node(node)
        
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            temp_path = f.name
        
        try:
            graph.to_json(temp_path)
            loaded_graph = CausalGraph.from_json(temp_path)
            
            assert "test" in loaded_graph.nodes
            assert loaded_graph.nodes["test"].name == "Test"
        finally:
            Path(temp_path).unlink()


class TestDataset:
    """Tests for dataset generation."""
    
    def test_training_example_formatting(self):
        """Test training example formatting."""
        example = TrainingExample(
            instruction="Answer a question",
            input_text="What is X?",
            output_text="X is...",
        )
        
        formatted = example.format_for_training("alpaca")
        assert "Instruction:" in formatted
        assert "Input:" in formatted
        assert "Response:" in formatted
    
    def test_dataset_split(self):
        """Test dataset splitting."""
        examples = [
            TrainingExample(f"Inst {i}", f"Q {i}", f"A {i}")
            for i in range(10)
        ]
        dataset = CausalDataset(examples)
        
        train, val = dataset.split(train_ratio=0.8)
        
        assert len(train) == 8
        assert len(val) == 2
        assert len(train) + len(val) == len(dataset)
    
    def test_dataset_save_load(self):
        """Test dataset serialization."""
        examples = [
            TrainingExample(f"Inst {i}", f"Q {i}", f"A {i}")
            for i in range(3)
        ]
        dataset = CausalDataset(examples)
        
        with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as f:
            temp_path = f.name
        
        try:
            dataset.save(temp_path)
            loaded_dataset = CausalDataset.load(temp_path)
            
            assert len(loaded_dataset) == 3
            assert loaded_dataset[0].instruction == "Inst 0"
        finally:
            Path(temp_path).unlink()
    
    def test_dataset_builder(self):
        """Test automatic dataset generation."""
        graph = CausalGraph()
        
        math = CausalNode("math", "Math", "Mathematics", "math")
        nn = CausalNode("nn", "NN", "Neural Networks", "ai", prerequisites=["math"])
        
        graph.add_node(math)
        graph.add_node(nn)
        graph.add_edge(CausalEdge("math", "nn", EdgeType.PREREQUISITE))
        graph.add_edge(CausalEdge("math", "nn", EdgeType.ENABLES))
        
        builder = CausalDatasetBuilder(graph)
        dataset = builder.build_full_dataset()
        
        assert len(dataset) > 0
        
        # Check that examples have proper structure
        for example in dataset.examples:
            assert example.instruction
            assert example.output_text


class TestCausalReasoningEvaluator:
    """Tests for evaluation metrics."""
    
    def test_concept_recall(self):
        """Test concept recall metric."""
        from atlas_ai.utils import evaluate_causal_reasoning
        
        predictions = [
            "Neural networks require linear algebra and calculus",
            "Transformers use attention mechanisms",
        ]
        expected_concepts = [
            ["neural", "networks", "linear", "algebra"],
            ["transformers", "attention"],
        ]
        
        scores = evaluate_causal_reasoning(predictions, expected_concepts)
        
        assert "concept_recall" in scores
        assert scores["concept_recall"] > 0
    
    def test_causal_language_detection(self):
        """Test detection of causal language."""
        from atlas_ai.utils import evaluate_causal_reasoning
        
        predictions = [
            "Because neural networks required gradient descent",
            "This led to deep learning enabling transformers",
        ]
        expected = [["test"], ["test"]]
        
        scores = evaluate_causal_reasoning(predictions, expected)
        
        assert "responses_with_causal_language" in scores
        assert scores["responses_with_causal_language"] == 1.0


def test_integration():
    """Integration test: graph -> dataset -> serialization."""
    # Create graph
    graph = CausalGraph()
    
    concepts = {
        "alg": CausalNode("alg", "Algebra", "Algebra", "math"),
        "calc": CausalNode("calc", "Calculus", "Calculus", "math", prerequisites=["alg"]),
        "linalg": CausalNode("linalg", "Lin Alg", "Linear Algebra", "math", prerequisites=["alg"]),
        "nn": CausalNode("nn", "NN", "Neural Networks", "ai", prerequisites=["calc", "linalg"]),
    }
    
    for concept in concepts.values():
        graph.add_node(concept)
    
    graph.add_edge(CausalEdge("alg", "calc", EdgeType.PREREQUISITE))
    graph.add_edge(CausalEdge("alg", "linalg", EdgeType.PREREQUISITE))
    graph.add_edge(CausalEdge("calc", "nn", EdgeType.PREREQUISITE))
    graph.add_edge(CausalEdge("linalg", "nn", EdgeType.PREREQUISITE))
    
    # Save graph
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        graph_path = f.name
    
    graph.to_json(graph_path)
    
    # Generate dataset
    builder = CausalDatasetBuilder(graph)
    dataset = builder.build_full_dataset()
    
    # Save dataset
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as f:
        dataset_path = f.name
    
    dataset.save(dataset_path)
    
    # Verify
    assert Path(graph_path).exists()
    assert Path(dataset_path).exists()
    assert len(dataset) > 0
    
    # Load and verify
    loaded_graph = CausalGraph.from_json(graph_path)
    loaded_dataset = CausalDataset.load(dataset_path)
    
    assert len(loaded_graph.nodes) == 4
    assert len(loaded_dataset) == len(dataset)
    
    # Cleanup
    Path(graph_path).unlink()
    Path(dataset_path).unlink()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

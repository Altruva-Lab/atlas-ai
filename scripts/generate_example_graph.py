"""
Script to generate example causal graph for ATLAS-AI.
Shows how to construct a causal graph programmatically.
"""

import json
from pathlib import Path

from atlas_ai import CausalGraph, CausalNode, CausalEdge, EdgeType


def create_example_causal_graph():
    """Create an example causal graph representing AI evolution milestones."""
    
    graph = CausalGraph()
    
    # Add nodes for key AI concepts
    nodes = [
        CausalNode(
            id="symbolic_ai",
            name="Symbolic AI",
            description="Early AI systems based on explicit symbolic representations and logic.",
            category="classical_ai",
            era="1950-1980",
            key_researchers=["John McCarthy", "Marvin Minsky"],
            impact_level=4,
        ),
        CausalNode(
            id="linear_algebra",
            name="Linear Algebra",
            description="Mathematical foundation for representing data and transformations.",
            category="mathematics",
            key_researchers=["Euclid", "Cayley"],
            impact_level=5,
        ),
        CausalNode(
            id="statistics",
            name="Statistics",
            description="Probability theory and statistical methods for reasoning under uncertainty.",
            category="mathematics",
            key_researchers=["Bayes", "Pearson"],
            impact_level=5,
        ),
        CausalNode(
            id="neural_networks",
            name="Neural Networks",
            description="Computational models inspired by biological neurons.",
            category="neural_networks",
            era="1960-present",
            key_papers=["Rumelhart et al., 1986"],
            key_researchers=["McCulloch", "Pitts", "Rosenblatt"],
            prerequisites=["linear_algebra", "statistics"],
            impact_level=5,
        ),
        CausalNode(
            id="gradient_descent",
            name="Gradient Descent",
            description="Optimization algorithm for training neural networks efficiently.",
            category="optimization",
            key_papers=["Rumelhart et al., 1986"],
            key_researchers=["Cauchy", "Rumelhart", "Hinton"],
            prerequisites=["calculus", "linear_algebra"],
            impact_level=5,
        ),
        CausalNode(
            id="calculus",
            name="Calculus",
            description="Mathematical study of continuous change and rates of change.",
            category="mathematics",
            key_researchers=["Newton", "Leibniz"],
            impact_level=5,
        ),
        CausalNode(
            id="deep_learning",
            name="Deep Learning",
            description="Training very deep neural networks with multiple layers.",
            category="neural_networks",
            era="2010-present",
            key_papers=["Krizhevsky et al., 2012"],
            key_researchers=["Lecun", "Bengio", "Hinton"],
            prerequisites=["neural_networks", "gradient_descent"],
            impact_level=5,
        ),
        CausalNode(
            id="convolutional_networks",
            name="Convolutional Networks",
            description="Neural networks specialized for processing grid-like data.",
            category="neural_networks",
            key_papers=["Krizhevsky et al., 2012"],
            key_researchers=["Lecun"],
            prerequisites=["neural_networks", "linear_algebra"],
            impact_level=4,
        ),
        CausalNode(
            id="transformers",
            name="Transformers",
            description="Attention-based architecture enabling parallel processing of sequences.",
            category="nlp",
            era="2017-present",
            key_papers=["Vaswani et al., 2017"],
            key_researchers=["Vaswani", "Shazeer", "Parmar"],
            prerequisites=["attention_mechanism", "deep_learning"],
            impact_level=5,
        ),
        CausalNode(
            id="attention_mechanism",
            name="Attention Mechanism",
            description="Selective focus on relevant parts of input data.",
            category="nlp",
            key_papers=["Bahdanau et al., 2014"],
            key_researchers=["Bahdanau"],
            prerequisites=["neural_networks", "statistics"],
            impact_level=4,
        ),
        CausalNode(
            id="llm",
            name="Large Language Models",
            description="Large neural networks trained on vast text corpora.",
            category="nlp",
            era="2018-present",
            key_papers=["Brown et al., 2020"],
            key_researchers=["Brown", "Devlin", "Radford"],
            prerequisites=["transformers", "scaling"],
            impact_level=5,
        ),
        CausalNode(
            id="scaling",
            name="Scaling Laws",
            description="Understanding how model performance scales with size and data.",
            category="theory",
            key_papers=["Kaplan et al., 2020"],
            key_researchers=["Kaplan"],
            prerequisites=["deep_learning"],
            impact_level=4,
        ),
        CausalNode(
            id="agents",
            name="Agentic Systems",
            description="Systems that act autonomously in environments over time.",
            category="agents",
            era="2020-present",
            key_researchers=["Silver", "Mnih"],
            prerequisites=["reinforcement_learning", "neural_networks"],
            impact_level=4,
        ),
        CausalNode(
            id="reinforcement_learning",
            name="Reinforcement Learning",
            description="Learning through interaction and feedback in environments.",
            category="learning_paradigms",
            key_papers=["Sutton & Barto, 1998"],
            key_researchers=["Sutton", "Barto"],
            prerequisites=["statistics", "neural_networks"],
            impact_level=4,
        ),
    ]
    
    for node in nodes:
        graph.add_node(node)
    
    # Add edges representing causal relationships
    edges = [
        # Prerequisites
        CausalEdge("linear_algebra", "neural_networks", EdgeType.PREREQUISITE),
        CausalEdge("statistics", "neural_networks", EdgeType.PREREQUISITE),
        CausalEdge("calculus", "gradient_descent", EdgeType.PREREQUISITE),
        CausalEdge("linear_algebra", "gradient_descent", EdgeType.PREREQUISITE),
        CausalEdge("neural_networks", "deep_learning", EdgeType.PREREQUISITE),
        CausalEdge("gradient_descent", "deep_learning", EdgeType.PREREQUISITE),
        CausalEdge("neural_networks", "convolutional_networks", EdgeType.PREREQUISITE),
        CausalEdge("linear_algebra", "convolutional_networks", EdgeType.PREREQUISITE),
        CausalEdge("attention_mechanism", "transformers", EdgeType.PREREQUISITE),
        CausalEdge("deep_learning", "transformers", EdgeType.PREREQUISITE),
        CausalEdge("transformers", "llm", EdgeType.PREREQUISITE),
        CausalEdge("scaling", "llm", EdgeType.PREREQUISITE),
        CausalEdge("deep_learning", "scaling", EdgeType.PREREQUISITE),
        CausalEdge("neural_networks", "attention_mechanism", EdgeType.PREREQUISITE),
        CausalEdge("statistics", "attention_mechanism", EdgeType.PREREQUISITE),
        CausalEdge("reinforcement_learning", "agents", EdgeType.PREREQUISITE),
        CausalEdge("neural_networks", "reinforcement_learning", EdgeType.PREREQUISITE),
        CausalEdge("statistics", "reinforcement_learning", EdgeType.PREREQUISITE),
        
        # Enablement
        CausalEdge("symbolic_ai", "neural_networks", EdgeType.ENABLES, explanation="Symbolic AI's limitations motivated the development of neural networks"),
        CausalEdge("neural_networks", "deep_learning", EdgeType.ENABLES),
        CausalEdge("deep_learning", "transformers", EdgeType.ENABLES),
        CausalEdge("transformers", "llm", EdgeType.ENABLES),
        CausalEdge("attention_mechanism", "transformers", EdgeType.ENABLES),
        CausalEdge("deep_learning", "convolutional_networks", EdgeType.ENABLES),
        CausalEdge("llm", "agents", EdgeType.ENABLES),
        
        # Derivation
        CausalEdge("gradient_descent", "deep_learning", EdgeType.DERIVES_FROM),
    ]
    
    for edge in edges:
        graph.add_edge(edge)
    
    return graph


def main():
    """Generate and save example causal graph."""
    print("Generating example causal graph...")
    graph = create_example_causal_graph()
    
    # Create data directory
    data_dir = Path(__file__).parent.parent / "data"
    data_dir.mkdir(exist_ok=True)
    
    # Save graph
    output_path = data_dir / "example_causal_graph.json"
    graph.to_json(str(output_path))
    
    print(f"✓ Causal graph saved to {output_path}")
    print(f"  {graph.summary()}")
    
    # Also print example relationships
    print("\nExample relationships:")
    print("-" * 50)
    
    # Find a node with prerequisites
    for node_id, node in list(graph.nodes.items())[:5]:
        prereqs = graph.get_prerequisites(node_id)
        if prereqs:
            print(f"{node.name} requires:")
            for p in prereqs:
                print(f"  - {p.name}")
    
    return 0


if __name__ == "__main__":
    exit(main())

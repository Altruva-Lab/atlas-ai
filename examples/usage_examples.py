"""
Basic usage examples for ATLAS-AI.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from atlas_ai import (
    CausalGraph,
    CausalNode,
    CausalEdge,
    CausalDataset,
    CausalDatasetBuilder,
    EdgeType,
)


def example_1_basic_causal_graph():
    """Example 1: Creating and using a basic causal graph."""
    print("\n" + "="*60)
    print("Example 1: Basic Causal Graph")
    print("="*60)
    
    # Create a simple graph
    graph = CausalGraph()
    
    # Add nodes
    math = CausalNode(
        id="mathematics",
        name="Mathematics",
        description="Mathematical foundations including algebra and calculus.",
        category="mathematics",
    )
    nn = CausalNode(
        id="neural_networks",
        name="Neural Networks",
        description="Artificial neural networks inspired by biological neurons.",
        category="neural_networks",
        prerequisites=["mathematics"],
    )
    deep = CausalNode(
        id="deep_learning",
        name="Deep Learning",
        description="Training deep neural networks with multiple layers.",
        category="neural_networks",
        prerequisites=["neural_networks"],
    )
    
    graph.add_node(math)
    graph.add_node(nn)
    graph.add_node(deep)
    
    # Add edges
    graph.add_edge(CausalEdge("mathematics", "neural_networks", EdgeType.PREREQUISITE))
    graph.add_edge(CausalEdge("neural_networks", "deep_learning", EdgeType.PREREQUISITE))
    graph.add_edge(CausalEdge("neural_networks", "deep_learning", EdgeType.ENABLES))
    
    print(f"\n✓ Created: {graph.summary()}")
    
    # Query the graph
    print("\nQuerying graph:")
    print(f"  - Prerequisite to Deep Learning: {[p.name for p in graph.get_prerequisites('deep_learning')]}")
    print(f"  - Enabled by Neural Networks: {[e.name for e in graph.get_enables('neural_networks')]}")


def example_2_dataset_generation():
    """Example 2: Generating training dataset from causal graph."""
    print("\n" + "="*60)
    print("Example 2: Dataset Generation")
    print("="*60)
    
    # Load example graph
    graph_path = Path(__file__).parent.parent / "data" / "example_causal_graph.json"
    if not graph_path.exists():
        print(f"\nGenerating example graph to {graph_path}...")
        from scripts.generate_example_graph import create_example_causal_graph
        graph = create_example_causal_graph()
        graph_path.parent.mkdir(exist_ok=True)
        graph.to_json(str(graph_path))
    else:
        graph = CausalGraph.from_json(str(graph_path))
    
    print(f"\n✓ Loaded: {graph.summary()}")
    
    # Generate dataset
    print("\nGenerating training dataset...")
    builder = CausalDatasetBuilder(graph)
    dataset = builder.build_full_dataset()
    
    print(f"✓ Generated {len(dataset)} training examples")
    print("\nDataset statistics:")
    stats = dataset.statistics()
    for key, value in stats.items():
        print(f"  - {key}: {value}")
    
    # Show sample example
    if len(dataset) > 0:
        sample = dataset[0]
        print(f"\nSample training example:")
        print(f"  Instruction: {sample.instruction}")
        print(f"  Input: {sample.input_text[:100]}...")
        print(f"  Output: {sample.output_text[:100]}...")


def example_3_causal_graph_json():
    """Example 3: Working with causal graphs in JSON format."""
    print("\n" + "="*60)
    print("Example 3: JSON Serialization")
    print("="*60)
    
    # Create simple graph
    graph = CausalGraph()
    
    node1 = CausalNode(
        id="concept_a",
        name="Concept A",
        description="First key concept",
        category="category1",
        impact_level=4,
    )
    node2 = CausalNode(
        id="concept_b",
        name="Concept B",
        description="Second concept builds on first",
        category="category1",
        prerequisites=["concept_a"],
        impact_level=5,
    )
    
    graph.add_node(node1)
    graph.add_node(node2)
    graph.add_edge(CausalEdge("concept_a", "concept_b", EdgeType.PREREQUISITE))
    
    # Save and load
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".json", mode="w", delete=False) as f:
        temp_path = f.name
    
    print(f"\nSaving graph to {temp_path}...")
    graph.to_json(temp_path)
    
    print("Loading graph from JSON...")
    loaded_graph = CausalGraph.from_json(temp_path)
    
    print(f"✓ Loaded: {loaded_graph.summary()}")
    
    # Verify
    print("\nVerifying loaded graph:")
    for node_id, node in loaded_graph.nodes.items():
        print(f"  - {node.name}: {len(node.prerequisites)} prerequisites")


def example_4_causal_paths():
    """Example 4: Finding causal paths in the graph."""
    print("\n" + "="*60)
    print("Example 4: Causal Path Finding")
    print("="*60)
    
    # Create a larger graph
    graph = CausalGraph()
    
    concepts = {
        "algebra": CausalNode("algebra", "Algebra", "Basic algebraic concepts", "math"),
        "calculus": CausalNode("calculus", "Calculus", "Differential and integral calculus", "math", prerequisites=["algebra"]),
        "linear_algebra": CausalNode("linear_algebra", "Linear Algebra", "Vectors and matrices", "math", prerequisites=["algebra"]),
        "neural_nets": CausalNode("neural_nets", "Neural Networks", "NN models", "ai", prerequisites=["linear_algebra", "calculus"]),
        "deep_learning": CausalNode("deep_learning", "Deep Learning", "Deep neural networks", "ai", prerequisites=["neural_nets"]),
    }
    
    for concept in concepts.values():
        graph.add_node(concept)
    
    graph.add_edge(CausalEdge("algebra", "calculus", EdgeType.PREREQUISITE))
    graph.add_edge(CausalEdge("algebra", "linear_algebra", EdgeType.PREREQUISITE))
    graph.add_edge(CausalEdge("linear_algebra", "neural_nets", EdgeType.PREREQUISITE))
    graph.add_edge(CausalEdge("calculus", "neural_nets", EdgeType.PREREQUISITE))
    graph.add_edge(CausalEdge("neural_nets", "deep_learning", EdgeType.PREREQUISITE))
    
    print(f"\n✓ Created: {graph.summary()}")
    
    # Find paths
    print("\nFinding causal paths:")
    path = graph.get_causal_path("algebra", "deep_learning")
    if path:
        path_names = " → ".join([graph.nodes[node_id].name for node_id in path])
        print(f"  Path from Algebra to Deep Learning:\n    {path_names}")
    
    # Transitive prerequisites
    print("\nFinding transitive prerequisites:")
    all_prereqs = graph.get_all_prerequisites_transitive("deep_learning")
    if all_prereqs:
        prereq_names = ", ".join([graph.nodes[p].name for p in all_prereqs])
        print(f"  All prerequisites for Deep Learning: {prereq_names}")


def main():
    """Run all examples."""
    print("\n" + "="*60)
    print("ATLAS-AI Usage Examples")
    print("="*60)
    
    try:
        example_1_basic_causal_graph()
        example_2_dataset_generation()
        example_3_causal_graph_json()
        example_4_causal_paths()
        
        print("\n" + "="*60)
        print("✓ All examples completed successfully!")
        print("="*60 + "\n")
        
        return 0
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())

#!/usr/bin/env python3
"""
Quick Start Guide for ATLAS-AI

This script demonstrates the complete workflow:
1. Create a causal graph
2. Generate training data
3. Load a model
4. Run inference
"""

import json
from pathlib import Path

from atlas_ai import (
    CausalGraph,
    CausalDatasetBuilder,
)


def quickstart():
    """Run the quickstart workflow."""
    
    print("\n" + "="*70)
    print("ATLAS-AI Quick Start")
    print("="*70)
    
    # Step 1: Generate example graph
    print("\n[Step 1] Generating example causal graph...")
    from scripts.generate_example_graph import create_example_causal_graph
    
    graph = create_example_causal_graph()
    
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    graph_path = data_dir / "example_causal_graph.json"
    graph.to_json(str(graph_path))
    print(f"✓ Saved: {graph_path}")
    print(f"  {graph.summary()}")
    
    # Step 2: Generate training dataset
    print("\n[Step 2] Generating training dataset...")
    builder = CausalDatasetBuilder(graph)
    dataset = builder.build_full_dataset()
    
    train_dataset, val_dataset = dataset.split(train_ratio=0.9)
    
    dataset_path = data_dir / "training_dataset.jsonl"
    dataset.save(str(dataset_path))
    print(f"✓ Saved: {dataset_path}")
    print(f"  Total examples: {len(dataset)}")
    print(f"  Train: {len(train_dataset)}, Validation: {len(val_dataset)}")
    
    # Step 3: Show sample training examples
    print("\n[Step 3] Sample training examples:")
    print("-" * 70)
    for i in range(min(2, len(dataset))):
        example = dataset[i]
        print(f"\nExample {i+1}:")
        print(f"  Q: {example.input_text[:80]}...")
        print(f"  A: {example.output_text[:100]}...")
    
    # Step 4: Show what's next
    print("\n" + "-" * 70)
    print("\n[Step 4] What's next?")
    print("\nTo fine-tune a model:")
    print("  python scripts/train.py \\")
    print(f"    --graph-path {graph_path} \\")
    print("    --model-name meta-llama/Llama-2-7b \\")
    print("    --output-dir ./models/atlas_ai_v1")
    
    print("\nTo run inference with a trained model:")
    print("  python scripts/infer.py \\")
    print("    --model-path ./models/atlas_ai_v1 \\")
    print("    --interactive")
    
    print("\nTo start the inference API:")
    print("  python -c \"from atlas_ai.api import run_api_server; \\")
    print("  run_api_server('./models/atlas_ai_v1')\"")
    
    print("\n" + "="*70)
    print("✓ Quickstart completed!")
    print("="*70 + "\n")


if __name__ == "__main__":
    quickstart()

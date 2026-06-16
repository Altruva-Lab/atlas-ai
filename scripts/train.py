#!/usr/bin/env python3
"""
End-to-end training script for ATLAS-AI.

Usage:
    python train.py --graph-path data/causal_graph.json --output-dir ./models/atlas_ai_v1
"""

import argparse
import json
from pathlib import Path

from atlas_ai import (
    CausalGraph,
    CausalDataset,
    AtlasAIFineTuner,
    FineTuningConfig,
)


def main():
    parser = argparse.ArgumentParser(
        description="Train ATLAS-AI on causal dataset",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--graph-path",
        type=str,
        required=True,
        help="Path to causal graph JSON file",
    )
    parser.add_argument(
        "--dataset-path",
        type=str,
        default=None,
        help="Path to existing training dataset (if not provided, will generate from graph)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="./models/atlas_ai_checkpoints",
        help="Directory to save model checkpoints",
    )
    parser.add_argument(
        "--model-name",
        type=str,
        default="meta-llama/Llama-2-7b",
        help="Base model to fine-tune",
    )
    parser.add_argument(
        "--epochs",
        type=int,
        default=3,
        help="Number of training epochs",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=4,
        help="Training batch size",
    )
    parser.add_argument(
        "--learning-rate",
        type=float,
        default=2e-4,
        help="Learning rate",
    )
    parser.add_argument(
        "--use-lora",
        action="store_true",
        default=True,
        help="Use LoRA (parameter-efficient fine-tuning)",
    )
    parser.add_argument(
        "--max-seq-length",
        type=int,
        default=512,
        help="Maximum sequence length",
    )
    
    args = parser.parse_args()
    
    # Verify inputs
    if not Path(args.graph_path).exists():
        print(f"Error: Graph file not found: {args.graph_path}")
        return 1
    
    print("=" * 80)
    print("ATLAS-AI Training Pipeline")
    print("=" * 80)
    
    # Load causal graph
    print(f"\n1. Loading causal graph from {args.graph_path}...")
    graph = CausalGraph.from_json(args.graph_path)
    print(f"   ✓ Loaded: {graph.summary()}")
    
    # Load or generate dataset
    print("\n2. Preparing training dataset...")
    if args.dataset_path and Path(args.dataset_path).exists():
        print(f"   Loading from {args.dataset_path}...")
        dataset = CausalDataset.load(args.dataset_path)
    else:
        print("   Generating from causal graph...")
        from atlas_ai.data import CausalDatasetBuilder
        builder = CausalDatasetBuilder(graph)
        dataset = builder.build_full_dataset()
        
        # Save dataset
        dataset_path = Path(args.output_dir) / "training_dataset.jsonl"
        dataset_path.parent.mkdir(parents=True, exist_ok=True)
        dataset.save(str(dataset_path))
        print(f"   ✓ Saved to {dataset_path}")
    
    print(f"   ✓ Dataset size: {len(dataset)} examples")
    stats = dataset.statistics()
    print(f"   ✓ Statistics: {json.dumps(stats, indent=2)}")
    
    # Split dataset
    print("\n3. Splitting dataset...")
    train_dataset, val_dataset = dataset.split(train_ratio=0.9)
    print(f"   ✓ Train: {len(train_dataset)} examples")
    print(f"   ✓ Validation: {len(val_dataset)} examples")
    
    # Create config
    print("\n4. Configuring fine-tuning...")
    config = FineTuningConfig(
        model_name=args.model_name,
        output_dir=args.output_dir,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        use_peft=args.use_lora,
        max_seq_length=args.max_seq_length,
    )
    print(f"   ✓ Model: {config.model_name}")
    print(f"   ✓ Learning rate: {config.learning_rate}")
    print(f"   ✓ LoRA enabled: {config.use_peft}")
    
    # Initialize fine-tuner
    print("\n5. Initializing fine-tuner...")
    finetuner = AtlasAIFineTuner(config)
    
    # Load model and tokenizer
    print("\n6. Loading model and tokenizer...")
    finetuner.load_model_and_tokenizer()
    
    # Train
    print("\n7. Starting training...")
    finetuner.train(train_dataset, val_dataset)
    
    # Save final model
    print("\n8. Saving fine-tuned model...")
    final_model_path = Path(args.output_dir) / "final_model"
    finetuner.save_model(str(final_model_path))
    
    print("\n" + "=" * 80)
    print("✓ Training completed successfully!")
    print(f"  Model saved to: {final_model_path}")
    print("=" * 80)
    
    return 0


if __name__ == "__main__":
    exit(main())

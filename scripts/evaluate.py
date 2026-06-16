#!/usr/bin/env python3
"""
Evaluate ATLAS-AI on causal reasoning tasks.

Usage:
    python evaluate.py --model-path ./models/atlas_ai_v1 --test-file data/test_examples.json
"""

import argparse
import json
from pathlib import Path

from atlas_ai import CausalReasoner, CausalReasoningEvaluator, evaluate_causal_reasoning


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate ATLAS-AI causal reasoning",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--model-path",
        type=str,
        required=True,
        help="Path to fine-tuned model",
    )
    parser.add_argument(
        "--test-file",
        type=str,
        required=True,
        help="Path to test examples JSON file",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="./evaluation_results",
        help="Directory to save evaluation results",
    )
    
    args = parser.parse_args()
    
    # Load test file
    if not Path(args.test_file).exists():
        print(f"Error: Test file not found: {args.test_file}")
        return 1
    
    print("Loading test file...")
    with open(args.test_file) as f:
        test_data = json.load(f)
    
    if isinstance(test_data, dict):
        test_examples = test_data.get("examples", [])
    else:
        test_examples = test_data
    
    print(f"✓ Loaded {len(test_examples)} test examples\n")
    
    # Load model
    print("Loading model...")
    model = CausalReasoner.from_pretrained(args.model_path)
    print("✓ Model loaded\n")
    
    # Run inference
    print("Running inference...")
    predictions = []
    for i, example in enumerate(test_examples):
        question = example.get("question", "")
        if not question:
            continue
        
        print(f"  [{i+1}/{len(test_examples)}] {question[:50]}...")
        
        answer = model.reason(
            question,
            max_new_tokens=256,
            temperature=0.5,
        )
        predictions.append(answer)
    
    print(f"✓ Generated {len(predictions)} predictions\n")
    
    # Evaluate
    print("Evaluating...")
    expected_concepts = [
        ex.get("expected_concepts", []) for ex in test_examples
    ]
    
    scores = evaluate_causal_reasoning(predictions, expected_concepts)
    
    print("\nEvaluation Results:")
    print("=" * 50)
    for metric, value in scores.items():
        print(f"  {metric}: {value:.4f}")
    print("=" * 50)
    
    # Save results
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    results = {
        "model": args.model_path,
        "test_file": args.test_file,
        "num_examples": len(test_examples),
        "scores": scores,
        "predictions": [
            {
                "question": ex.get("question", ""),
                "prediction": pred,
                "expected_concepts": ex.get("expected_concepts", []),
            }
            for ex, pred in zip(test_examples, predictions)
        ],
    }
    
    results_file = Path(args.output_dir) / "evaluation_results.json"
    with open(results_file, "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\n✓ Results saved to {results_file}")
    
    return 0


if __name__ == "__main__":
    exit(main())

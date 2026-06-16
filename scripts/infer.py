#!/usr/bin/env python3
"""
Inference script for ATLAS-AI.

Usage:
    python infer.py --model-path ./models/atlas_ai_v1 --question "Why did neural networks require gradient descent?"
"""

import argparse
import sys

from atlas_ai import CausalReasoner


def main():
    parser = argparse.ArgumentParser(
        description="Run inference with ATLAS-AI",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--model-path",
        type=str,
        required=True,
        help="Path to fine-tuned model",
    )
    parser.add_argument(
        "--question",
        type=str,
        default=None,
        help="Question to ask the model",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Run in interactive mode",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=256,
        help="Maximum tokens to generate",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.5,
        help="Sampling temperature",
    )
    
    args = parser.parse_args()
    
    # Load model
    print("Loading model...")
    try:
        model = CausalReasoner.from_pretrained(args.model_path)
    except Exception as e:
        print(f"Error loading model: {e}", file=sys.stderr)
        return 1
    
    print("✓ Model loaded\n")
    
    # Interactive mode
    if args.interactive:
        print("Entering interactive mode. Type 'quit' to exit.\n")
        while True:
            try:
                question = input("Q: ").strip()
                if question.lower() in ["quit", "exit", "q"]:
                    break
                if not question:
                    continue
                
                print("\nReasoning...")
                answer = model.reason(
                    question,
                    max_new_tokens=args.max_tokens,
                    temperature=args.temperature,
                )
                print(f"\nA: {answer}\n")
            except KeyboardInterrupt:
                print("\nExiting...")
                break
            except Exception as e:
                print(f"Error: {e}", file=sys.stderr)
    
    # Single question mode
    elif args.question:
        print(f"Q: {args.question}\n")
        print("Reasoning...")
        answer = model.reason(
            args.question,
            max_new_tokens=args.max_tokens,
            temperature=args.temperature,
        )
        print(f"\nA: {answer}\n")
    
    else:
        print("Please provide either --question or --interactive flag")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())

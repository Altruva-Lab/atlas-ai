"""
Dataset structures and loaders for training causal reasoning models.
"""

from typing import List, Dict, Optional, Tuple, Union
from dataclasses import dataclass, field, asdict
import json
from pathlib import Path
import random

from .causal_graph import CausalGraph, CausalNode, EdgeType


@dataclass
class CausalQAPair:
    """A question-answer pair grounded in causal relationships."""
    question: str
    answer: str
    context_nodes: List[str] = field(default_factory=list)  # Node IDs mentioned
    causal_relationships: List[Tuple[str, str]] = field(default_factory=list)  # (source, target) pairs
    difficulty: str = "medium"  # "easy", "medium", "hard"
    example_type: str = "causal_why"  # causal_why, prerequisite, enablement, breakthrough_next
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class TrainingExample:
    """A complete training example combining instruction, input, and expected output."""
    instruction: str
    input_text: str
    output_text: str
    qa_pair: Optional[CausalQAPair] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        data = {
            "instruction": self.instruction,
            "input": self.input_text,
            "output": self.output_text,
        }
        if self.qa_pair:
            data["metadata"] = self.qa_pair.to_dict()
        return data
    
    def format_for_training(self, format_type: str = "alpaca") -> str:
        """Format example for training (e.g., Alpaca format)."""
        if format_type == "alpaca":
            if self.input_text:
                return (
                    f"### Instruction:\n{self.instruction}\n\n"
                    f"### Input:\n{self.input_text}\n\n"
                    f"### Response:\n{self.output_text}"
                )
            else:
                return (
                    f"### Instruction:\n{self.instruction}\n\n"
                    f"### Response:\n{self.output_text}"
                )
        elif format_type == "chat":
            return f"Human: {self.instruction}\n{self.input_text}\nAssistant: {self.output_text}"
        else:
            return f"{self.instruction} {self.input_text} {self.output_text}"


class CausalDataset:
    """Dataset of causal training examples."""
    
    def __init__(self, examples: List[TrainingExample]):
        """Initialize with list of training examples."""
        self.examples = examples
    
    def __len__(self) -> int:
        return len(self.examples)
    
    def __getitem__(self, idx: int) -> TrainingExample:
        return self.examples[idx]
    
    def save(self, filepath: str) -> None:
        """Save dataset to JSON Lines format."""
        with open(filepath, 'w') as f:
            for example in self.examples:
                f.write(json.dumps(example.to_dict()) + '\n')
    
    @classmethod
    def load(cls, filepath: str) -> "CausalDataset":
        """Load dataset from JSON Lines format."""
        examples = []
        with open(filepath, 'r') as f:
            for line in f:
                data = json.loads(line)
                qa_pair = None
                if "metadata" in data:
                    qa_pair = CausalQAPair(**data["metadata"])
                example = TrainingExample(
                    instruction=data["instruction"],
                    input_text=data.get("input", ""),
                    output_text=data["output"],
                    qa_pair=qa_pair,
                )
                examples.append(example)
        return cls(examples)
    
    def format_for_training(self, format_type: str = "alpaca") -> List[str]:
        """Format all examples for training."""
        return [ex.format_for_training(format_type) for ex in self.examples]
    
    def split(self, train_ratio: float = 0.8) -> Tuple["CausalDataset", "CausalDataset"]:
        """Split into train and validation sets."""
        shuffled = self.examples.copy()
        random.shuffle(shuffled)
        
        split_idx = int(len(shuffled) * train_ratio)
        train_examples = shuffled[:split_idx]
        val_examples = shuffled[split_idx:]
        
        return CausalDataset(train_examples), CausalDataset(val_examples)
    
    def statistics(self) -> Dict:
        """Get dataset statistics."""
        difficulty_counts = {}
        type_counts = {}
        
        for ex in self.examples:
            if ex.qa_pair:
                diff = ex.qa_pair.difficulty
                etype = ex.qa_pair.example_type
                difficulty_counts[diff] = difficulty_counts.get(diff, 0) + 1
                type_counts[etype] = type_counts.get(etype, 0) + 1
        
        return {
            "total_examples": len(self.examples),
            "by_difficulty": difficulty_counts,
            "by_type": type_counts,
        }


class CausalDatasetBuilder:
    """Builder for creating training datasets from causal graphs."""
    
    def __init__(self, graph: CausalGraph):
        """Initialize with a causal graph."""
        self.graph = graph
        self.examples: List[TrainingExample] = []
    
    def generate_causal_why_questions(self) -> List[TrainingExample]:
        """Generate "Why did X happen?" questions from the graph."""
        examples = []
        
        for node_id, node in self.graph.nodes.items():
            # Get prerequisite nodes
            prereqs = self.graph.get_prerequisites(node_id)
            
            if prereqs:
                prereq_names = ", ".join([p.name for p in prereqs])
                question = f"Why was {node.name} necessary in AI's evolution?"
                
                explanation = (
                    f"{node.name} emerged as a necessary development because:\n\n"
                    f"**Prerequisites:** {prereq_names}\n\n"
                    f"**Description:** {node.description}\n\n"
                )
                
                if node.key_papers:
                    explanation += f"**Key papers:** {', '.join(node.key_papers[:3])}\n"
                
                instruction = "Answer the following question about AI evolution based on causal reasoning."
                example = TrainingExample(
                    instruction=instruction,
                    input_text=question,
                    output_text=explanation,
                    qa_pair=CausalQAPair(
                        question=question,
                        answer=explanation,
                        context_nodes=[node_id] + [p.id for p in prereqs],
                        example_type="causal_why",
                        difficulty="medium",
                    ),
                )
                examples.append(example)
        
        return examples
    
    def generate_prerequisite_questions(self) -> List[TrainingExample]:
        """Generate "What needs to come first?" questions."""
        examples = []
        
        for node_id, node in self.graph.nodes.items():
            prereqs = self.graph.get_prerequisites(node_id)
            
            if prereqs:
                question = f"What concepts must you understand before learning {node.name}?"
                prereq_names = [p.name for p in prereqs]
                
                answer = (
                    f"To properly understand {node.name}, you must first grasp:\n\n"
                    + "\n".join([f"- **{p.name}**: {p.description[:100]}..." for p in prereqs])
                    + f"\n\nThese are prerequisites because they form the mathematical and conceptual "
                    f"foundation upon which {node.name} is built."
                )
                
                instruction = "List and explain the prerequisite knowledge needed for a concept."
                example = TrainingExample(
                    instruction=instruction,
                    input_text=question,
                    output_text=answer,
                    qa_pair=CausalQAPair(
                        question=question,
                        answer=answer,
                        context_nodes=[node_id] + [p.id for p in prereqs],
                        example_type="prerequisite",
                        difficulty="easy",
                    ),
                )
                examples.append(example)
        
        return examples
    
    def generate_enablement_questions(self) -> List[TrainingExample]:
        """Generate "What does this enable?" questions."""
        examples = []
        
        for node_id, node in self.graph.nodes.items():
            enabled = self.graph.get_enables(node_id)
            
            if enabled:
                question = f"What breakthroughs were made possible by {node.name}?"
                enabled_names = [e.name for e in enabled]
                
                answer = (
                    f"{node.name} was a critical innovation that enabled:\n\n"
                    + "\n".join([f"- **{e.name}**: {e.description[:100]}..." for e in enabled])
                    + f"\n\nWithout {node.name}, these subsequent developments would not have been possible."
                )
                
                instruction = "Explain what new possibilities were opened by a given innovation."
                example = TrainingExample(
                    instruction=instruction,
                    input_text=question,
                    output_text=answer,
                    qa_pair=CausalQAPair(
                        question=question,
                        answer=answer,
                        context_nodes=[node_id] + [e.id for e in enabled],
                        example_type="enablement",
                        difficulty="medium",
                    ),
                )
                examples.append(example)
        
        return examples
    
    def build_full_dataset(self) -> CausalDataset:
        """Generate all types of training examples."""
        all_examples = []
        all_examples.extend(self.generate_causal_why_questions())
        all_examples.extend(self.generate_prerequisite_questions())
        all_examples.extend(self.generate_enablement_questions())
        
        return CausalDataset(all_examples)


def load_causal_dataset(
    graph_path: Optional[str] = None,
    dataset_path: Optional[str] = None,
    generate_from_graph: bool = False,
) -> CausalDataset:
    """
    Load or generate a causal dataset.
    
    Args:
        graph_path: Path to causal graph JSON file
        dataset_path: Path to existing dataset JSON Lines file
        generate_from_graph: If True, generate dataset from graph
    
    Returns:
        CausalDataset instance
    """
    if dataset_path and Path(dataset_path).exists():
        return CausalDataset.load(dataset_path)
    
    if generate_from_graph and graph_path:
        graph = CausalGraph.from_json(graph_path)
        builder = CausalDatasetBuilder(graph)
        return builder.build_full_dataset()
    
    raise ValueError("Either provide dataset_path or set generate_from_graph=True with graph_path")

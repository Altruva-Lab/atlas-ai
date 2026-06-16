"""
Evaluation metrics for assessing causal reasoning quality.
"""

from typing import List, Dict, Tuple
import re
from abc import ABC, abstractmethod


class CausalReasoningMetric(ABC):
    """Base class for causal reasoning evaluation metrics."""
    
    @abstractmethod
    def compute(self, predictions: List[str], references: List[str]) -> Dict[str, float]:
        """Compute the metric."""
        pass


class PrerequisiteRecallMetric(CausalReasoningMetric):
    """
    Measures whether model correctly identifies prerequisite concepts.
    Checks if key prerequisites are mentioned in the response.
    """
    
    def __init__(self, prereq_keywords: Dict[str, List[str]]):
        """
        Initialize with prerequisite keywords.
        
        Args:
            prereq_keywords: Dict mapping concept names to lists of keywords
                           that indicate the concept is mentioned
        """
        self.prereq_keywords = prereq_keywords
    
    def compute(self, predictions: List[str], references: List[str]) -> Dict[str, float]:
        """
        Compute recall@k for prerequisites mentioned.
        
        Returns:
            Dict with scores for different recall levels
        """
        scores = []
        
        for pred, ref in zip(predictions, references):
            pred_lower = pred.lower()
            # Count how many expected prerequisites are mentioned
            mentioned_count = 0
            for keywords in self.prereq_keywords.values():
                if any(kw.lower() in pred_lower for kw in keywords):
                    mentioned_count += 1
            
            recall = mentioned_count / len(self.prereq_keywords) if self.prereq_keywords else 0.0
            scores.append(recall)
        
        return {
            "prerequisite_recall": sum(scores) / len(scores) if scores else 0.0,
            "avg_prerequisites_mentioned": sum(scores) * len(self.prereq_keywords),
        }


class CausalChainCoherenceMetric(CausalReasoningMetric):
    """
    Measures logical coherence of causal chains in responses.
    Looks for causal connectives and logical structure.
    """
    
    CAUSAL_CONNECTIVES = [
        "because", "caused", "led to", "resulted in", "enabled",
        "required", "necessary", "prerequisite", "foundation",
        "breakthrough", "innovation", "solved", "problem",
    ]
    
    def compute(self, predictions: List[str], references: List[str]) -> Dict[str, float]:
        """
        Compute coherence score based on causal language.
        
        Returns:
            Dict with coherence scores
        """
        scores = []
        
        for pred in predictions:
            pred_lower = pred.lower()
            # Count causal connectives
            connective_count = sum(1 for conn in self.CAUSAL_CONNECTIVES if conn in pred_lower)
            # Normalize by text length (rough estimate)
            words = len(pred.split())
            coherence = min(1.0, connective_count / max(1, words / 50))  # Expect some per 50 words
            scores.append(coherence)
        
        return {
            "causal_coherence": sum(scores) / len(scores) if scores else 0.0,
        }


class FactualAccuracyMetric(CausalReasoningMetric):
    """
    Measures factual accuracy by checking against known facts.
    """
    
    def __init__(self, fact_database: Dict[str, List[str]]):
        """
        Initialize with a database of facts.
        
        Args:
            fact_database: Dict mapping statements to lists of required keywords
        """
        self.fact_database = fact_database
    
    def compute(self, predictions: List[str], references: List[str]) -> Dict[str, float]:
        """
        Compute accuracy of facts mentioned.
        
        Returns:
            Dict with accuracy scores
        """
        correct_facts = []
        total_checkable = 0
        
        for pred in predictions:
            pred_lower = pred.lower()
            for statement, keywords in self.fact_database.items():
                total_checkable += 1
                if all(kw.lower() in pred_lower for kw in keywords):
                    correct_facts.append(1)
                else:
                    correct_facts.append(0)
        
        accuracy = sum(correct_facts) / len(correct_facts) if correct_facts else 0.0
        return {
            "factual_accuracy": accuracy,
        }


class CausalReasoningEvaluator:
    """Evaluator for causal reasoning model outputs."""
    
    def __init__(
        self,
        prereq_keywords: Dict[str, List[str]] = None,
        fact_database: Dict[str, List[str]] = None,
    ):
        """Initialize evaluator with metrics."""
        self.metrics = []
        
        if prereq_keywords:
            self.metrics.append(PrerequisiteRecallMetric(prereq_keywords))
        
        self.metrics.append(CausalChainCoherenceMetric())
        
        if fact_database:
            self.metrics.append(FactualAccuracyMetric(fact_database))
    
    def evaluate(
        self,
        predictions: List[str],
        references: List[str] = None,
    ) -> Dict[str, float]:
        """
        Evaluate predictions using all metrics.
        
        Args:
            predictions: Model outputs to evaluate
            references: Optional reference answers
        
        Returns:
            Dict with all metric scores
        """
        if references is None:
            references = [""] * len(predictions)
        
        all_scores = {}
        for metric in self.metrics:
            scores = metric.compute(predictions, references)
            all_scores.update(scores)
        
        return all_scores


def evaluate_causal_reasoning(
    model_outputs: List[str],
    expected_concepts: List[List[str]],
) -> Dict[str, float]:
    """
    Quick evaluation of causal reasoning outputs.
    
    Args:
        model_outputs: List of model responses
        expected_concepts: For each output, list of concepts that should be mentioned
    
    Returns:
        Dict with evaluation scores
    """
    # Concept recall
    recalls = []
    for output, concepts in zip(model_outputs, expected_concepts):
        output_lower = output.lower()
        mentioned = sum(1 for concept in concepts if concept.lower() in output_lower)
        recall = mentioned / len(concepts) if concepts else 0.0
        recalls.append(recall)
    
    # Causal language
    causal_words = ["because", "caused", "led", "resulted", "enabled", "prerequisite"]
    causal_counts = []
    for output in model_outputs:
        output_lower = output.lower()
        count = sum(1 for word in causal_words if word in output_lower)
        causal_counts.append(count)
    
    return {
        "concept_recall": sum(recalls) / len(recalls) if recalls else 0.0,
        "avg_causal_language_density": sum(causal_counts) / max(1, sum(len(o.split()) for o in model_outputs)) * 100,
        "responses_with_causal_language": sum(1 for c in causal_counts if c > 0) / len(causal_counts) if causal_counts else 0.0,
    }

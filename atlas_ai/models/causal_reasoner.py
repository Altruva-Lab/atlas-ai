"""
Model loading and inference utilities for ATLAS-AI.
"""

import torch
from typing import Optional, Dict, List
from transformers import AutoTokenizer, AutoModelForCausalLM
import json
import os


class CausalReasoner:
    """Wrapper for loading and running the fine-tuned ATLAS-AI model."""
    
    def __init__(
        self,
        model_name_or_path: str,
        device: Optional[str] = None,
        use_fp16: bool = True,
    ):
        """
        Initialize the CausalReasoner.
        
        Args:
            model_name_or_path: Model ID on Hugging Face Hub or local path
            device: Device to load model on (auto-select if None)
            use_fp16: Use half precision for faster inference
        """
        self.model_name = model_name_or_path
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.use_fp16 = use_fp16
        
        self.tokenizer = None
        self.model = None
        self.config = {}
        
        self._load_model()
    
    def _load_model(self) -> None:
        """Load the model and tokenizer."""
        print(f"Loading model from {self.model_name} on device: {self.device}")
        
        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Load model
        dtype = torch.float16 if self.use_fp16 else torch.float32
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype=dtype,
            device_map=self.device,
        )
        
        self.model.eval()
        print(f"Model loaded successfully on {self.device}")
        
        # Try to load finetuning config if available
        try:
            config_path = os.path.join(self.model_name, "finetuning_config.json")
            if os.path.exists(config_path):
                with open(config_path) as f:
                    self.config = json.load(f)
        except Exception:
            pass
    
    @classmethod
    def from_pretrained(
        cls,
        model_name_or_path: str,
        device: Optional[str] = None,
        use_fp16: bool = True,
    ) -> "CausalReasoner":
        """Load a pretrained ATLAS-AI model."""
        return cls(model_name_or_path, device, use_fp16)
    
    def generate(
        self,
        prompt: str,
        max_new_tokens: int = 256,
        temperature: float = 0.7,
        top_p: float = 0.95,
        top_k: int = 50,
        do_sample: bool = True,
        num_beams: int = 1,
    ) -> str:
        """
        Generate a response to a prompt.
        
        Args:
            prompt: Input prompt
            max_new_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            top_p: Nucleus sampling parameter
            top_k: Top-k sampling parameter
            do_sample: Whether to use sampling
            num_beams: Number of beams for beam search
        
        Returns:
            Generated text
        """
        # Encode prompt
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
        
        # Generate
        with torch.no_grad():
            output_ids = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_p=top_p,
                top_k=top_k,
                do_sample=do_sample,
                num_beams=num_beams,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
            )
        
        # Decode
        output_text = self.tokenizer.decode(output_ids[0], skip_special_tokens=True)
        return output_text
    
    def reason(
        self,
        question: str,
        context: Optional[str] = None,
        max_new_tokens: int = 512,
        temperature: float = 0.5,
    ) -> str:
        """
        Answer a causal reasoning question about AI evolution.
        
        Args:
            question: The question to answer
            context: Optional context or preamble
            max_new_tokens: Maximum response length
            temperature: Lower temperature for more focused answers
        
        Returns:
            The model's reasoning response
        """
        # Build prompt
        if context:
            prompt = f"{context}\n\nQuestion: {question}\n\nAnswer:"
        else:
            prompt = f"Question: {question}\n\nAnswer:"
        
        return self.generate(
            prompt,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            do_sample=False,  # Use deterministic decoding for reasoning
        )
    
    def explain_causal_chain(
        self,
        concept: str,
        max_new_tokens: int = 512,
    ) -> str:
        """
        Explain the causal chain leading to a concept.
        
        Args:
            concept: The AI concept to explain
            max_new_tokens: Maximum response length
        
        Returns:
            Explanation of prerequisites and enablement
        """
        prompt = (
            f"Explain the causal chain that led to the development of {concept} "
            f"in AI. What prerequisites were necessary? What problems did it solve?"
        )
        return self.reason(prompt, max_new_tokens=max_new_tokens)
    
    def predict_next_breakthrough(
        self,
        current_state: str,
        max_new_tokens: int = 256,
    ) -> str:
        """
        Predict the next likely breakthrough given current state.
        
        Args:
            current_state: Description of current AI landscape
            max_new_tokens: Maximum response length
        
        Returns:
            Prediction of next likely breakthrough
        """
        prompt = (
            f"Given the current state of AI research: {current_state}\n\n"
            f"What is the most likely next breakthrough? What constraint is "
            f"most pressing that would drive the next innovation?"
        )
        return self.reason(prompt, max_new_tokens=max_new_tokens)
    
    def answer_why_question(
        self,
        topic: str,
        max_new_tokens: int = 512,
    ) -> str:
        """
        Answer 'why' questions about AI evolution.
        
        Args:
            topic: The topic to explain
            max_new_tokens: Maximum response length
        
        Returns:
            Answer explaining the causal reasoning
        """
        prompt = f"Why did {topic} become necessary in AI's evolution? Explain the causal chain."
        return self.reason(prompt, max_new_tokens=max_new_tokens)

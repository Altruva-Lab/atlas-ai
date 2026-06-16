"""
Fine-tuning pipeline for ATLAS-AI using Hugging Face Transformers.
"""

import os
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
import torch
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling,
)
from datasets import Dataset
import json

from ..data import CausalDataset, TrainingExample


@dataclass
class FineTuningConfig:
    """Configuration for fine-tuning a model."""
    model_name: str = "meta-llama/Llama-2-7b"  # or other base model
    output_dir: str = "./atlas_ai_checkpoints"
    num_train_epochs: int = 3
    per_device_train_batch_size: int = 4
    per_device_eval_batch_size: int = 4
    gradient_accumulation_steps: int = 4
    learning_rate: float = 2e-4
    warmup_steps: int = 100
    weight_decay: float = 0.01
    max_grad_norm: float = 1.0
    max_seq_length: int = 512
    save_strategy: str = "steps"
    save_steps: int = 500
    eval_strategy: str = "steps"
    eval_steps: int = 500
    logging_steps: int = 100
    seed: int = 42
    fp16: bool = True
    use_peft: bool = True  # Use parameter-efficient fine-tuning (LoRA)
    lora_r: int = 8
    lora_alpha: int = 16
    lora_dropout: float = 0.1
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            k: v for k, v in self.__dict__.items()
            if k not in ["use_peft", "lora_r", "lora_alpha", "lora_dropout"]
        }


class AtlasAIFineTuner:
    """Fine-tunes a base model on ATLAS-AI causal dataset."""
    
    def __init__(self, config: FineTuningConfig):
        """Initialize fine-tuner with configuration."""
        self.config = config
        self.tokenizer = None
        self.model = None
        self.trainer = None
        self._setup_environment()
    
    def _setup_environment(self) -> None:
        """Setup training environment."""
        os.makedirs(self.config.output_dir, exist_ok=True)
        
        # Set random seeds
        torch.manual_seed(self.config.seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(self.config.seed)
    
    def load_model_and_tokenizer(self) -> None:
        """Load base model and tokenizer from Hugging Face Hub."""
        print(f"Loading model: {self.config.model_name}")
        
        self.tokenizer = AutoTokenizer.from_pretrained(self.config.model_name)
        
        # Set padding token if not set
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Load model with gradient checkpointing for memory efficiency
        self.model = AutoModelForCausalLM.from_pretrained(
            self.config.model_name,
            torch_dtype=torch.float16 if self.config.fp16 else torch.float32,
            device_map="auto",
            attn_implementation="flash_attention_2" if torch.cuda.is_available() else None,
        )
        
        # Enable gradient checkpointing to save memory
        if self.config.fp16:
            self.model.gradient_checkpointing_enable()
        
        # Apply LoRA if configured
        if self.config.use_peft:
            self._apply_lora()
        
        print(f"Model loaded: {self.model}")
        print(f"Trainable parameters: {self._count_trainable_params()}")
    
    def _apply_lora(self) -> None:
        """Apply LoRA (Low-Rank Adaptation) to the model."""
        try:
            from peft import get_peft_model, LoraConfig, TaskType
            
            lora_config = LoraConfig(
                r=self.config.lora_r,
                lora_alpha=self.config.lora_alpha,
                target_modules=["q_proj", "v_proj"],  # Adjust based on model architecture
                lora_dropout=self.config.lora_dropout,
                bias="none",
                task_type=TaskType.CAUSAL_LM,
            )
            
            self.model = get_peft_model(self.model, lora_config)
            print("LoRA applied successfully")
        except ImportError:
            print("PEFT not installed, skipping LoRA. Install with: pip install peft")
    
    def _count_trainable_params(self) -> int:
        """Count trainable parameters in the model."""
        return sum(p.numel() for p in self.model.parameters() if p.requires_grad)
    
    def prepare_dataset(
        self,
        dataset: CausalDataset,
        format_type: str = "alpaca",
    ) -> Dataset:
        """Prepare dataset for training."""
        print(f"Preparing {len(dataset)} examples for training...")
        
        # Format examples
        formatted_texts = dataset.format_for_training(format_type)
        
        # Create HuggingFace Dataset
        hf_dataset = Dataset.from_dict({
            "text": formatted_texts
        })
        
        # Tokenize
        def tokenize_function(examples):
            outputs = self.tokenizer(
                examples["text"],
                truncation=True,
                max_length=self.config.max_seq_length,
                return_overflowing_tokens=True,
                return_length=True,
            )
            return outputs
        
        tokenized_dataset = hf_dataset.map(
            tokenize_function,
            batched=True,
            num_proc=4,
            remove_columns=hf_dataset.column_names,
        )
        
        print(f"Tokenized dataset size: {len(tokenized_dataset)}")
        return tokenized_dataset
    
    def train(
        self,
        train_dataset: CausalDataset,
        eval_dataset: Optional[CausalDataset] = None,
        resume_from_checkpoint: Optional[str] = None,
    ) -> None:
        """Train the model."""
        # Prepare datasets
        train_hf = self.prepare_dataset(train_dataset)
        eval_hf = self.prepare_dataset(eval_dataset) if eval_dataset else None
        
        # Create training arguments
        training_args = TrainingArguments(
            output_dir=self.config.output_dir,
            num_train_epochs=self.config.num_train_epochs,
            per_device_train_batch_size=self.config.per_device_train_batch_size,
            per_device_eval_batch_size=self.config.per_device_eval_batch_size,
            gradient_accumulation_steps=self.config.gradient_accumulation_steps,
            learning_rate=self.config.learning_rate,
            warmup_steps=self.config.warmup_steps,
            weight_decay=self.config.weight_decay,
            max_grad_norm=self.config.max_grad_norm,
            save_strategy=self.config.save_strategy,
            save_steps=self.config.save_steps,
            eval_strategy=self.config.eval_strategy if eval_hf else "no",
            eval_steps=self.config.eval_steps if eval_hf else None,
            logging_steps=self.config.logging_steps,
            fp16=self.config.fp16,
            seed=self.config.seed,
            report_to=["tensorboard"],
            save_safetensors=False,
        )
        
        # Create data collator
        data_collator = DataCollatorForLanguageModeling(
            tokenizer=self.tokenizer,
            mlm=False,
        )
        
        # Create trainer
        self.trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=train_hf,
            eval_dataset=eval_hf,
            data_collator=data_collator,
        )
        
        print("Starting training...")
        self.trainer.train(resume_from_checkpoint=resume_from_checkpoint)
        print(f"Training completed. Model saved to {self.config.output_dir}")
    
    def save_model(self, output_dir: str) -> None:
        """Save the fine-tuned model and tokenizer."""
        if self.model is None:
            raise ValueError("Model not loaded. Call load_model_and_tokenizer first.")
        
        os.makedirs(output_dir, exist_ok=True)
        
        # Save model
        if self.config.use_peft:
            self.model.save_pretrained(output_dir)
        else:
            self.model.save_pretrained(output_dir)
        
        # Save tokenizer
        self.tokenizer.save_pretrained(output_dir)
        
        # Save config
        with open(os.path.join(output_dir, "finetuning_config.json"), "w") as f:
            json.dump(self.config.to_dict(), f, indent=2)
        
        print(f"Model and tokenizer saved to {output_dir}")
    
    def push_to_hub(
        self,
        repo_name: str,
        repo_organization: Optional[str] = None,
    ) -> None:
        """Push the fine-tuned model to Hugging Face Hub."""
        if self.model is None:
            raise ValueError("Model not loaded. Call load_model_and_tokenizer first.")
        
        try:
            if self.config.use_peft:
                # Push PEFT model
                self.model.push_to_hub(repo_name, organization=repo_organization)
            else:
                # Push full model
                self.model.push_to_hub(repo_name, organization=repo_organization)
            
            # Push tokenizer
            self.tokenizer.push_to_hub(repo_name, organization=repo_organization)
            
            print(f"Model and tokenizer pushed to hub: {repo_name}")
        except Exception as e:
            print(f"Error pushing to hub: {e}")

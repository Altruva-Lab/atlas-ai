# ATLAS-AI Architecture & Implementation Guide

## System Overview

ATLAS-AI is a fine-tuned language model system for causal reasoning about AI evolution. The architecture consists of four main components:

```
┌─────────────────────────────────────────────────────────┐
│                  ATLAS-AI System                         │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────┐      ┌──────────────┐                │
│  │ Causal Graph │      │   Training   │                │
│  │  (Data)      │─────▶│   Dataset    │                │
│  └──────────────┘      │  (Builder)   │                │
│        △               └──────────────┘                │
│        │                      │                         │
│        └──────────┬───────────┘                         │
│                   ▼                                      │
│          ┌──────────────────┐                          │
│          │  Fine-Tuning     │                          │
│          │  (Trainer)       │                          │
│          └──────────────────┘                          │
│                   │                                     │
│                   ▼                                     │
│          ┌──────────────────┐                          │
│          │   Fine-tuned     │                          │
│          │   Model Weights  │                          │
│          └──────────────────┘                          │
│                   │                                     │
│        ┌──────────┼──────────┐                         │
│        ▼          ▼          ▼                          │
│   ┌────────┐ ┌────────┐ ┌────────┐                    │
│   │ Python │ │  API   │ │  CLI   │                    │
│   │Interface│ │ Server │ │Scripts │                    │
│   └────────┘ └────────┘ └────────┘                    │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Data Layer (`atlas_ai/data/`)

#### CausalGraph (`causal_graph.py`)
Directed acyclic graph representing causal relationships:
- **CausalNode**: Represents AI concepts
  - Stores metadata (name, description, era, impact level)
  - Tracks prerequisites and relationships
  - Can be serialized to JSON

- **CausalEdge**: Directed relationship types
  - PREREQUISITE: Required before another concept
  - ENABLES: Makes another concept possible
  - REPLACES: Supersedes another concept
  - DERIVES_FROM: Derived from another concept
  - SOLVES: Solves a problem
  - CREATES_PROBLEM: Creates a new problem

- **CausalGraph**: Graph container
  - Methods: add_node(), add_edge(), get_prerequisites(), get_enables()
  - Path finding: get_causal_path(), get_all_prerequisites_transitive()
  - Serialization: to_json(), from_json()

#### Dataset (`dataset.py`)
Training data generation and management:
- **CausalQAPair**: Question-answer pair with metadata
- **TrainingExample**: Formatted training examples
- **CausalDataset**: Dataset container with split/save functionality
- **CausalDatasetBuilder**: Generates training data from causal graphs
  - Automatic question generation (why/prerequisite/enablement)
  - Multi-format support (Alpaca, Chat)

### 2. Fine-tuning Layer (`atlas_ai/fine_tuning/`)

#### Trainer (`trainer.py`)
- **FineTuningConfig**: Configuration dataclass
  - Model selection, hyperparameters, optimization settings
  - LoRA configuration for parameter-efficient fine-tuning
  - Training/evaluation strategy

- **AtlasAIFineTuner**: Main training orchestrator
  - Model loading with PEFT/LoRA support
  - Dataset preparation and tokenization
  - Training loop using HuggingFace Trainer
  - Model saving and Hub integration

Key features:
- Gradient checkpointing for memory efficiency
- Flash Attention support for compatible GPUs
- LoRA for 10x fewer trainable parameters
- Automatic mixed precision (FP16)

### 3. Inference Layer (`atlas_ai/models/`)

#### CausalReasoner (`causal_reasoner.py`)
Main interface for model inference:
- **Methods**:
  - `generate()`: Raw text generation
  - `reason()`: Answer general questions
  - `explain_causal_chain()`: Explain concept prerequisites and impacts
  - `answer_why_question()`: Answer "why" questions
  - `predict_next_breakthrough()`: Predict future developments

- **Features**:
  - Automatic model/tokenizer loading
  - Configurable sampling parameters
  - Device management (CPU/GPU/MPS)
  - Half-precision support

### 4. API Layer (`atlas_ai/api.py`)

FastAPI-based inference server:
- **Endpoints**:
  - `GET /health`: Server health check
  - `POST /reason`: Answer causal questions
  - `POST /explain-causal-chain`: Explain concept chains
  - `POST /predict-breakthrough`: Predict next innovations
  - `POST /why`: Answer "why" questions
- Interactive API docs: `http://localhost:8000/docs`

### 5. Evaluation (`atlas_ai/utils/`)

Metrics for assessing causal reasoning:
- **PrerequisiteRecallMetric**: Checks if prerequisites are mentioned
- **CausalChainCoherenceMetric**: Evaluates logical coherence
- **FactualAccuracyMetric**: Validates factual content
- **CausalReasoningEvaluator**: Combines multiple metrics

## Data Flow

### Training Pipeline
```
Causal Graph JSON
    ↓
Load CausalGraph
    ↓
CausalDatasetBuilder
    ├─ Generate "why" questions
    ├─ Generate prerequisite questions
    └─ Generate enablement questions
    ↓
CausalDataset (JSONL)
    ↓
Split (90/10)
    ├─ Train Dataset
    └─ Val Dataset
    ↓
Tokenize + Format
    ↓
HuggingFace Trainer
    ├─ Load Base Model
    ├─ Apply LoRA
    ├─ Train
    └─ Save Checkpoints
    ↓
Fine-tuned Model Weights
    ├─ Save to disk
    └─ Push to HuggingFace Hub
```

### Inference Pipeline
```
Question Input
    ↓
CausalReasoner
    ├─ Load Base Model
    ├─ Load Fine-tuned Weights
    └─ Load Tokenizer
    ↓
Prompt Formatting
    ↓
Tokenization
    ↓
Model.generate()
    ├─ Temperature/Sampling
    ├─ Token generation
    └─ Decoding
    ↓
Response Output
```

## Configuration Options

### Model Selection
```python
# Recommended models (balance quality/speed)
"meta-llama/Llama-2-7b"
"mistralai/Mistral-7B-v0.1"

# Larger models for better reasoning
"meta-llama/Llama-2-13b"
"meta-llama/Llama-2-70b"
```

### Training Hyperparameters
- Learning Rate: 2e-4 (default)
- Batch Size: 4-8 (adjust for available memory)
- Epochs: 3-5 (prevents overfitting on small datasets)
- LoRA Rank: 8-16 (balance quality/memory)
- Max Sequence Length: 256-512

### Inference Parameters
- Temperature: 0.5 (focused) to 0.9 (creative)
- Top-p: 0.95 (nucleus sampling)
- Max Tokens: 256-512

## Performance Considerations

### Memory Usage
| Phase | Model Size | Memory | GPU |
|-------|-----------|--------|-----|
| Inference | 7B | ~14GB | Single GPU |
| Fine-tuning (LoRA) | 7B | ~20GB | Single GPU |
| Fine-tuning (full) | 7B | ~28GB | Single/Multi GPU |

### Training Time (approximate)
- Dataset: 100-200 examples
- Batch Size: 4
- Epochs: 3
- Time: 1-3 hours (7B model on V100)

### Inference Speed
- Latency: 100-500ms per token
- Throughput: 2-10 tokens/sec on consumer GPU

## Extension Points

### Custom Causal Graphs
Create domain-specific graphs in JSON:
```json
{
  "nodes": {
    "concept_id": {
      "id": "concept_id",
      "name": "Concept Name",
      "description": "...",
      "category": "category",
      "prerequisites": ["other_id"]
    }
  },
  "edges": [
    {
      "source_id": "a",
      "target_id": "b",
      "edge_type": "prerequisite"
    }
  ]
}
```

### Custom Evaluation Metrics
Implement `CausalReasoningMetric` interface:
```python
class CustomMetric(CausalReasoningMetric):
    def compute(self, predictions, references):
        # Your metric logic
        return {"metric_name": score}
```

### Integration with Other Systems
- Use inference API for downstream tasks
- Export model to ONNX/TensorRT
- Integrate with ATLAS-SDK for system generation

## Deployment Scenarios

### Development
```bash
python scripts/infer.py --model-path ./models/atlas_ai_v1 --interactive
```

### Production API
```bash
# Docker container
docker run -p 8000:8000 atlas-ai-api:latest

# Or directly
python -c "from atlas_ai.api import run_api_server; run_api_server(model_path)"
```

### Batch Processing
```python
from atlas_ai import CausalReasoner
model = CausalReasoner.from_pretrained(model_path)
results = [model.reason(q) for q in questions]
```

## Roadmap

### Phase 1 (Current)
- ✓ Core data structures
- ✓ Dataset generation
- ✓ Fine-tuning pipeline
- ✓ Basic inference

### Phase 2
- Improved evaluation metrics
- Multi-model ensemble support
- Caching and optimization

### Phase 3
- Integration with ATLAS-SDK
- Production deployment patterns
- Advanced reasoning capabilities

## Dependencies

Core:
- `torch`: Deep learning framework
- `transformers`: Model implementations
- `datasets`: Data loading
- `peft`: Parameter-efficient fine-tuning

Optional:
- `fastapi`: API server
- `uvicorn`: ASGI server
- `tensorboard`: Training visualization

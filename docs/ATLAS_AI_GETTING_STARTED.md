# ATLAS-AI: Getting Started

ATLAS-AI is a fine-tuned language model that understands the **causal evolution of artificial intelligence**. It teaches why AI systems are built the way they are, grounded in the ATLAS curriculum.

## ⚡ Quick Start (5 minutes)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate example causal graph and training data
python scripts/quickstart.py

# 3. View generated data
ls -la data/
cat data/training_dataset.jsonl | head -5
```

## 📦 Installation

### Prerequisites
- Python 3.8+
- 8GB+ RAM (16GB+ with GPU)
- CUDA 11.8+ for GPU support (optional but recommended)

### Setup

```bash
# Clone and navigate
git clone https://github.com/altruva-lab/atlas-ai.git
cd atlas-ai

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
python -c "import atlas_ai; print(f'ATLAS-AI v{atlas_ai.__version__} ✓')"
```

## 🎯 Basic Usage Examples

### Example 1: Load and Query a Causal Graph

```python
from atlas_ai import CausalGraph

# Load the example causal graph
graph = CausalGraph.from_json("data/example_causal_graph.json")

# Find prerequisites
prerequisites = graph.get_prerequisites("deep_learning")
print("Prerequisites for Deep Learning:")
for p in prerequisites:
    print(f"  - {p.name}: {p.description}")

# Find causal paths
path = graph.get_causal_path("mathematics", "transformers")
if path:
    path_str = " → ".join([graph.nodes[n].name for n in path])
    print(f"\nCausal path: {path_str}")
```

### Example 2: Generate Training Dataset

```python
from atlas_ai import CausalGraph, CausalDatasetBuilder

# Load graph and generate dataset
graph = CausalGraph.from_json("data/example_causal_graph.json")
builder = CausalDatasetBuilder(graph)
dataset = builder.build_full_dataset()

print(f"Generated {len(dataset)} training examples")

# Split and save
train_dataset, val_dataset = dataset.split(train_ratio=0.9)
dataset.save("data/training_dataset.jsonl")

# View sample
sample = dataset[0]
print(f"\nSample Q: {sample.input_text}")
print(f"Sample A: {sample.output_text[:100]}...")
```

### Example 3: Run Inference

```python
from atlas_ai import CausalReasoner

# Load a pretrained model
# For demo, we'll use a base model (in practice, use your fine-tuned model)
model = CausalReasoner.from_pretrained("mistralai/Mistral-7B-v0.1")

# Ask causal questions
question = "Why was attention necessary for natural language processing?"
answer = model.reason(question, max_new_tokens=256)
print(f"Q: {question}")
print(f"A: {answer}")

# Explain causal chains
explanation = model.explain_causal_chain("Transformers")
print(f"\nExplanation: {explanation}")
```

## 🚀 Complete Workflow

### Step 1: Generate/Prepare Causal Graph

```bash
# Generate example graph with AI concepts
python scripts/generate_example_graph.py

# Or load/modify your own graph
# See docs/ATLAS_AI_GUIDE.md for creating custom graphs
```

### Step 2: Generate Training Data

```bash
python scripts/quickstart.py
```

### Step 3: Fine-tune a Model

```bash
python scripts/train.py \
  --graph-path data/example_causal_graph.json \
  --model-name meta-llama/Llama-2-7b \
  --output-dir ./models/atlas_ai_v1 \
  --epochs 3 \
  --batch-size 4 \
  --use-lora
```

**Note**: First fine-tuning run will download the base model (~4GB for Llama-2-7B)

### Step 4: Run Inference

```bash
# Interactive mode
python scripts/infer.py \
  --model-path ./models/atlas_ai_v1 \
  --interactive

# Single question
python scripts/infer.py \
  --model-path ./models/atlas_ai_v1 \
  --question "Why did reinforcement learning become essential?"
```

### Step 5: Evaluate Performance

```bash
python scripts/evaluate.py \
  --model-path ./models/atlas_ai_v1 \
  --test-file data/test_examples.json \
  --output-dir ./evaluation_results
```

## 🔌 API Server

Start an interactive API for your model:

```bash
python -c "from atlas_ai.api import run_api_server; \
  run_api_server('./models/atlas_ai_v1')"
```

Then test endpoints:

```bash
# Reason endpoint
curl -X POST http://localhost:8000/reason \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Why was gradient descent necessary?",
    "max_tokens": 256
  }'

# Explain causal chain
curl -X POST http://localhost:8000/explain-causal-chain \
  -H "Content-Type: application/json" \
  -d '{"concept": "Neural Networks", "max_tokens": 512}'

# View API docs
open http://localhost:8000/docs
```

## 📚 Project Structure

```
atlas_ai/
├── data/                    # Data structures
│   ├── causal_graph.py     # CausalGraph, CausalNode, CausalEdge
│   └── dataset.py          # Dataset generation and loading
├── fine_tuning/            # Training pipeline
│   └── trainer.py          # AtlasAIFineTuner
├── models/                 # Inference
│   └── causal_reasoner.py  # CausalReasoner
├── utils/                  # Evaluation
│   └── evaluation.py       # Metrics for causal reasoning
└── api.py                  # FastAPI server

scripts/
├── train.py               # Fine-tuning script
├── infer.py              # Inference script
├── evaluate.py           # Evaluation script
├── generate_example_graph.py  # Generate example data
└── quickstart.py         # Quick setup guide

examples/
└── usage_examples.py     # Comprehensive examples

docs/
├── GETTING_STARTED.md    # This file
├── ATLAS_AI_GUIDE.md     # Detailed usage guide
└── LINEAGE_GUIDE.md      # ATLAS curriculum reference
```

## 🎓 Key Concepts

### Causal Graph
A graph representing causal relationships in AI evolution:
- **Nodes**: AI concepts (Neural Networks, Transformers, etc.)
- **Edges**: Relationships (PREREQUISITE, ENABLES, REPLACES, etc.)

### Training Dataset Types
The system generates four types of training examples:
1. **"Why" Questions**: Explain why a concept was necessary
2. **Prerequisite Questions**: List required knowledge
3. **Enablement Questions**: Describe what a concept enables
4. **Breakthrough Questions**: Predict next innovations

### CausalReasoner
Main inference interface:
```python
model = CausalReasoner.from_pretrained(model_path)
answer = model.reason(question)                    # General questions
answer = model.explain_causal_chain(concept)       # Causal chains
answer = model.answer_why_question(topic)          # "Why" questions
answer = model.predict_next_breakthrough(state)    # Predictions
```

## 📖 Examples

See `examples/usage_examples.py` for:
- Creating causal graphs
- Generating datasets
- JSON serialization
- Path finding in causal graphs

Run examples:
```bash
python examples/usage_examples.py
```

## 🔧 Advanced Configuration

### Custom LoRA Configuration

```python
from atlas_ai import FineTuningConfig, AtlasAIFineTuner

config = FineTuningConfig(
    model_name="meta-llama/Llama-2-13b",
    lora_r=16,           # LoRA rank
    lora_alpha=32,       # LoRA scaling
    lora_dropout=0.05,
    learning_rate=1e-4,
    per_device_train_batch_size=2,
)

trainer = AtlasAIFineTuner(config)
trainer.load_model_and_tokenizer()
trainer.train(train_dataset, val_dataset)
```

### Custom Causal Graph

```python
from atlas_ai import CausalGraph, CausalNode, CausalEdge, EdgeType

graph = CausalGraph()

# Add your concepts
node = CausalNode(
    id="my_concept",
    name="My Concept",
    description="Description",
    category="category",
    prerequisites=["other_concept"],
)
graph.add_node(node)

# Save and use
graph.to_json("my_graph.json")
```

## 🐛 Troubleshooting

### GPU Memory Issues
```python
# Use smaller model
--model-name "mistralai/Mistral-7B-v0.1"

# Reduce batch size
--batch-size 1

# Reduce sequence length
--max-seq-length 256

# LoRA is enabled by default for memory efficiency
```

### Slow Training
- Check GPU usage: `nvidia-smi`
- Ensure CUDA is available: `python -c "import torch; print(torch.cuda.is_available())"`
- Use Flash Attention (automatically enabled for compatible GPUs)

### Model Download Issues
- Requires HuggingFace Hub access: `huggingface-cli login`
- Check disk space (models are 4-70GB depending on size)
- Try `pip install --upgrade huggingface-hub`

## 📊 Model Comparison

| Model | Size | Speed | Memory | Reasoning Quality |
|-------|------|-------|--------|-------------------|
| Mistral-7B | 7B | ⚡⚡⚡ | 16GB | ⭐⭐⭐ |
| Llama-2-7B | 7B | ⭐⭐ | 16GB | ⭐⭐⭐ |
| Llama-2-13B | 13B | ⭐⭐ | 28GB | ⭐⭐⭐⭐ |
| Llama-2-70B | 70B | ⭐ | 140GB | ⭐⭐⭐⭐⭐ |

## 📝 Next Steps

1. **Customize the causal graph** with your domain concepts
2. **Fine-tune on larger models** for better reasoning
3. **Evaluate on domain benchmarks** specific to your use case
4. **Deploy as API** for production use
5. **Integrate with ATLAS-SDK** for system generation

## 🤝 Contributing

Contributions welcome! Areas of focus:
- New causal graph datasets
- Improved evaluation metrics
- Benchmark datasets
- Documentation and examples

## 📄 License

Apache License 2.0 - See LICENSE file

## 🔗 Resources

- [Main README](../README.md)
- [ATLAS-AI Guide](./ATLAS_AI_GUIDE.md)
- [LINEAGE Curriculum](./LINEAGE_GUIDE.md)
- [ATLAS Ecosystem](./ECOSYSTEM_GUIDE.md)
- [Installation Guide](./INSTALLATION.md)

## ❓ Support

- **Issues**: [GitHub Issues](https://github.com/altruva-lab/atlas-ai/issues)
- **Discussions**: [GitHub Discussions](https://github.com/altruva-lab/atlas-ai/discussions)
- **Documentation**: See `docs/` folder

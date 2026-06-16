# Atlas SDK - Getting Started Guide

## 5-Minute Quick Start

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/altruva-labs/atlas-sdk.git
cd atlas-sdk

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Atlas SDK
pip install -e .
```

### 2. Generate Your First System Design

```bash
# Simple usage
atlas-sdk generate "fraud detection for credit card transactions"
```

That's it! You'll see a complete system design with architecture, code templates, and evolution path.

### 3. Explore the Output

The generated design includes:
- **Problem Interpretation** - How the system understands your problem
- **Lineage Mapping** - Which AI stages are appropriate
- **Multi-Stage Architecture** - Three complete system designs
- **Project Scaffold** - Folder structure for development
- **Bootstrap Code** - Starting templates
- **Evolution Path** - How to upgrade your system

## What is Atlas SDK?

Atlas SDK generates complete AI system architectures from your problem description. Instead of picking random models, it grounds system design in the **Lineage** - the causal evolution of AI:

1. **GOFAI** (Symbolic AI)
2. **Classical ML** (Statistics)
3. **Deep Learning** (Neural Networks)
4. **Reinforcement Learning** (Interactive)
5. **Autonomous Agents** (Perception-Action)
6. **MCP Orchestration** (Multi-Agent)

## Key Concepts

### Problem Statement
Describe what you want to build in natural language:
- "fraud detection system"
- "customer recommendation engine"
- "autonomous research assistant"

### AI Evolution Stages
Each stage emerged because the previous stage hit limitations:
- GOFAI: Rules-based, fully deterministic
- Classical ML: Statistical, handles uncertainty
- Deep Learning: Neural networks, learns representations
- RL: Learns from interaction
- Agents: Continuous adaptation
- Orchestration: System-level complexity

### Multi-Stage Design
Always get THREE system designs:
1. **Stage 1**: Simple, fast, interpretable baseline
2. **Stage 2**: More powerful, handles complexity
3. **Stage 3**: Advanced, autonomous, scalable

Each stage is complete with architecture, code, and clear upgrade path.

## Examples

### Example 1: Fraud Detection

```bash
atlas-sdk generate "fraud detection for credit card transactions with real-time processing and compliance requirements"
```

Output includes:
- Classical ML baseline (fast, explainable)
- Deep Learning version (higher accuracy)
- Autonomous agent (adapts to new fraud patterns)

### Example 2: Research Assistant

```bash
atlas-sdk generate "autonomous research assistant that searches academic papers and synthesizes findings"
```

Output includes:
- Classical retrieval baseline
- Deep learning NLP system
- Autonomous multi-agent orchestration

## Using the Output

### 1. Folder Structure

Use the generated scaffold:
```
fraud-detection-ai/
├── src/
│   ├── core/
│   ├── models/
│   ├── agents/
│   └── api/
├── data/
├── config/
└── tests/
```

### 2. Bootstrap Code

Start implementing with provided templates for:
- main.py - Entry point
- Data pipeline
- Model classes
- API server
- Requirements.txt

### 3. Evolution Path

Follow the defined upgrade strategy:
- Start with Stage 1
- Test and validate
- Move to Stage 2 when ready
- Evolve to Stage 3 for advanced needs

## Python API

Use Atlas SDK as a library:

```python
from atlas_sdk.generator.system_generator import SystemGenerator

# Initialize
generator = SystemGenerator()

# Generate design
design = generator.generate(
    "Build a customer support chatbot with NLP capabilities"
)

# Access components
print(design.problem_interpretation)
print(design.lineage_mapping)
print(design.multi_stage_architecture)
print(design.formatted_output)
```

## Common Tasks

### Save Design to File

```bash
atlas-sdk generate "your problem" -o design.json
```

### Pretty Print Output

```bash
atlas-sdk generate "your problem" --pretty
```

### Learn About AI Evolution

```bash
atlas-sdk info lineage
```

## Documentation

- **[Developer Guide](docs/DEVELOPER_GUIDE.md)** - Detailed technical guide
- **[Lineage Guide](docs/LINEAGE_GUIDE.md)** - Understanding AI evolution
- **[API Reference](docs/API_REFERENCE.md)** - Complete API docs
- **[Examples](examples/)** - Detailed example systems
- **[Contributing](CONTRIBUTING.md)** - How to contribute

## Troubleshooting

### "atlas-sdk: command not found"
```bash
pip install -e .
```

### "ModuleNotFoundError"
Ensure virtual environment is activated:
```bash
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
```

### Tests failing
Install dev dependencies:
```bash
pip install -r requirements-dev.txt
```

## Next Steps

1. **Try Examples** - Run the example problems
2. **Read the Lineage** - Understand AI evolution
3. **Generate Your System** - Build your own design
4. **Implement** - Use the scaffold and code
5. **Contribute** - Help improve Atlas SDK

## Key Features

✨ **Intelligent Classification** - Understands your problem  
🧬 **Lineage Aware** - Grounds design in AI evolution  
📐 **Multi-Stage Design** - Complete architecture at each level  
📦 **Project Scaffold** - Ready-to-develop structure  
💾 **Bootstrap Code** - Starting templates for implementation  
🛣️ **Evolution Paths** - Clear upgrade strategy  
📚 **Complete Documentation** - Everything explained  

## Philosophy

Atlas SDK is built on the principle that AI systems should be designed from:

**Problem → Constraints → Appropriate AI Paradigm → Architecture**

Not from random model selection or chasing the latest trend.

Every decision is grounded in understanding WHY each AI stage exists and WHEN to use it.

## Community

- Report bugs: [GitHub Issues](https://github.com/altruva-labs/atlas-sdk/issues)
- Ask questions: [GitHub Discussions](https://github.com/altruva-labs/atlas-sdk/discussions)
- Contribute: See [CONTRIBUTING](CONTRIBUTING.md)

## Questions?

Check the documentation or open an issue on GitHub!

---

**Happy System Building! 🚀**

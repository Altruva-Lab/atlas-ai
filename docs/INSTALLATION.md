# Atlas SDK - Installation & Setup Guide

## Prerequisites

- Python 3.8 or higher
- pip or conda package manager
- Git (for development installation)

## Quick Installation

### Option 1: Development Installation

Perfect for contributors and those wanting the latest features.

```bash
# Clone the repository
git clone https://github.com/altruva-labs/atlas-sdk.git
cd atlas-sdk

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in editable mode with development dependencies
pip install -e .
pip install -r requirements-dev.txt
```

### Option 2: Standard Installation (Coming Soon)

```bash
pip install atlas-sdk
```

## Verification

Verify the installation:

```bash
# Check CLI works
atlas-sdk --help

# Test Python import
python -c "from atlas_sdk import SystemGenerator; print('Atlas SDK installed successfully!')"
```

## Development Setup

### Environment Configuration

1. **Create a `.env` file** (optional):
```bash
export LOG_LEVEL=INFO
export DEBUG=False
```

2. **Configure IDE** (VS Code example):
```json
{
    "python.defaultInterpreterPath": "${workspaceFolder}/venv/bin/python",
    "python.linting.enabled": true,
    "python.linting.flake8Enabled": true,
    "[python]": {
        "editor.formatOnSave": true,
        "editor.defaultFormatter": "ms-python.python"
    }
}
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=atlas_sdk

# Run specific test file
pytest tests/test_core.py

# Run verbose output
pytest -v
```

### Code Quality

```bash
# Format code with black
black atlas_sdk/ tests/

# Lint with flake8
flake8 atlas_sdk/ tests/

# Type check with mypy
mypy atlas_sdk/

# All checks
make check
```

## Project Structure Overview

```
atlas-sdk/
├── atlas_sdk/           # Main package
│   ├── core/           # Core components
│   ├── architecture/   # Architecture design
│   ├── generator/      # System generation
│   ├── scaffold/       # Project scaffolding
│   ├── utils/          # Utilities
│   ├── lineage/        # AI evolution knowledge
│   └── cli.py          # Command-line interface
├── tests/              # Test suite
├── docs/               # Documentation
├── examples/           # Usage examples
├── setup.py            # Package setup
├── requirements.txt    # Dependencies
└── README.md           # Project README
```

## Common Tasks

### Generate Your First System Design

```bash
# Simple usage
atlas-sdk generate "fraud detection system"

# With output file
atlas-sdk generate "fraud detection system" -o fraud_design.json

# With pretty printing
atlas-sdk generate "fraud detection system" --pretty
```

### Use as a Library

```python
from atlas_sdk.generator.system_generator import SystemGenerator

generator = SystemGenerator()
design = generator.generate("your problem description")

# Access results
print(design.formatted_output)
print(design.design_assumptions)
```

### Contributing

See [CONTRIBUTING](CONTRIBUTING) for detailed contribution guidelines.

## Troubleshooting

### Issue: "atlas-sdk: command not found"

**Solution**: Reinstall with development mode:
```bash
pip install -e .
```

### Issue: ImportError when importing atlas_sdk

**Solution**: Ensure virtual environment is activated:
```bash
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate      # Windows
pip install -e .
```

### Issue: Tests failing

**Solution**: Ensure test dependencies installed:
```bash
pip install -r requirements-dev.txt
```

## Getting Help

- 📖 [Documentation](docs/)
- 🔧 [Developer Guide](docs/DEVELOPER_GUIDE.md)
- 📚 [Lineage Guide](docs/LINEAGE_GUIDE.md)
- 💬 [GitHub Discussions](https://github.com/altruva-labs/atlas-sdk/discussions)
- 🐛 [GitHub Issues](https://github.com/altruva-labs/atlas-sdk/issues)

## Next Steps

1. Read the [Getting Started Guide](docs/getting_started.md)
2. Explore [Examples](examples/)
3. Review [API Reference](docs/API_REFERENCE.md)
4. Check out [Contributing Guidelines](CONTRIBUTING)

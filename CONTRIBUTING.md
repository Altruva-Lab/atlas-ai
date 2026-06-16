# Contributing to Atlas SDK

## Welcome!

Thank you for considering contributing to Atlas SDK. This document provides guidelines and instructions for contributing.

## Before You Start

**Important**: Please ensure you have thoroughly read and understood the [Lineage Project](https://github.com/altruva-labs/lineage) before contributing. Understanding the causal evolution of AI systems is fundamental to contributing meaningfully to this project.

## Code of Conduct

- Be respectful and inclusive
- Focus on the code and ideas, not personal criticisms
- Help create a welcoming environment for all contributors

## Getting Started

### 1. Fork and Setup

```bash
# Fork the repository on GitHub
# Clone your fork
git clone https://github.com/YOUR-USERNAME/atlas-sdk.git
cd atlas-sdk

# Add upstream remote
git remote add upstream https://github.com/altruva-labs/atlas-sdk.git

# Setup development environment
python -m venv venv
source venv/bin/activate
pip install -r requirements-dev.txt
pip install -e .
```

### 2. Create a Branch

```bash
# Update from upstream
git fetch upstream
git checkout upstream/main

# Create feature branch
git checkout -b feature/your-feature-name
# or for bugfixes
git checkout -b bugfix/issue-description
```

## Development Workflow

### Code Style

- Follow PEP 8
- Use type hints
- Write docstrings for all public functions
- Use descriptive variable names

### Testing

```bash
# Write tests for new features
# Add tests in tests/ directory

# Run tests before committing
pytest tests/

# Ensure coverage
pytest --cov=atlas_sdk tests/
```

### Documentation

- Update docstrings with changes
- Update relevant markdown files in docs/
- Add examples for new features
- Keep LINEAGE_GUIDE.md accurate

## Making Changes

### Process

1. **Identify the issue**: Find existing GitHub issue or create one
2. **Understand the context**: Read relevant code and documentation
3. **Implement changes**: Write code following style guide
4. **Test thoroughly**: Unit tests, integration tests, manual testing
5. **Document**: Update docstrings and documentation
6. **Commit**: Use clear, descriptive commit messages

### Commit Messages

```
type(scope): subject

Detailed description if needed.

Fixes: #issue-number
```

**Types**:
- feat: New feature
- fix: Bug fix
- docs: Documentation
- style: Code style
- refactor: Code refactoring
- test: Adding tests
- chore: Maintenance

**Example**:
```
feat(lineage_mapper): add support for custom stage definitions

Allows users to define custom lineage stages through configuration.
Includes validation and documentation.

Fixes: #42
```

### Pull Requests

1. **Update from upstream**:
```bash
git fetch upstream
git rebase upstream/main
```

2. **Push to your fork**:
```bash
git push origin your-branch-name
```

3. **Create Pull Request** on GitHub with:
   - Clear title describing the change
   - Reference to related issue(s)
   - Description of what changed and why
   - Any breaking changes highlighted

## Contribution Areas

### High Priority

- [ ] Expanding AI problem classification patterns
- [ ] Adding new lineage stage definitions
- [ ] Performance optimizations
- [ ] Documentation improvements
- [ ] Example systems

### Medium Priority

- [ ] UI/CLI improvements
- [ ] Output format options
- [ ] Template expansion
- [ ] Configuration options

### Lower Priority

- [ ] Additional languages/frameworks
- [ ] Visualization tools
- [ ] Analytics features

## Documentation

### What Needs Documentation

1. **New classes/functions**: Docstrings
2. **Configuration options**: Update config documentation
3. **New lineage stages**: Update LINEAGE_GUIDE.md
4. **Usage examples**: Add to examples/
5. **API changes**: Update API_REFERENCE.md

### Documentation Standards

```python
def my_function(param1: str, param2: int) -> dict:
    """
    Brief one-line description.
    
    Longer description explaining what the function does,
    why you might use it, and important details.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Description of return value
        
    Raises:
        ValueError: When validation fails
        TypeError: When type is incorrect
        
    Example:
        >>> result = my_function("input", 42)
        >>> print(result)
    """
    pass
```

## Review Process

1. **Automated Checks**:
   - Tests must pass
   - Code coverage maintained
   - Linting passes

2. **Code Review**:
   - At least one maintainer review
   - Address feedback
   - Discuss design decisions if needed

3. **Merge**:
   - Squash and merge for features
   - Keep history for important fixes

## Reporting Issues

### Bug Reports

Include:
- Python version
- Atlas SDK version
- Minimal code to reproduce
- Expected vs actual behavior
- Relevant error messages/stack traces

### Feature Requests

Include:
- Use case description
- Why it's needed
- Proposed implementation (if applicable)
- Related to any lineage stage

## Getting Help

- **Questions**: Use GitHub Discussions
- **Design advice**: Start discussion before implementation
- **Code review**: Ask for review on draft PR
- **Documentation**: Ask for clarification

## Recognition

Contributors are recognized in:
- CONTRIBUTORS.md
- GitHub contributors page
- Release notes

## Licensing

By contributing, you agree that your contributions will be licensed under the MIT License.

## Questions?

- Open an issue for questions
- Check existing discussions
- Read the [Lineage Project](https://github.com/altruva-labs/lineage)

Thank you for contributing to Atlas SDK and advancing the understanding of AI systems!

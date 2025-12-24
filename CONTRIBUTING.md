# Contributing to Factory Debug

Thank you for your interest in contributing to Factory Debug! This document provides guidelines and instructions for contributing to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [How to Contribute](#how-to-contribute)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Pull Request Process](#pull-request-process)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Features](#suggesting-features)

## Code of Conduct

This project adheres to a Code of Conduct that all contributors are expected to follow. Please read [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) before contributing.

## Getting Started

### Prerequisites

- Python 3.10 or higher
- [uv](https://github.com/astral-sh/uv) package manager
- Git
- API key from Anthropic or OpenAI (for testing)

### Development Setup

1. **Fork the Repository**

   Fork the Factory Debug repository to your GitHub account.

2. **Clone Your Fork**

   ```bash
   git clone https://github.com/YOUR_USERNAME/Factory-Debug.git
   cd Factory-Debug
   ```

3. **Add Upstream Remote**

   ```bash
   git remote add upstream https://github.com/ruslanmv/Factory-Debug.git
   ```

4. **Install Development Dependencies**

   ```bash
   make install-dev
   ```

   Or using uv directly:

   ```bash
   uv pip install -e ".[dev]"
   ```

5. **Set Up Pre-commit Hooks**

   ```bash
   pre-commit install
   ```

6. **Configure Environment**

   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

## How to Contribute

### Types of Contributions

We welcome various types of contributions:

- **Bug fixes**: Fix issues reported in the issue tracker
- **Features**: Implement new features or enhancements
- **Documentation**: Improve documentation, examples, or tutorials
- **Tests**: Add or improve test coverage
- **Code quality**: Refactoring, performance improvements, or code cleanup

### Contribution Workflow

1. **Create a Branch**

   ```bash
   git checkout -b feature/your-feature-name
   ```

   Branch naming conventions:
   - `feature/` - for new features
   - `bugfix/` - for bug fixes
   - `docs/` - for documentation changes
   - `refactor/` - for code refactoring
   - `test/` - for test additions/improvements

2. **Make Your Changes**

   - Write clear, concise code
   - Follow the coding standards
   - Add tests for new functionality
   - Update documentation as needed

3. **Test Your Changes**

   ```bash
   # Run tests
   make test

   # Run linting
   make lint

   # Run formatting
   make format

   # Run all quality checks
   make check
   ```

4. **Commit Your Changes**

   ```bash
   git add .
   git commit -m "Description of your changes"
   ```

   Commit message guidelines:
   - Use present tense ("Add feature" not "Added feature")
   - Use imperative mood ("Move cursor to..." not "Moves cursor to...")
   - First line should be 50 characters or less
   - Reference issues and pull requests liberally

5. **Push to Your Fork**

   ```bash
   git push origin feature/your-feature-name
   ```

6. **Create a Pull Request**

   - Go to the Factory Debug repository
   - Click "New Pull Request"
   - Select your fork and branch
   - Fill out the PR template
   - Submit the pull request

## Coding Standards

### Python Style Guide

Factory Debug follows PEP 8 with some additional requirements:

- **Line length**: Maximum 88 characters (Black default)
- **Imports**: Sorted with isort
- **Type hints**: Required for all function signatures
- **Docstrings**: Required for all public modules, classes, and functions

### Code Formatting

We use the following tools:

- **Black**: Code formatting
- **isort**: Import sorting
- **Ruff**: Linting
- **mypy**: Type checking

Run all formatters:

```bash
make format
```

### Documentation Style

- Use Google-style docstrings
- Include type information in docstrings
- Provide examples where appropriate
- Keep documentation up to date with code changes

Example:

```python
def analyze_file(file_path: Path) -> AnalysisResult:
    """
    Analyze a code file for bugs and issues.

    Args:
        file_path: Path to the file to analyze.

    Returns:
        AnalysisResult with analysis findings.

    Raises:
        AnalyzerError: If analysis fails.

    Example:
        >>> result = await analyze_file(Path("example.py"))
        >>> print(result.bugs_found)
        5
    """
    pass
```

## Testing Guidelines

### Writing Tests

- Write tests for all new functionality
- Maintain or improve code coverage
- Use descriptive test names
- Follow the Arrange-Act-Assert pattern

Example:

```python
def test_bug_creation() -> None:
    """Test creating a valid Bug."""
    # Arrange
    bug_data = {
        "id": "BUG-001",
        "file_path": "/path/to/file.py",
        "line_number": 42,
        "severity": SeverityLevel.HIGH,
        "category": BugCategory.LOGIC,
        "description": "Null pointer exception",
        "code_snippet": "x = None\nx.method()",
        "confidence": 0.95,
    }

    # Act
    bug = Bug(**bug_data)

    # Assert
    assert bug.id == "BUG-001"
    assert bug.severity == SeverityLevel.HIGH
```

### Running Tests

```bash
# Run all tests
make test

# Run with coverage
make test-cov

# Run specific test file
pytest tests/test_models.py

# Run specific test
pytest tests/test_models.py::TestBug::test_bug_creation

# Run in verbose mode
pytest -v
```

### Test Coverage

- Aim for at least 80% code coverage
- Focus on testing critical paths and edge cases
- Don't sacrifice test quality for coverage numbers

## Pull Request Process

### Before Submitting

1. Ensure all tests pass
2. Run code quality checks
3. Update documentation
4. Add entry to CHANGELOG (if applicable)
5. Rebase on latest main branch

### PR Description Template

```markdown
## Description
Brief description of the changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Refactoring
- [ ] Performance improvement

## Related Issues
Fixes #(issue number)

## Testing
Describe the tests you ran and how to reproduce

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex code
- [ ] Documentation updated
- [ ] Tests added/updated
- [ ] All tests pass
- [ ] No new warnings
```

### Review Process

1. At least one maintainer review is required
2. All CI checks must pass
3. Address review feedback promptly
4. Keep discussions professional and constructive
5. Once approved, a maintainer will merge your PR

## Reporting Bugs

### Before Reporting

1. Check if the bug has already been reported
2. Verify you're using the latest version
3. Try to reproduce with minimal example

### Bug Report Template

```markdown
**Describe the bug**
Clear and concise description

**To Reproduce**
Steps to reproduce:
1. Go to '...'
2. Click on '...'
3. See error

**Expected behavior**
What you expected to happen

**Actual behavior**
What actually happened

**Environment:**
- OS: [e.g., Ubuntu 22.04]
- Python version: [e.g., 3.10.5]
- Factory Debug version: [e.g., 1.0.0]
- AI Provider: [e.g., Anthropic Claude]

**Additional context**
Any other relevant information
```

## Suggesting Features

### Before Suggesting

1. Check if the feature has already been suggested
2. Consider if it fits the project scope
3. Think about implementation complexity

### Feature Request Template

```markdown
**Is your feature request related to a problem?**
Clear description of the problem

**Describe the solution you'd like**
What you want to happen

**Describe alternatives you've considered**
Other approaches you've thought about

**Additional context**
Any other relevant information

**Would you like to implement this feature?**
Yes/No
```

## Development Tips

### Useful Commands

```bash
# Show all available make commands
make help

# Install dependencies
make install-dev

# Run tests with coverage
make test-cov

# Format and lint code
make check

# Build distribution
make build

# Clean build artifacts
make clean
```

### IDE Setup

#### VS Code

Recommended extensions:
- Python
- Pylance
- Black Formatter
- Ruff
- Better Comments

#### PyCharm

- Enable Black as external tool
- Configure isort integration
- Set up mypy as external tool

## Questions?

If you have questions:

1. Check the [documentation](README.md)
2. Search existing issues
3. Open a new issue with the "question" label
4. Reach out to maintainers

## Recognition

Contributors will be acknowledged in:
- CONTRIBUTORS.md file
- Release notes
- Project README

Thank you for contributing to Factory Debug!

---

**Author:** Ruslan Magana
**Website:** [ruslanmv.com](https://ruslanmv.com)
**License:** Apache 2.0

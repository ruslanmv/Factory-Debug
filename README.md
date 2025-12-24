# Factory Debug

<div align="center">

![Factory Debug Logo](./assets/logo-small.jpg)

**AI-Powered Autonomous Debugging Tool**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Type checked: mypy](https://img.shields.io/badge/type%20checked-mypy-blue.svg)](http://mypy-lang.org/)

[Features](#features) • [Installation](#installation) • [Usage](#usage) • [Documentation](#documentation) • [Contributing](#contributing)

</div>

---

## About

**Factory Debug** is a revolutionary AI-powered debugging tool that automatically detects and fixes bugs in your code. By leveraging state-of-the-art language models from Anthropic (Claude) and OpenAI, Factory Debug analyzes your code, identifies potential issues, and generates intelligent fixes autonomously.

This groundbreaking tool extends the power of AI into the debugging process, offering a smart, automated solution while maintaining human oversight. Whether you're dealing with syntax errors, runtime bugs, logic issues, or performance problems, Factory Debug provides comprehensive analysis and actionable solutions.

### Why Factory Debug?

- 🚀 **Save Time**: Automate the tedious process of bug detection and fixing
- 🧠 **AI-Powered**: Leverages cutting-edge language models for intelligent analysis
- 🔍 **Comprehensive**: Detects syntax, runtime, logic, performance, and security issues
- 🛡️ **Safe**: Creates automatic backups before applying any fixes
- ⚡ **Fast**: Analyzes entire codebases quickly and efficiently
- 🎯 **Accurate**: High-confidence bug detection with detailed explanations

### Author

**Ruslan Magana**
Website: [ruslanmv.com](https://ruslanmv.com)
License: Apache 2.0

---

## Features

### Core Capabilities

- **AI-Powered Bug Detection**: Automatically identifies bugs using state-of-the-art language models
- **Autonomous Code Analysis**: Understands program logic and structure to diagnose issues effectively
- **Intelligent Fix Generation**: Creates contextual, accurate fixes with detailed explanations
- **Multi-Language Support**: Works with Python, JavaScript, Java, C++, and many more languages
- **Iterative Debugging**: Supports multiple debugging iterations for complex issues
- **Backup System**: Automatically backs up files before applying fixes
- **Severity Classification**: Categorizes bugs by severity (critical, high, medium, low, info)
- **Category Detection**: Identifies bug types (syntax, runtime, logic, performance, security, style)
- **Rich CLI Interface**: Beautiful command-line interface with progress indicators and tables
- **Configurable**: Flexible configuration via environment variables or config files

### Bug Categories

Factory Debug can detect and fix issues in the following categories:

- **Syntax Errors**: Missing parentheses, invalid syntax, indentation errors
- **Runtime Errors**: Null pointer exceptions, type errors, division by zero
- **Logic Bugs**: Incorrect conditions, off-by-one errors, infinite loops
- **Performance Issues**: Inefficient algorithms, memory leaks, unnecessary computations
- **Security Vulnerabilities**: SQL injection, XSS, insecure dependencies
- **Style Issues**: PEP 8 violations, code smells, best practice violations

---

## Installation

### Prerequisites

- Python 3.10 or higher
- [uv](https://github.com/astral-sh/uv) package manager
- API key from [Anthropic](https://www.anthropic.com) or [OpenAI](https://openai.com)

### Install uv

```bash
# On macOS and Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Install Factory Debug

#### Option 1: From Source (Recommended)

```bash
# Clone the repository
git clone https://github.com/ruslanmv/Factory-Debug.git
cd Factory-Debug

# Install dependencies using uv
make install

# Or for development with all tools
make install-dev
```

#### Option 2: Using uv directly

```bash
# Install from source
uv pip install -e .

# Or with development dependencies
uv pip install -e ".[dev]"
```

### Configuration

1. Create a `.env` file in your project directory:

```bash
# Initialize configuration
factory-debug init
```

2. Copy `.env.example` to `.env` and add your API keys:

```bash
cp .env.example .env
```

3. Edit `.env` with your configuration:

```env
# AI Provider (anthropic or openai)
AI_PROVIDER=anthropic
AI_MODEL=claude-3-5-sonnet-20241022
ANTHROPIC_API_KEY=your_api_key_here

# Or use OpenAI
# AI_PROVIDER=openai
# AI_MODEL=gpt-4
# OPENAI_API_KEY=your_api_key_here

# Debugging Configuration
MAX_ITERATIONS=5
AUTO_FIX=false
BACKUP_ENABLED=true
LOG_LEVEL=INFO
```

---

## Usage

### Quick Start

```bash
# Analyze a single file
factory-debug analyze myfile.py

# Analyze an entire directory
factory-debug analyze ./src --pattern "*.py"

# Debug a file (analyze and generate fixes)
factory-debug debug myfile.py

# Debug with automatic fix application
factory-debug debug myfile.py --auto-fix

# Check status
factory-debug status

# Show help
factory-debug --help
```

### Command Reference

#### Analyze Command

Analyze code files for bugs and issues:

```bash
factory-debug analyze TARGET [OPTIONS]

Options:
  -p, --pattern TEXT     Glob pattern for file matching (default: *.py)
  -c, --config PATH      Path to configuration file
  -v, --verbose          Enable verbose output
```

**Example:**

```bash
# Analyze all Python files in src directory
factory-debug analyze ./src --pattern "*.py" --verbose

# Analyze a specific file
factory-debug analyze app.py
```

#### Debug Command

Debug files by analyzing and fixing bugs:

```bash
factory-debug debug FILE [OPTIONS]

Options:
  -a, --auto-fix         Automatically apply fixes without confirmation
  -c, --config PATH      Path to configuration file
  -v, --verbose          Enable verbose output
```

**Example:**

```bash
# Debug a file and review fixes
factory-debug debug buggy_code.py

# Debug and automatically apply fixes
factory-debug debug buggy_code.py --auto-fix
```

#### Status Command

Show Factory Debug status and configuration:

```bash
factory-debug status [OPTIONS]

Options:
  -c, --config PATH      Path to configuration file
```

#### Init Command

Initialize Factory Debug configuration:

```bash
factory-debug init [OPTIONS]

Options:
  -o, --output PATH      Output path for .env.example file
```

### Using the Makefile

The project includes a comprehensive Makefile for common tasks:

```bash
# Show all available commands
make help

# Install production dependencies
make install

# Install development dependencies
make install-dev

# Setup development environment
make dev

# Run the application
make run

# Format code
make format

# Run linting
make lint

# Run linting with auto-fix
make lint-fix

# Run tests
make test

# Run tests with coverage
make test-cov

# Run all quality checks
make check

# Build distribution packages
make build

# Clean up build artifacts
make clean

# Run complete CI/CD pipeline
make all
```

### Python API

Factory Debug can also be used programmatically:

```python
from pathlib import Path
from factory_debug.core import FactoryDebug

# Initialize
app = FactoryDebug()

# Analyze a file
results = await app.analyze(Path("myfile.py"))

# Debug a file with bugs
session = await app.analyze_and_debug(
    Path("myfile.py"),
    auto_fix=False
)

# Get status
status = app.get_status()
print(status)
```

---

## Documentation

### Project Structure

```
Factory-Debug/
├── src/
│   └── factory_debug/
│       ├── __init__.py       # Package initialization
│       ├── cli.py            # Command-line interface
│       ├── core.py           # Core application logic
│       ├── analyzer.py       # Code analysis engine
│       ├── debugger.py       # Bug fixing engine
│       ├── config.py         # Configuration management
│       ├── models.py         # Data models
│       └── utils.py          # Utility functions
├── tests/                    # Test suite
├── docs/                     # Documentation
├── examples/                 # Example scripts
├── assets/                   # Logo and images
├── pyproject.toml           # Project configuration
├── Makefile                 # Build automation
├── .gitignore              # Git ignore rules
├── LICENSE                 # Apache 2.0 license
└── README.md               # This file
```

### Configuration Options

All configuration options can be set via environment variables or `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `AI_PROVIDER` | `anthropic` | AI provider (anthropic or openai) |
| `AI_MODEL` | `claude-3-5-sonnet-20241022` | Model identifier |
| `ANTHROPIC_API_KEY` | - | Anthropic API key (required if using Anthropic) |
| `OPENAI_API_KEY` | - | OpenAI API key (required if using OpenAI) |
| `AI_TEMPERATURE` | `0.7` | Temperature for generation (0.0-2.0) |
| `AI_MAX_TOKENS` | `4096` | Maximum tokens to generate |
| `MAX_ITERATIONS` | `5` | Maximum debugging iterations |
| `AUTO_FIX` | `false` | Automatically apply fixes |
| `BACKUP_ENABLED` | `true` | Create backups before fixes |
| `LOG_LEVEL` | `INFO` | Logging level (DEBUG, INFO, WARNING, ERROR) |

### Development

#### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/ruslanmv/Factory-Debug.git
cd Factory-Debug

# Setup development environment
make dev

# Run tests
make test

# Run linting and formatting
make check
```

#### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
make test-cov

# Run specific test file
pytest tests/test_models.py

# Run with verbose output
pytest -v
```

#### Code Quality

The project uses the following tools:

- **Black**: Code formatting
- **isort**: Import sorting
- **Ruff**: Fast Python linter
- **mypy**: Static type checking
- **pytest**: Testing framework

```bash
# Format code
make format

# Run all linters
make lint

# Run type checking
mypy src/factory_debug

# Run all quality checks
make check
```

---

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### How to Contribute

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests and linting (`make check test`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

### Code of Conduct

Please read our [Code of Conduct](CODE_OF_CONDUCT.md) before contributing.

---

## License

Copyright 2024 Ruslan Magana Vsevolodovna

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.

---

## Acknowledgments

- Built with [Anthropic Claude](https://www.anthropic.com) and [OpenAI](https://openai.com)
- Powered by [uv](https://github.com/astral-sh/uv) package manager
- CLI built with [Typer](https://typer.tiangolo.com/) and [Rich](https://rich.readthedocs.io/)

---

## Support

For support, please:

- Open an issue on [GitHub](https://github.com/ruslanmv/Factory-Debug/issues)
- Visit [ruslanmv.com](https://ruslanmv.com) for more information
- Check the [documentation](#documentation)

---

<div align="center">

**Made with ❤️ by [Ruslan Magana](https://ruslanmv.com)**

</div>

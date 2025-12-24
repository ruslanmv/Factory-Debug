.PHONY: help install install-dev clean lint format test test-cov build run dev check all

# Variables
PYTHON := python3
UV := uv
PROJECT_NAME := factory-debug
SRC_DIR := src/factory_debug
TESTS_DIR := tests

# Default target
.DEFAULT_GOAL := help

##@ General

help: ## Display this help message
	@awk 'BEGIN {FS = ":.*##"; printf "\nUsage:\n  make \033[36m<target>\033[0m\n"} /^[a-zA-Z_-]+:.*?##/ { printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2 } /^##@/ { printf "\n\033[1m%s\033[0m\n", substr($$0, 5) } ' $(MAKEFILE_LIST)

##@ Installation

install: ## Install production dependencies using uv
	@echo "Installing production dependencies with uv..."
	$(UV) pip install -e .

install-dev: ## Install all dependencies including development tools
	@echo "Installing all dependencies with uv..."
	$(UV) pip install -e ".[dev]"
	@echo "Setting up pre-commit hooks..."
	pre-commit install

sync: ## Sync dependencies using uv
	@echo "Syncing dependencies with uv..."
	$(UV) pip sync

##@ Development

dev: install-dev ## Setup development environment
	@echo "Development environment ready!"
	@echo "Run 'make run' to start the application"

run: ## Run the Factory Debug CLI
	@echo "Running Factory Debug..."
	factory-debug --help

##@ Code Quality

format: ## Format code with black and isort
	@echo "Formatting code with black..."
	black $(SRC_DIR) $(TESTS_DIR)
	@echo "Sorting imports with isort..."
	isort $(SRC_DIR) $(TESTS_DIR)

lint: ## Run linting with ruff and mypy
	@echo "Running ruff linter..."
	ruff check $(SRC_DIR) $(TESTS_DIR)
	@echo "Running mypy type checker..."
	mypy $(SRC_DIR)

lint-fix: ## Run linting with auto-fix
	@echo "Running ruff linter with auto-fix..."
	ruff check --fix $(SRC_DIR) $(TESTS_DIR)

check: format lint ## Run all code quality checks (format + lint)
	@echo "Code quality checks completed!"

##@ Testing

test: ## Run tests with pytest
	@echo "Running tests..."
	pytest $(TESTS_DIR) -v

test-cov: ## Run tests with coverage report
	@echo "Running tests with coverage..."
	pytest $(TESTS_DIR) -v --cov=$(SRC_DIR) --cov-report=term-missing --cov-report=html
	@echo "Coverage report generated in htmlcov/index.html"

test-watch: ## Run tests in watch mode
	@echo "Running tests in watch mode..."
	pytest-watch $(TESTS_DIR)

##@ Build

build: clean ## Build distribution packages
	@echo "Building distribution packages..."
	$(UV) pip install build
	$(PYTHON) -m build
	@echo "Build complete! Check dist/ directory"

##@ Cleanup

clean: ## Remove build artifacts, cache files, and temporary files
	@echo "Cleaning up..."
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .eggs/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf .ruff_cache/
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf coverage.xml
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name '*.pyc' -delete
	find . -type f -name '*.pyo' -delete
	find . -type f -name '*.egg' -delete
	find . -type f -name '.DS_Store' -delete
	@echo "Cleanup complete!"

clean-all: clean ## Remove all generated files including venv
	rm -rf venv/
	rm -rf .venv/
	rm -rf env/
	@echo "Deep cleanup complete!"

##@ Documentation

docs: ## Generate documentation
	@echo "Documentation generation not yet configured"
	@echo "Consider adding Sphinx or MkDocs in the future"

##@ Utility

version: ## Show version information
	@echo "Factory Debug Version: $$(grep '^version = ' pyproject.toml | cut -d'"' -f2)"
	@echo "Python Version: $$($(PYTHON) --version)"
	@echo "UV Version: $$($(UV) --version)"

all: clean install-dev check test build ## Run complete CI/CD pipeline (clean, install, check, test, build)
	@echo "All tasks completed successfully!"

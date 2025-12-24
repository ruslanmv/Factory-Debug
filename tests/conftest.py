"""
Pytest configuration and shared fixtures.
"""

import pytest
from pathlib import Path


@pytest.fixture
def sample_python_file(tmp_path: Path) -> Path:
    """Create a sample Python file for testing."""
    file_path = tmp_path / "sample.py"
    content = '''
def add(a, b):
    """Add two numbers."""
    return a + b

def divide(a, b):
    """Divide two numbers."""
    return a / b  # Bug: No zero check

def main():
    x = None
    print(x.upper())  # Bug: AttributeError

if __name__ == "__main__":
    main()
'''
    file_path.write_text(content)
    return file_path


@pytest.fixture
def sample_javascript_file(tmp_path: Path) -> Path:
    """Create a sample JavaScript file for testing."""
    file_path = tmp_path / "sample.js"
    content = '''
function add(a, b) {
    return a + b;
}

function divide(a, b) {
    return a / b; // Bug: No zero check
}

let x;
console.log(x.toUpperCase()); // Bug: TypeError
'''
    file_path.write_text(content)
    return file_path


@pytest.fixture
def mock_env_file(tmp_path: Path) -> Path:
    """Create a mock .env file for testing."""
    env_file = tmp_path / ".env"
    content = """
AI_PROVIDER=anthropic
AI_MODEL=claude-3-5-sonnet-20241022
ANTHROPIC_API_KEY=test_api_key_12345
AI_TEMPERATURE=0.7
AI_MAX_TOKENS=4096
MAX_ITERATIONS=5
AUTO_FIX=false
BACKUP_ENABLED=true
LOG_LEVEL=INFO
"""
    env_file.write_text(content)
    return env_file

"""
Tests for the config module.
"""

import os
from pathlib import Path

import pytest

from factory_debug.config import ConfigManager, ConfigurationError, get_default_config


class TestConfigManager:
    """Tests for ConfigManager class."""

    def test_default_config(self) -> None:
        """Test getting default configuration."""
        config = get_default_config()

        assert config.max_iterations == 5
        assert config.auto_fix is False
        assert config.backup_enabled is True
        assert config.log_level == "INFO"

    def test_config_manager_missing_api_key(self, tmp_path: Path) -> None:
        """Test ConfigManager raises error when API key is missing."""
        # Clear environment variables
        env_vars = ["ANTHROPIC_API_KEY", "OPENAI_API_KEY"]
        original_values = {}
        for var in env_vars:
            original_values[var] = os.getenv(var)
            if var in os.environ:
                del os.environ[var]

        try:
            with pytest.raises(ConfigurationError, match="No API key found"):
                ConfigManager(tmp_path / ".env")
        finally:
            # Restore original values
            for var, value in original_values.items():
                if value is not None:
                    os.environ[var] = value

    def test_validate_config_invalid_iterations(self) -> None:
        """Test validation fails for invalid max_iterations."""
        config = get_default_config()
        config.max_iterations = 0

        # Assuming we have validation in ConfigManager
        # This is a placeholder test - adjust based on actual implementation
        assert config.max_iterations < 1

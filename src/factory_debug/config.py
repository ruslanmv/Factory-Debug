"""
Configuration management for Factory Debug.

This module handles loading and managing configuration from environment
variables and configuration files.
"""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

from factory_debug.models import AIModelConfig, Config


class ConfigurationError(Exception):
    """Exception raised for configuration errors."""

    pass


class ConfigManager:
    """Manages application configuration."""

    def __init__(self, config_path: Optional[Path] = None) -> None:
        """
        Initialize the configuration manager.

        Args:
            config_path: Optional path to .env file for configuration.

        Raises:
            ConfigurationError: If configuration is invalid.
        """
        self.config_path = config_path or Path.cwd() / ".env"
        self._load_environment()
        self._config = self._build_config()

    def _load_environment(self) -> None:
        """Load environment variables from .env file if it exists."""
        if self.config_path.exists():
            load_dotenv(self.config_path)

    def _build_config(self) -> Config:
        """
        Build configuration from environment variables.

        Returns:
            Configured Config object.

        Raises:
            ConfigurationError: If required configuration is missing.
        """
        # AI Model Configuration
        provider = os.getenv("AI_PROVIDER", "anthropic")
        model = os.getenv("AI_MODEL", "claude-3-5-sonnet-20241022")
        api_key = os.getenv("ANTHROPIC_API_KEY") or os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise ConfigurationError(
                "No API key found. Please set ANTHROPIC_API_KEY or OPENAI_API_KEY "
                "environment variable."
            )

        ai_model = AIModelConfig(
            provider=provider,
            model=model,
            api_key=api_key,
            temperature=float(os.getenv("AI_TEMPERATURE", "0.7")),
            max_tokens=int(os.getenv("AI_MAX_TOKENS", "4096")),
        )

        # Application Configuration
        config = Config(
            ai_model=ai_model,
            max_iterations=int(os.getenv("MAX_ITERATIONS", "5")),
            auto_fix=os.getenv("AUTO_FIX", "false").lower() == "true",
            backup_enabled=os.getenv("BACKUP_ENABLED", "true").lower() == "true",
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )

        return config

    @property
    def config(self) -> Config:
        """Get the current configuration."""
        return self._config

    def update_config(self, **kwargs: dict[str, any]) -> None:
        """
        Update configuration with new values.

        Args:
            **kwargs: Configuration values to update.
        """
        for key, value in kwargs.items():
            if hasattr(self._config, key):
                setattr(self._config, key, value)

    def get_api_key(self) -> str:
        """
        Get the API key for the configured AI provider.

        Returns:
            API key string.

        Raises:
            ConfigurationError: If API key is not set.
        """
        api_key = self._config.ai_model.api_key
        if not api_key:
            raise ConfigurationError("API key not configured")
        return api_key

    def validate_config(self) -> bool:
        """
        Validate the configuration.

        Returns:
            True if configuration is valid.

        Raises:
            ConfigurationError: If configuration is invalid.
        """
        if not self._config.ai_model.api_key:
            raise ConfigurationError("API key is required")

        if self._config.max_iterations < 1:
            raise ConfigurationError("max_iterations must be at least 1")

        if not (0.0 <= self._config.ai_model.temperature <= 2.0):
            raise ConfigurationError("temperature must be between 0.0 and 2.0")

        return True


def get_default_config() -> Config:
    """
    Get default configuration.

    Returns:
        Default Config object.
    """
    return Config(
        ai_model=AIModelConfig(),
        max_iterations=5,
        auto_fix=False,
        backup_enabled=True,
        log_level="INFO",
    )


def create_example_env_file(output_path: Optional[Path] = None) -> None:
    """
    Create an example .env file with all configuration options.

    Args:
        output_path: Optional path for the .env.example file.
    """
    example_content = """# Factory Debug Configuration

# AI Provider Configuration
AI_PROVIDER=anthropic  # Options: anthropic, openai
AI_MODEL=claude-3-5-sonnet-20241022
ANTHROPIC_API_KEY=your_anthropic_api_key_here
# OPENAI_API_KEY=your_openai_api_key_here

# AI Generation Parameters
AI_TEMPERATURE=0.7
AI_MAX_TOKENS=4096

# Debugging Configuration
MAX_ITERATIONS=5
AUTO_FIX=false
BACKUP_ENABLED=true

# Logging
LOG_LEVEL=INFO  # Options: DEBUG, INFO, WARNING, ERROR, CRITICAL
"""

    output_path = output_path or Path.cwd() / ".env.example"
    output_path.write_text(example_content)

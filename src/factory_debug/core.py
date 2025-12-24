"""
Core functionality for Factory Debug.

This module provides the main API for the Factory Debug application,
integrating analysis and debugging capabilities.
"""

import logging
from pathlib import Path
from typing import Optional

from factory_debug.analyzer import CodeAnalyzer
from factory_debug.config import ConfigManager
from factory_debug.debugger import Debugger
from factory_debug.models import AnalysisResult, Bug, DebugSession
from factory_debug.utils import setup_logging

logger = logging.getLogger(__name__)


class FactoryDebugError(Exception):
    """Base exception for Factory Debug errors."""

    pass


class FactoryDebug:
    """Main Factory Debug application class."""

    def __init__(
        self,
        config_path: Optional[Path] = None,
        log_level: str = "INFO",
    ) -> None:
        """
        Initialize Factory Debug application.

        Args:
            config_path: Optional path to configuration file.
            log_level: Logging level.

        Raises:
            FactoryDebugError: If initialization fails.
        """
        # Setup logging
        setup_logging(log_level)
        logger.info("Initializing Factory Debug...")

        try:
            # Load configuration
            self.config_manager = ConfigManager(config_path)
            self.config_manager.validate_config()

            # Initialize components
            self.analyzer = CodeAnalyzer(self.config_manager.config.ai_model)
            self.debugger = Debugger(
                self.config_manager.config.ai_model,
                backup_enabled=self.config_manager.config.backup_enabled,
            )

            logger.info("Factory Debug initialized successfully")

        except Exception as e:
            raise FactoryDebugError(f"Initialization failed: {e}")

    async def analyze(
        self,
        target: Path,
        pattern: str = "*.py",
    ) -> list[AnalysisResult]:
        """
        Analyze code file(s) for bugs.

        Args:
            target: File or directory to analyze.
            pattern: Glob pattern for directory analysis.

        Returns:
            List of AnalysisResult objects.

        Raises:
            FactoryDebugError: If analysis fails.
        """
        logger.info(f"Starting analysis of {target}")

        try:
            if target.is_file():
                result = await self.analyzer.analyze_file(target)
                return [result]
            elif target.is_dir():
                results = await self.analyzer.analyze_directory(target, pattern)
                return results
            else:
                raise FactoryDebugError(f"Invalid target: {target}")

        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            raise FactoryDebugError(f"Analysis failed: {e}")

    async def debug(
        self,
        file_path: Path,
        bugs: list[Bug],
        auto_fix: bool = False,
    ) -> DebugSession:
        """
        Debug a file by fixing detected bugs.

        Args:
            file_path: Path to the file to debug.
            bugs: List of bugs to fix.
            auto_fix: Whether to automatically apply fixes.

        Returns:
            DebugSession with results.

        Raises:
            FactoryDebugError: If debugging fails.
        """
        logger.info(f"Starting debugging of {file_path}")

        try:
            session = await self.debugger.debug_file(file_path, bugs, auto_fix)
            return session

        except Exception as e:
            logger.error(f"Debugging failed: {e}")
            raise FactoryDebugError(f"Debugging failed: {e}")

    async def analyze_and_debug(
        self,
        target: Path,
        auto_fix: bool = False,
        pattern: str = "*.py",
    ) -> dict[str, list[DebugSession]]:
        """
        Analyze and debug code file(s) in one operation.

        Args:
            target: File or directory to process.
            auto_fix: Whether to automatically apply fixes.
            pattern: Glob pattern for directory analysis.

        Returns:
            Dictionary mapping file paths to debugging sessions.

        Raises:
            FactoryDebugError: If operation fails.
        """
        logger.info(f"Starting analyze and debug operation on {target}")

        try:
            # Analyze
            analysis_results = await self.analyze(target, pattern)

            sessions: dict[str, list[DebugSession]] = {}

            # Debug each file with bugs
            for result in analysis_results:
                if result.bugs_found > 0:
                    file_path = Path(result.file_path)

                    # In production, you'd extract bugs from analysis result
                    # For now, we'll create a placeholder
                    bugs: list[Bug] = []

                    if bugs:
                        session = await self.debug(file_path, bugs, auto_fix)
                        sessions[str(file_path)] = [session]

            logger.info(
                f"Completed analyze and debug: {len(sessions)} files processed"
            )
            return sessions

        except Exception as e:
            logger.error(f"Analyze and debug failed: {e}")
            raise FactoryDebugError(f"Analyze and debug failed: {e}")

    def get_status(self) -> dict[str, str]:
        """
        Get current status of Factory Debug.

        Returns:
            Dictionary with status information.
        """
        return {
            "status": "ready",
            "ai_provider": self.config_manager.config.ai_model.provider,
            "ai_model": self.config_manager.config.ai_model.model,
            "backup_enabled": str(self.config_manager.config.backup_enabled),
            "auto_fix": str(self.config_manager.config.auto_fix),
        }


async def quick_analyze(file_path: Path) -> AnalysisResult:
    """
    Quick analysis of a single file using default configuration.

    Args:
        file_path: Path to the file to analyze.

    Returns:
        AnalysisResult with findings.

    Raises:
        FactoryDebugError: If analysis fails.
    """
    try:
        app = FactoryDebug()
        results = await app.analyze(file_path)
        return results[0] if results else None
    except Exception as e:
        raise FactoryDebugError(f"Quick analysis failed: {e}")


async def quick_debug(
    file_path: Path, bugs: list[Bug], auto_fix: bool = False
) -> DebugSession:
    """
    Quick debugging of a single file using default configuration.

    Args:
        file_path: Path to the file to debug.
        bugs: List of bugs to fix.
        auto_fix: Whether to automatically apply fixes.

    Returns:
        DebugSession with results.

    Raises:
        FactoryDebugError: If debugging fails.
    """
    try:
        app = FactoryDebug()
        return await app.debug(file_path, bugs, auto_fix)
    except Exception as e:
        raise FactoryDebugError(f"Quick debug failed: {e}")

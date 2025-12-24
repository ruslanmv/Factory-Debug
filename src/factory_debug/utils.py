"""
Utility functions for Factory Debug.

This module provides helper functions for file operations, logging,
and other common tasks.
"""

import hashlib
import logging
import shutil
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

import aiofiles


class FileOperationError(Exception):
    """Exception raised for file operation errors."""

    pass


def setup_logging(level: str = "INFO") -> logging.Logger:
    """
    Set up logging configuration.

    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).

    Returns:
        Configured logger instance.
    """
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    return logging.getLogger("factory_debug")


def generate_session_id() -> str:
    """
    Generate a unique session ID.

    Returns:
        UUID string for the session.
    """
    return str(uuid.uuid4())


def generate_bug_id() -> str:
    """
    Generate a unique bug ID.

    Returns:
        UUID string for the bug.
    """
    return f"BUG-{uuid.uuid4().hex[:8].upper()}"


def get_file_hash(file_path: Path) -> str:
    """
    Calculate SHA256 hash of a file.

    Args:
        file_path: Path to the file.

    Returns:
        Hexadecimal hash string.

    Raises:
        FileOperationError: If file cannot be read.
    """
    try:
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except Exception as e:
        raise FileOperationError(f"Failed to hash file {file_path}: {e}")


def create_backup(file_path: Path, backup_dir: Optional[Path] = None) -> Path:
    """
    Create a backup of a file.

    Args:
        file_path: Path to the file to backup.
        backup_dir: Optional directory for backups.

    Returns:
        Path to the backup file.

    Raises:
        FileOperationError: If backup creation fails.
    """
    if not file_path.exists():
        raise FileOperationError(f"File not found: {file_path}")

    if backup_dir is None:
        backup_dir = file_path.parent / ".factory_debug_backups"

    backup_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"{file_path.stem}_{timestamp}{file_path.suffix}"
    backup_path = backup_dir / backup_name

    try:
        shutil.copy2(file_path, backup_path)
        return backup_path
    except Exception as e:
        raise FileOperationError(f"Failed to create backup: {e}")


def restore_backup(backup_path: Path, original_path: Path) -> None:
    """
    Restore a file from backup.

    Args:
        backup_path: Path to the backup file.
        original_path: Path where the file should be restored.

    Raises:
        FileOperationError: If restore fails.
    """
    if not backup_path.exists():
        raise FileOperationError(f"Backup not found: {backup_path}")

    try:
        shutil.copy2(backup_path, original_path)
    except Exception as e:
        raise FileOperationError(f"Failed to restore backup: {e}")


async def read_file_async(file_path: Path) -> str:
    """
    Read file contents asynchronously.

    Args:
        file_path: Path to the file to read.

    Returns:
        File contents as string.

    Raises:
        FileOperationError: If file cannot be read.
    """
    try:
        async with aiofiles.open(file_path, mode="r", encoding="utf-8") as f:
            return await f.read()
    except Exception as e:
        raise FileOperationError(f"Failed to read file {file_path}: {e}")


async def write_file_async(file_path: Path, content: str) -> None:
    """
    Write content to file asynchronously.

    Args:
        file_path: Path to the file to write.
        content: Content to write.

    Raises:
        FileOperationError: If file cannot be written.
    """
    try:
        async with aiofiles.open(file_path, mode="w", encoding="utf-8") as f:
            await f.write(content)
    except Exception as e:
        raise FileOperationError(f"Failed to write file {file_path}: {e}")


def detect_language(file_path: Path) -> str:
    """
    Detect programming language from file extension.

    Args:
        file_path: Path to the file.

    Returns:
        Language name.
    """
    extension_map = {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".java": "java",
        ".cpp": "cpp",
        ".c": "c",
        ".cs": "csharp",
        ".go": "go",
        ".rs": "rust",
        ".rb": "ruby",
        ".php": "php",
        ".swift": "swift",
        ".kt": "kotlin",
        ".scala": "scala",
        ".R": "r",
        ".m": "matlab",
        ".sh": "bash",
        ".sql": "sql",
    }

    extension = file_path.suffix.lower()
    return extension_map.get(extension, "unknown")


def count_lines_of_code(file_path: Path) -> int:
    """
    Count non-empty lines of code in a file.

    Args:
        file_path: Path to the file.

    Returns:
        Number of non-empty lines.

    Raises:
        FileOperationError: If file cannot be read.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return sum(1 for line in f if line.strip())
    except Exception as e:
        raise FileOperationError(f"Failed to count lines in {file_path}: {e}")


def format_duration(seconds: float) -> str:
    """
    Format duration in seconds to human-readable string.

    Args:
        seconds: Duration in seconds.

    Returns:
        Formatted duration string.
    """
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}h"


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to maximum length.

    Args:
        text: Text to truncate.
        max_length: Maximum length.
        suffix: Suffix to add when truncating.

    Returns:
        Truncated text.
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix

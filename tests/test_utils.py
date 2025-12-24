"""
Tests for the utils module.
"""

import tempfile
from pathlib import Path

import pytest

from factory_debug.utils import (
    count_lines_of_code,
    create_backup,
    detect_language,
    format_duration,
    generate_bug_id,
    generate_session_id,
    get_file_hash,
    truncate_text,
)


class TestGenerators:
    """Tests for ID generation functions."""

    def test_generate_session_id(self) -> None:
        """Test session ID generation."""
        session_id = generate_session_id()
        assert isinstance(session_id, str)
        assert len(session_id) > 0

        # Generate another to ensure uniqueness
        session_id2 = generate_session_id()
        assert session_id != session_id2

    def test_generate_bug_id(self) -> None:
        """Test bug ID generation."""
        bug_id = generate_bug_id()
        assert isinstance(bug_id, str)
        assert bug_id.startswith("BUG-")
        assert len(bug_id) == 12  # BUG- + 8 hex chars


class TestFileOperations:
    """Tests for file operation functions."""

    def test_get_file_hash(self, tmp_path: Path) -> None:
        """Test file hash calculation."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("Hello, World!")

        hash1 = get_file_hash(test_file)
        assert isinstance(hash1, str)
        assert len(hash1) == 64  # SHA256 hex length

        # Same content should produce same hash
        hash2 = get_file_hash(test_file)
        assert hash1 == hash2

    def test_create_backup(self, tmp_path: Path) -> None:
        """Test backup creation."""
        test_file = tmp_path / "test.py"
        test_file.write_text("print('Hello')")

        backup_path = create_backup(test_file)

        assert backup_path.exists()
        assert backup_path.read_text() == "print('Hello')"
        assert ".factory_debug_backups" in str(backup_path)

    def test_detect_language(self) -> None:
        """Test programming language detection."""
        assert detect_language(Path("test.py")) == "python"
        assert detect_language(Path("test.js")) == "javascript"
        assert detect_language(Path("test.java")) == "java"
        assert detect_language(Path("test.cpp")) == "cpp"
        assert detect_language(Path("test.unknown")) == "unknown"

    def test_count_lines_of_code(self, tmp_path: Path) -> None:
        """Test line counting."""
        test_file = tmp_path / "test.py"
        test_file.write_text("line1\n\nline3\n  \nline5")

        loc = count_lines_of_code(test_file)
        assert loc == 3  # Empty lines and whitespace-only lines don't count


class TestFormatting:
    """Tests for formatting functions."""

    def test_format_duration(self) -> None:
        """Test duration formatting."""
        assert format_duration(30.5) == "30.5s"
        assert format_duration(90) == "1.5m"
        assert format_duration(3600) == "1.0h"
        assert format_duration(7200) == "2.0h"

    def test_truncate_text(self) -> None:
        """Test text truncation."""
        short_text = "Hello"
        assert truncate_text(short_text, 10) == "Hello"

        long_text = "This is a very long text that needs truncation"
        truncated = truncate_text(long_text, 20)
        assert len(truncated) <= 20
        assert truncated.endswith("...")

    def test_truncate_text_custom_suffix(self) -> None:
        """Test text truncation with custom suffix."""
        text = "This is a long text"
        truncated = truncate_text(text, 15, suffix="[...]")
        assert truncated.endswith("[...]")

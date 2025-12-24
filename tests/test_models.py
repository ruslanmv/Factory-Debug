"""
Tests for the models module.
"""

import pytest
from datetime import datetime
from pydantic import ValidationError

from factory_debug.models import (
    AnalysisResult,
    Bug,
    BugCategory,
    DebugSession,
    Fix,
    SeverityLevel,
)


class TestAnalysisResult:
    """Tests for AnalysisResult model."""

    def test_analysis_result_creation(self) -> None:
        """Test creating a valid AnalysisResult."""
        result = AnalysisResult(
            file_path="/path/to/file.py",
            language="python",
            lines_of_code=100,
            bugs_found=5,
        )

        assert result.file_path == "/path/to/file.py"
        assert result.language == "python"
        assert result.lines_of_code == 100
        assert result.bugs_found == 5
        assert isinstance(result.timestamp, datetime)

    def test_analysis_result_empty_path(self) -> None:
        """Test that empty file path raises validation error."""
        with pytest.raises(ValidationError):
            AnalysisResult(
                file_path="",
                language="python",
                lines_of_code=100,
                bugs_found=5,
            )

    def test_analysis_result_negative_loc(self) -> None:
        """Test that negative LOC raises validation error."""
        with pytest.raises(ValidationError):
            AnalysisResult(
                file_path="/path/to/file.py",
                language="python",
                lines_of_code=-1,
                bugs_found=5,
            )


class TestBug:
    """Tests for Bug model."""

    def test_bug_creation(self) -> None:
        """Test creating a valid Bug."""
        bug = Bug(
            id="BUG-001",
            file_path="/path/to/file.py",
            line_number=42,
            severity=SeverityLevel.HIGH,
            category=BugCategory.LOGIC,
            description="Null pointer exception",
            code_snippet="x = None\nx.method()",
            confidence=0.95,
        )

        assert bug.id == "BUG-001"
        assert bug.line_number == 42
        assert bug.severity == SeverityLevel.HIGH
        assert bug.category == BugCategory.LOGIC
        assert bug.confidence == 0.95

    def test_bug_with_suggestion(self) -> None:
        """Test Bug with optional suggestion."""
        bug = Bug(
            id="BUG-002",
            file_path="/path/to/file.py",
            line_number=10,
            severity=SeverityLevel.MEDIUM,
            category=BugCategory.STYLE,
            description="Line too long",
            code_snippet="x = 1",
            suggestion="Break line into multiple lines",
            confidence=0.80,
        )

        assert bug.suggestion == "Break line into multiple lines"

    def test_bug_invalid_confidence(self) -> None:
        """Test that confidence outside 0-1 raises validation error."""
        with pytest.raises(ValidationError):
            Bug(
                id="BUG-003",
                file_path="/path/to/file.py",
                line_number=1,
                severity=SeverityLevel.LOW,
                category=BugCategory.STYLE,
                description="Test bug",
                code_snippet="test",
                confidence=1.5,
            )


class TestFix:
    """Tests for Fix model."""

    def test_fix_creation(self) -> None:
        """Test creating a valid Fix."""
        fix = Fix(
            bug_id="BUG-001",
            original_code="x = None\nx.method()",
            fixed_code="if x is not None:\n    x.method()",
            explanation="Added null check to prevent exception",
        )

        assert fix.bug_id == "BUG-001"
        assert not fix.applied
        assert isinstance(fix.timestamp, datetime)

    def test_fix_applied_status(self) -> None:
        """Test Fix applied status."""
        fix = Fix(
            bug_id="BUG-002",
            original_code="old",
            fixed_code="new",
            explanation="Fixed",
            applied=True,
        )

        assert fix.applied is True


class TestDebugSession:
    """Tests for DebugSession model."""

    def test_session_creation(self) -> None:
        """Test creating a valid DebugSession."""
        session = DebugSession(
            session_id="session-123",
            project_path="/path/to/project",
        )

        assert session.session_id == "session-123"
        assert session.project_path == "/path/to/project"
        assert session.status == "active"
        assert len(session.bugs_detected) == 0
        assert len(session.fixes_applied) == 0

    def test_add_bug(self) -> None:
        """Test adding a bug to session."""
        session = DebugSession(
            session_id="session-123",
            project_path="/path/to/project",
        )

        bug = Bug(
            id="BUG-001",
            file_path="/path/to/file.py",
            line_number=1,
            severity=SeverityLevel.HIGH,
            category=BugCategory.RUNTIME,
            description="Test bug",
            code_snippet="test",
            confidence=0.9,
        )

        session.add_bug(bug)
        assert len(session.bugs_detected) == 1
        assert session.bugs_detected[0].id == "BUG-001"

    def test_get_summary(self) -> None:
        """Test getting session summary."""
        session = DebugSession(
            session_id="session-123",
            project_path="/path/to/project",
        )

        summary = session.get_summary()
        assert summary["session_id"] == "session-123"
        assert summary["bugs_found"] == 0
        assert summary["fixes_applied"] == 0
        assert summary["status"] == "active"

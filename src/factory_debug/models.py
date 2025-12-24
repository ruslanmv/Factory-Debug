"""
Data models for Factory Debug.

This module defines Pydantic models for type-safe data structures used
throughout the application.
"""

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator


class SeverityLevel(str, Enum):
    """Enum for bug severity levels."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class BugCategory(str, Enum):
    """Enum for bug categories."""

    SYNTAX = "syntax"
    RUNTIME = "runtime"
    LOGIC = "logic"
    PERFORMANCE = "performance"
    SECURITY = "security"
    STYLE = "style"


class AnalysisResult(BaseModel):
    """Model for code analysis results."""

    file_path: str = Field(..., description="Path to the analyzed file")
    language: str = Field(..., description="Programming language detected")
    lines_of_code: int = Field(..., ge=0, description="Total lines of code")
    bugs_found: int = Field(..., ge=0, description="Number of bugs detected")
    timestamp: datetime = Field(default_factory=datetime.now)

    @field_validator("file_path")
    @classmethod
    def validate_file_path(cls, v: str) -> str:
        """Validate that file path is not empty."""
        if not v.strip():
            raise ValueError("File path cannot be empty")
        return v


class Bug(BaseModel):
    """Model representing a detected bug."""

    id: str = Field(..., description="Unique identifier for the bug")
    file_path: str = Field(..., description="Path to the file containing the bug")
    line_number: int = Field(..., ge=1, description="Line number where bug occurs")
    severity: SeverityLevel = Field(..., description="Severity level of the bug")
    category: BugCategory = Field(..., description="Category of the bug")
    description: str = Field(..., description="Detailed description of the bug")
    code_snippet: str = Field(..., description="Code snippet showing the bug")
    suggestion: Optional[str] = Field(None, description="Suggested fix for the bug")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: str) -> str:
        """Validate that description is not empty."""
        if not v.strip():
            raise ValueError("Bug description cannot be empty")
        return v


class Fix(BaseModel):
    """Model representing a bug fix."""

    bug_id: str = Field(..., description="ID of the bug being fixed")
    original_code: str = Field(..., description="Original buggy code")
    fixed_code: str = Field(..., description="Fixed code")
    explanation: str = Field(..., description="Explanation of the fix")
    applied: bool = Field(default=False, description="Whether fix has been applied")
    timestamp: datetime = Field(default_factory=datetime.now)


class DebugSession(BaseModel):
    """Model representing a debugging session."""

    session_id: str = Field(..., description="Unique session identifier")
    project_path: str = Field(..., description="Path to the project being debugged")
    start_time: datetime = Field(default_factory=datetime.now)
    end_time: Optional[datetime] = Field(None, description="Session end time")
    bugs_detected: list[Bug] = Field(default_factory=list)
    fixes_applied: list[Fix] = Field(default_factory=list)
    status: str = Field(default="active", description="Session status")

    def add_bug(self, bug: Bug) -> None:
        """Add a detected bug to the session."""
        self.bugs_detected.append(bug)

    def add_fix(self, fix: Fix) -> None:
        """Add a fix to the session."""
        self.fixes_applied.append(fix)

    def get_summary(self) -> dict[str, Any]:
        """Get a summary of the debugging session."""
        return {
            "session_id": self.session_id,
            "project_path": self.project_path,
            "duration": str(self.end_time - self.start_time)
            if self.end_time
            else "ongoing",
            "bugs_found": len(self.bugs_detected),
            "fixes_applied": len([f for f in self.fixes_applied if f.applied]),
            "status": self.status,
        }


class AIModelConfig(BaseModel):
    """Configuration for AI model."""

    provider: str = Field(
        default="anthropic", description="AI provider (anthropic, openai)"
    )
    model: str = Field(
        default="claude-3-5-sonnet-20241022", description="Model identifier"
    )
    api_key: Optional[str] = Field(None, description="API key for the provider")
    temperature: float = Field(
        default=0.7, ge=0.0, le=2.0, description="Temperature for generation"
    )
    max_tokens: int = Field(
        default=4096, ge=1, le=200000, description="Maximum tokens to generate"
    )


class Config(BaseModel):
    """Application configuration."""

    ai_model: AIModelConfig = Field(default_factory=AIModelConfig)
    max_iterations: int = Field(
        default=5, ge=1, le=20, description="Maximum debugging iterations"
    )
    auto_fix: bool = Field(
        default=False, description="Automatically apply fixes without confirmation"
    )
    backup_enabled: bool = Field(
        default=True, description="Create backups before applying fixes"
    )
    excluded_patterns: list[str] = Field(
        default_factory=lambda: ["*.min.js", "node_modules/*", ".git/*"],
        description="File patterns to exclude",
    )
    log_level: str = Field(default="INFO", description="Logging level")

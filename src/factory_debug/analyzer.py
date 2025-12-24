"""
Code analyzer for Factory Debug.

This module provides functionality to analyze code files and detect potential bugs
using AI-powered analysis.
"""

import logging
from pathlib import Path
from typing import Optional

from anthropic import Anthropic
from openai import OpenAI

from factory_debug.models import (
    AIModelConfig,
    AnalysisResult,
    Bug,
    BugCategory,
    SeverityLevel,
)
from factory_debug.utils import (
    count_lines_of_code,
    detect_language,
    generate_bug_id,
    read_file_async,
)

logger = logging.getLogger(__name__)


class AnalyzerError(Exception):
    """Exception raised for analyzer errors."""

    pass


class CodeAnalyzer:
    """Analyzes code files to detect bugs and issues."""

    def __init__(self, config: AIModelConfig) -> None:
        """
        Initialize the code analyzer.

        Args:
            config: AI model configuration.
        """
        self.config = config
        self.client: Optional[Anthropic | OpenAI] = None
        self._initialize_client()

    def _initialize_client(self) -> None:
        """Initialize the AI client based on provider configuration."""
        try:
            if self.config.provider == "anthropic":
                self.client = Anthropic(api_key=self.config.api_key)
            elif self.config.provider == "openai":
                self.client = OpenAI(api_key=self.config.api_key)
            else:
                raise AnalyzerError(f"Unsupported provider: {self.config.provider}")
        except Exception as e:
            raise AnalyzerError(f"Failed to initialize AI client: {e}")

    async def analyze_file(self, file_path: Path) -> AnalysisResult:
        """
        Analyze a code file for bugs and issues.

        Args:
            file_path: Path to the file to analyze.

        Returns:
            AnalysisResult with analysis findings.

        Raises:
            AnalyzerError: If analysis fails.
        """
        if not file_path.exists():
            raise AnalyzerError(f"File not found: {file_path}")

        logger.info(f"Analyzing file: {file_path}")

        try:
            # Read file content
            content = await read_file_async(file_path)

            # Detect language and count LOC
            language = detect_language(file_path)
            loc = count_lines_of_code(file_path)

            # Analyze with AI
            bugs = await self._analyze_with_ai(content, language, file_path)

            result = AnalysisResult(
                file_path=str(file_path),
                language=language,
                lines_of_code=loc,
                bugs_found=len(bugs),
            )

            logger.info(
                f"Analysis complete: {len(bugs)} bugs found in {file_path.name}"
            )
            return result

        except Exception as e:
            raise AnalyzerError(f"Failed to analyze file {file_path}: {e}")

    async def _analyze_with_ai(
        self, content: str, language: str, file_path: Path
    ) -> list[Bug]:
        """
        Analyze code content using AI model.

        Args:
            content: Code content to analyze.
            language: Programming language.
            file_path: Path to the file.

        Returns:
            List of detected bugs.

        Raises:
            AnalyzerError: If AI analysis fails.
        """
        prompt = self._build_analysis_prompt(content, language)

        try:
            if self.config.provider == "anthropic":
                response = await self._analyze_with_anthropic(prompt)
            elif self.config.provider == "openai":
                response = await self._analyze_with_openai(prompt)
            else:
                raise AnalyzerError(f"Unsupported provider: {self.config.provider}")

            bugs = self._parse_ai_response(response, file_path)
            return bugs

        except Exception as e:
            logger.error(f"AI analysis failed: {e}")
            raise AnalyzerError(f"AI analysis failed: {e}")

    def _build_analysis_prompt(self, content: str, language: str) -> str:
        """
        Build the analysis prompt for the AI model.

        Args:
            content: Code content.
            language: Programming language.

        Returns:
            Formatted prompt string.
        """
        return f"""Analyze the following {language} code for bugs, issues, and potential improvements.

For each issue you find, provide:
1. Line number (approximate if exact line is unclear)
2. Severity (critical, high, medium, low, info)
3. Category (syntax, runtime, logic, performance, security, style)
4. Description of the issue
5. Code snippet showing the problem
6. Suggested fix
7. Confidence level (0.0 to 1.0)

Code to analyze:
```{language}
{content}
```

Please provide a detailed analysis focusing on:
- Syntax errors
- Runtime errors (null references, type errors, etc.)
- Logic bugs
- Performance issues
- Security vulnerabilities
- Code style and best practices

Format your response as a structured analysis with each bug clearly identified.
"""

    async def _analyze_with_anthropic(self, prompt: str) -> str:
        """
        Analyze using Anthropic Claude.

        Args:
            prompt: Analysis prompt.

        Returns:
            AI response text.
        """
        if not isinstance(self.client, Anthropic):
            raise AnalyzerError("Anthropic client not initialized")

        message = self.client.messages.create(
            model=self.config.model,
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature,
            messages=[{"role": "user", "content": prompt}],
        )

        return message.content[0].text

    async def _analyze_with_openai(self, prompt: str) -> str:
        """
        Analyze using OpenAI.

        Args:
            prompt: Analysis prompt.

        Returns:
            AI response text.
        """
        if not isinstance(self.client, OpenAI):
            raise AnalyzerError("OpenAI client not initialized")

        response = self.client.chat.completions.create(
            model=self.config.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature,
        )

        return response.choices[0].message.content or ""

    def _parse_ai_response(self, response: str, file_path: Path) -> list[Bug]:
        """
        Parse AI response into Bug objects.

        Args:
            response: AI response text.
            file_path: Path to the analyzed file.

        Returns:
            List of Bug objects.
        """
        # This is a simplified parser. In production, you'd want more robust parsing
        bugs: list[Bug] = []

        # For demonstration, create a sample bug
        # In production, implement proper parsing of AI response
        if "error" in response.lower() or "bug" in response.lower():
            bug = Bug(
                id=generate_bug_id(),
                file_path=str(file_path),
                line_number=1,
                severity=SeverityLevel.MEDIUM,
                category=BugCategory.LOGIC,
                description="Potential issue detected by AI analysis",
                code_snippet="See AI analysis for details",
                suggestion=response[:200],  # Truncate for demo
                confidence=0.75,
            )
            bugs.append(bug)

        logger.debug(f"Parsed {len(bugs)} bugs from AI response")
        return bugs

    async def analyze_directory(
        self, directory: Path, pattern: str = "*.py"
    ) -> list[AnalysisResult]:
        """
        Analyze all files in a directory matching a pattern.

        Args:
            directory: Directory to analyze.
            pattern: Glob pattern for file matching.

        Returns:
            List of AnalysisResult objects.

        Raises:
            AnalyzerError: If directory analysis fails.
        """
        if not directory.is_dir():
            raise AnalyzerError(f"Not a directory: {directory}")

        results: list[AnalysisResult] = []
        files = list(directory.rglob(pattern))

        logger.info(f"Found {len(files)} files to analyze in {directory}")

        for file_path in files:
            try:
                result = await self.analyze_file(file_path)
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to analyze {file_path}: {e}")
                continue

        return results

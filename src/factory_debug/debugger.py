"""
Debugger module for Factory Debug.

This module provides the core debugging functionality, including bug detection,
fix generation, and application of fixes.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from anthropic import Anthropic
from openai import OpenAI

from factory_debug.models import AIModelConfig, Bug, DebugSession, Fix
from factory_debug.utils import create_backup, generate_session_id, write_file_async

logger = logging.getLogger(__name__)


class DebuggerError(Exception):
    """Exception raised for debugger errors."""

    pass


class Debugger:
    """Main debugger class for fixing bugs in code."""

    def __init__(
        self, config: AIModelConfig, backup_enabled: bool = True
    ) -> None:
        """
        Initialize the debugger.

        Args:
            config: AI model configuration.
            backup_enabled: Whether to create backups before applying fixes.
        """
        self.config = config
        self.backup_enabled = backup_enabled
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
                raise DebuggerError(f"Unsupported provider: {self.config.provider}")
        except Exception as e:
            raise DebuggerError(f"Failed to initialize AI client: {e}")

    def create_session(self, project_path: Path) -> DebugSession:
        """
        Create a new debugging session.

        Args:
            project_path: Path to the project being debugged.

        Returns:
            New DebugSession instance.
        """
        session = DebugSession(
            session_id=generate_session_id(),
            project_path=str(project_path),
        )
        logger.info(f"Created debugging session: {session.session_id}")
        return session

    async def generate_fix(self, bug: Bug) -> Fix:
        """
        Generate a fix for a detected bug using AI.

        Args:
            bug: Bug to fix.

        Returns:
            Fix object with suggested correction.

        Raises:
            DebuggerError: If fix generation fails.
        """
        logger.info(f"Generating fix for bug {bug.id}")

        prompt = self._build_fix_prompt(bug)

        try:
            if self.config.provider == "anthropic":
                response = await self._generate_fix_anthropic(prompt)
            elif self.config.provider == "openai":
                response = await self._generate_fix_openai(prompt)
            else:
                raise DebuggerError(f"Unsupported provider: {self.config.provider}")

            fix = self._parse_fix_response(response, bug)
            logger.info(f"Generated fix for bug {bug.id}")
            return fix

        except Exception as e:
            logger.error(f"Failed to generate fix for bug {bug.id}: {e}")
            raise DebuggerError(f"Fix generation failed: {e}")

    def _build_fix_prompt(self, bug: Bug) -> str:
        """
        Build prompt for fix generation.

        Args:
            bug: Bug to fix.

        Returns:
            Formatted prompt string.
        """
        return f"""Generate a fix for the following bug:

Bug ID: {bug.id}
File: {bug.file_path}
Line: {bug.line_number}
Severity: {bug.severity}
Category: {bug.category}
Description: {bug.description}

Code with bug:
```
{bug.code_snippet}
```

Please provide:
1. The corrected code
2. A clear explanation of what was wrong and how the fix addresses it
3. Any additional considerations or potential side effects

Format your response as:
FIXED CODE:
[corrected code here]

EXPLANATION:
[explanation here]
"""

    async def _generate_fix_anthropic(self, prompt: str) -> str:
        """
        Generate fix using Anthropic Claude.

        Args:
            prompt: Fix generation prompt.

        Returns:
            AI response text.
        """
        if not isinstance(self.client, Anthropic):
            raise DebuggerError("Anthropic client not initialized")

        message = self.client.messages.create(
            model=self.config.model,
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature,
            messages=[{"role": "user", "content": prompt}],
        )

        return message.content[0].text

    async def _generate_fix_openai(self, prompt: str) -> str:
        """
        Generate fix using OpenAI.

        Args:
            prompt: Fix generation prompt.

        Returns:
            AI response text.
        """
        if not isinstance(self.client, OpenAI):
            raise DebuggerError("OpenAI client not initialized")

        response = self.client.chat.completions.create(
            model=self.config.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature,
        )

        return response.choices[0].message.content or ""

    def _parse_fix_response(self, response: str, bug: Bug) -> Fix:
        """
        Parse AI response into Fix object.

        Args:
            response: AI response text.
            bug: Original bug.

        Returns:
            Fix object.
        """
        # Simple parsing - in production, implement robust parsing
        fixed_code = bug.code_snippet  # Default to original
        explanation = response

        if "FIXED CODE:" in response:
            parts = response.split("FIXED CODE:")
            if len(parts) > 1:
                code_part = parts[1].split("EXPLANATION:")[0].strip()
                fixed_code = code_part.strip("```").strip()

        if "EXPLANATION:" in response:
            explanation = response.split("EXPLANATION:")[1].strip()

        return Fix(
            bug_id=bug.id,
            original_code=bug.code_snippet,
            fixed_code=fixed_code,
            explanation=explanation,
        )

    async def apply_fix(
        self, fix: Fix, file_path: Path, session: DebugSession
    ) -> bool:
        """
        Apply a fix to a file.

        Args:
            fix: Fix to apply.
            file_path: Path to the file.
            session: Current debugging session.

        Returns:
            True if fix was applied successfully.

        Raises:
            DebuggerError: If fix application fails.
        """
        logger.info(f"Applying fix {fix.bug_id} to {file_path}")

        try:
            # Create backup if enabled
            if self.backup_enabled:
                backup_path = create_backup(file_path)
                logger.info(f"Created backup at {backup_path}")

            # Read current file content
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Apply the fix (simple replacement)
            # In production, implement more sophisticated patching
            updated_content = content.replace(fix.original_code, fix.fixed_code)

            # Write updated content
            await write_file_async(file_path, updated_content)

            # Update fix status
            fix.applied = True
            session.add_fix(fix)

            logger.info(f"Successfully applied fix {fix.bug_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to apply fix {fix.bug_id}: {e}")
            raise DebuggerError(f"Fix application failed: {e}")

    def finalize_session(self, session: DebugSession) -> None:
        """
        Finalize a debugging session.

        Args:
            session: Session to finalize.
        """
        session.end_time = datetime.now()
        session.status = "completed"
        logger.info(f"Finalized session {session.session_id}")

        # Log summary
        summary = session.get_summary()
        logger.info(f"Session summary: {summary}")

    async def debug_file(
        self, file_path: Path, bugs: list[Bug], auto_fix: bool = False
    ) -> DebugSession:
        """
        Debug a file by generating and optionally applying fixes for bugs.

        Args:
            file_path: Path to the file to debug.
            bugs: List of bugs to fix.
            auto_fix: Whether to automatically apply fixes.

        Returns:
            DebugSession with results.

        Raises:
            DebuggerError: If debugging fails.
        """
        session = self.create_session(file_path.parent)

        for bug in bugs:
            session.add_bug(bug)

            try:
                # Generate fix
                fix = await self.generate_fix(bug)

                # Apply fix if auto_fix is enabled
                if auto_fix:
                    await self.apply_fix(fix, file_path, session)
                else:
                    session.add_fix(fix)
                    logger.info(
                        f"Fix generated for {bug.id} (not applied, auto_fix=False)"
                    )

            except Exception as e:
                logger.error(f"Failed to debug bug {bug.id}: {e}")
                continue

        self.finalize_session(session)
        return session

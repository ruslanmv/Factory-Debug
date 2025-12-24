"""
Command-line interface for Factory Debug.

This module provides the CLI commands for interacting with Factory Debug.
"""

import asyncio
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from factory_debug import __version__
from factory_debug.config import create_example_env_file
from factory_debug.core import FactoryDebug

app = typer.Typer(
    name="factory-debug",
    help="AI-Powered Autonomous Debugging Tool",
    add_completion=False,
)
console = Console()


def version_callback(value: bool) -> None:
    """Display version information."""
    if value:
        console.print(f"[bold blue]Factory Debug[/bold blue] version {__version__}")
        raise typer.Exit()


@app.command()
def analyze(
    target: Path = typer.Argument(
        ...,
        help="File or directory to analyze",
        exists=True,
    ),
    pattern: str = typer.Option(
        "*.py",
        "--pattern",
        "-p",
        help="Glob pattern for file matching (for directories)",
    ),
    config_path: Optional[Path] = typer.Option(
        None,
        "--config",
        "-c",
        help="Path to configuration file",
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        "-v",
        help="Enable verbose output",
    ),
) -> None:
    """
    Analyze code file(s) for bugs and issues.

    This command analyzes the specified file or directory using AI-powered
    analysis to detect potential bugs, issues, and areas for improvement.
    """
    log_level = "DEBUG" if verbose else "INFO"

    try:
        factory_debug = FactoryDebug(config_path=config_path, log_level=log_level)

        console.print("\n[bold cyan]Factory Debug - Code Analysis[/bold cyan]\n")
        console.print(f"[dim]Target:[/dim] {target}")
        console.print(f"[dim]Pattern:[/dim] {pattern}\n")

        with console.status("[bold green]Analyzing code..."):
            results = asyncio.run(factory_debug.analyze(target, pattern))

        # Display results
        table = Table(title="Analysis Results", show_header=True)
        table.add_column("File", style="cyan")
        table.add_column("Language", style="magenta")
        table.add_column("LOC", justify="right", style="green")
        table.add_column("Bugs Found", justify="right", style="red")

        total_bugs = 0
        for result in results:
            table.add_row(
                Path(result.file_path).name,
                result.language,
                str(result.lines_of_code),
                str(result.bugs_found),
            )
            total_bugs += result.bugs_found

        console.print(table)
        console.print(
            f"\n[bold]Total:[/bold] {len(results)} files analyzed, "
            f"{total_bugs} bugs found\n"
        )

    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(code=1)


@app.command()
def debug(
    file_path: Path = typer.Argument(
        ...,
        help="File to debug",
        exists=True,
    ),
    auto_fix: bool = typer.Option(
        False,
        "--auto-fix",
        "-a",
        help="Automatically apply fixes without confirmation",
    ),
    config_path: Optional[Path] = typer.Option(
        None,
        "--config",
        "-c",
        help="Path to configuration file",
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        "-v",
        help="Enable verbose output",
    ),
) -> None:
    """
    Debug a file by analyzing and fixing bugs.

    This command analyzes the specified file for bugs and generates fixes.
    With --auto-fix, it will automatically apply the fixes to the file.
    """
    log_level = "DEBUG" if verbose else "INFO"

    try:
        factory_debug = FactoryDebug(config_path=config_path, log_level=log_level)

        console.print("\n[bold cyan]Factory Debug - Debugging[/bold cyan]\n")
        console.print(f"[dim]File:[/dim] {file_path}")
        console.print(f"[dim]Auto-fix:[/dim] {auto_fix}\n")

        if auto_fix:
            confirm = typer.confirm(
                "Auto-fix will modify your files. Continue?", default=False
            )
            if not confirm:
                console.print("[yellow]Aborted.[/yellow]")
                raise typer.Exit()

        with console.status("[bold green]Analyzing and debugging..."):
            sessions = asyncio.run(
                factory_debug.analyze_and_debug(file_path, auto_fix=auto_fix)
            )

        # Display results
        if sessions:
            for file_path_str, session_list in sessions.items():
                for session in session_list:
                    summary = session.get_summary()

                    panel = Panel(
                        f"[cyan]Bugs Found:[/cyan] {summary['bugs_found']}\n"
                        f"[green]Fixes Applied:[/green] {summary['fixes_applied']}\n"
                        f"[yellow]Status:[/yellow] {summary['status']}\n"
                        f"[dim]Duration:[/dim] {summary['duration']}",
                        title=f"Session: {summary['session_id']}",
                    )
                    console.print(panel)
        else:
            console.print("[green]No bugs found![/green]")

        console.print()

    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(code=1)


@app.command()
def status(
    config_path: Optional[Path] = typer.Option(
        None,
        "--config",
        "-c",
        help="Path to configuration file",
    ),
) -> None:
    """
    Show Factory Debug status and configuration.

    This command displays the current configuration and status of Factory Debug.
    """
    try:
        factory_debug = FactoryDebug(config_path=config_path)
        status_info = factory_debug.get_status()

        panel = Panel(
            "\n".join([f"[cyan]{k}:[/cyan] {v}" for k, v in status_info.items()]),
            title="[bold]Factory Debug Status[/bold]",
        )
        console.print(panel)

    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(code=1)


@app.command()
def init(
    output_path: Optional[Path] = typer.Option(
        None,
        "--output",
        "-o",
        help="Output path for .env.example file",
    ),
) -> None:
    """
    Initialize Factory Debug by creating an example configuration file.

    This command creates a .env.example file with all available configuration
    options. Copy it to .env and fill in your API keys to get started.
    """
    try:
        create_example_env_file(output_path)
        output = output_path or Path.cwd() / ".env.example"

        console.print(
            f"\n[green]Created example configuration file:[/green] {output}\n"
        )
        console.print(
            "[dim]Copy it to .env and fill in your API keys to get started.[/dim]\n"
        )

    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(code=1)


@app.callback()
def main(
    version: Optional[bool] = typer.Option(
        None,
        "--version",
        "-V",
        callback=version_callback,
        is_eager=True,
        help="Show version and exit",
    ),
) -> None:
    """
    Factory Debug - AI-Powered Autonomous Debugging Tool.

    Automatically detect and fix bugs in your code using state-of-the-art AI.
    """
    pass


if __name__ == "__main__":
    app()

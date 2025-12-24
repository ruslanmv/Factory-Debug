"""
Example usage of Factory Debug.

This script demonstrates how to use Factory Debug to analyze and fix bugs
in Python code.
"""

import asyncio
from pathlib import Path

from factory_debug.core import FactoryDebug


async def main() -> None:
    """
    Main function demonstrating Factory Debug usage.
    """
    # Initialize Factory Debug
    print("Initializing Factory Debug...")
    factory_debug = FactoryDebug(log_level="INFO")

    # Check status
    status = factory_debug.get_status()
    print("\nFactory Debug Status:")
    for key, value in status.items():
        print(f"  {key}: {value}")

    # Example 1: Analyze a single file
    print("\n" + "=" * 60)
    print("Example 1: Analyzing a single file")
    print("=" * 60)

    # Create a sample Python file with bugs
    sample_file = Path("buggy_code.py")
    sample_code = '''
def divide(a, b):
    """Divide two numbers."""
    return a / b  # Bug: No zero check

def process_data(data):
    """Process data."""
    result = None
    print(result.upper())  # Bug: AttributeError
    return result

def main():
    x = divide(10, 0)  # Bug: Will raise ZeroDivisionError
    print(x)

if __name__ == "__main__":
    main()
'''
    sample_file.write_text(sample_code)

    try:
        # Analyze the file
        results = await factory_debug.analyze(sample_file)

        print(f"\nAnalysis Results:")
        for result in results:
            print(f"  File: {result.file_path}")
            print(f"  Language: {result.language}")
            print(f"  Lines of Code: {result.lines_of_code}")
            print(f"  Bugs Found: {result.bugs_found}")

        # Example 2: Debug with auto-fix disabled
        print("\n" + "=" * 60)
        print("Example 2: Debugging (review mode)")
        print("=" * 60)

        sessions = await factory_debug.analyze_and_debug(
            sample_file, auto_fix=False
        )

        if sessions:
            print("\nDebugging Sessions:")
            for file_path, session_list in sessions.items():
                for session in session_list:
                    summary = session.get_summary()
                    print(f"\n  Session ID: {summary['session_id']}")
                    print(f"  Bugs Found: {summary['bugs_found']}")
                    print(f"  Fixes Applied: {summary['fixes_applied']}")
                    print(f"  Status: {summary['status']}")
        else:
            print("\nNo bugs detected or debugging not needed.")

    finally:
        # Clean up sample file
        if sample_file.exists():
            sample_file.unlink()
            print(f"\n\nCleaned up sample file: {sample_file}")


if __name__ == "__main__":
    # Note: Make sure you have set up your .env file with API keys
    # before running this example
    try:
        asyncio.run(main())
    except Exception as e:
        print(f"\nError: {e}")
        print("\nMake sure you have:")
        print("1. Created a .env file with your API keys")
        print("2. Set ANTHROPIC_API_KEY or OPENAI_API_KEY")
        print("\nRun 'factory-debug init' to create a .env.example file")

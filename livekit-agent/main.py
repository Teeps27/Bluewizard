"""Bluewizard Livekit Voice Agent - Main Entry Point."""

import asyncio
from agent import main as agent_main


def main():
    """Start the Bluewizard voice agent."""
    print("Starting Bluewizard Voice Agent...")
    asyncio.run(agent_main())


if __name__ == "__main__":
    main()

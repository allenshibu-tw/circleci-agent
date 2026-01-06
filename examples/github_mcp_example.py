#!/usr/bin/env python3
"""
Example usage of the CircleCI Config Generator Agent with GitHub MCP integration.

This script demonstrates how to use the agent's GitHub capabilities to:
1. Search for CircleCI configs in GitHub
2. Read existing configs from repositories
3. Generate new configs based on repository analysis
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path for imports
parent_dir = Path(__file__).parent.parent
if str(parent_dir) not in sys.path:
    sys.path.insert(0, str(parent_dir))

from circleci_bot import root_agent
from google.adk.agents.invocation_context import InvocationContext, new_invocation_context_id
from google.adk.agents.run_config import RunConfig
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.adk.plugins.plugin_manager import PluginManager
from google.genai import types
import uuid


async def run_agent_example(message: str):
    """Run the agent with a message and print the response."""
    print(f"\n{'='*60}")
    print(f"Query: {message}")
    print(f"{'='*60}\n")
    
    # Create required services
    session_service = InMemorySessionService()
    plugin_manager = PluginManager()
    
    # Create a session
    session = await session_service.create_session(
        app_name="circleci_config_generator",
        user_id="demo_user",
        session_id=str(uuid.uuid4())
    )
    
    # Create a run config
    run_config = RunConfig(response_modalities=["TEXT"])
    
    # Create invocation context
    context = InvocationContext(
        session_service=session_service,
        invocation_id=new_invocation_context_id(),
        agent=root_agent,
        session=session,
        user_content=types.Content(parts=[types.Part(text=message)]),
        plugin_manager=plugin_manager,
        run_config=run_config,
    )
    
    # Collect response
    response_text = ""
    async for event in root_agent.run_async(context):
        if hasattr(event, 'content') and event.content:
            if hasattr(event.content, 'parts'):
                for part in event.content.parts:
                    if hasattr(part, 'text') and part.text:
                        response_text += part.text
    
    print("Response:")
    print(response_text)
    print(f"\n{'='*60}\n")


async def main():
    """Run example queries demonstrating GitHub MCP integration."""
    
    print("CircleCI Config Generator - GitHub MCP Examples")
    print("=" * 60)
    
    # Example 1: Search for CircleCI configs
    await run_agent_example(
        "Search for Python CircleCI configs with Docker in GitHub"
    )
    
    # Example 2: Get repository info
    await run_agent_example(
        "Get information about the circleci/circleci-docs repository"
    )
    
    # Example 3: Read a specific config file
    await run_agent_example(
        "Get the CircleCI config from circleci/circleci-docs repository"
    )
    
    # Example 4: Generate based on existing repo
    await run_agent_example(
        "Generate a CircleCI config for a Python FastAPI application with pytest"
    )
    
    print("\n✅ Examples completed!")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nExamples interrupted.")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


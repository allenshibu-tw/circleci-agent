#!/usr/bin/env python3
"""
Simple script to run the CircleCI Config Generator agent interactively.
"""

import asyncio
import os
import re
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables first, before importing the agent
load_dotenv()

# Verify API key is loaded and ensure it's in the environment
# The google.genai.Client checks for GEMINI_API_KEY or GOOGLE_API_KEY
api_key = os.getenv('GOOGLE_GENAI_API_KEY') or os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY')
if not api_key:
    print("ERROR: API key not found in environment variables!")
    print("Please set GOOGLE_GENAI_API_KEY, GEMINI_API_KEY, or GOOGLE_API_KEY in your .env file")
    sys.exit(1)

# Set both for compatibility - GEMINI_API_KEY is what google.genai.Client checks
os.environ['GOOGLE_GENAI_API_KEY'] = api_key
os.environ['GEMINI_API_KEY'] = api_key

# Add the parent directory to the Python path so we can import circleci_agent as a package
parent_dir = Path(__file__).parent.parent
if str(parent_dir) not in sys.path:
    sys.path.insert(0, str(parent_dir))

from circleci_agent import root_agent
from google.adk.agents.invocation_context import InvocationContext, new_invocation_context_id
from google.adk.agents.run_config import RunConfig
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.adk.plugins.plugin_manager import PluginManager
from google.genai import types
import uuid

async def run_agent(message: str) -> str:
    """Run the agent with a message and return the response."""
    # Create required services
    session_service = InMemorySessionService()
    plugin_manager = PluginManager()
    
    # Create a session
    session = await session_service.create_session(
        app_name="circleci_config_generator",
        user_id="user",
        session_id=str(uuid.uuid4())
    )
    
    # Create a run config for text-based interaction
    run_config = RunConfig(
        response_modalities=["TEXT"],  # Text-only responses
    )
    
    # Create an invocation context with all required fields
    context = InvocationContext(
        session_service=session_service,
        invocation_id=new_invocation_context_id(),
        agent=root_agent,
        session=session,
        user_content=types.Content(parts=[types.Part(text=message)]),
        plugin_manager=plugin_manager,
        run_config=run_config,
    )
    
    # Collect all events from the agent
    response_text = ""
    async for event in root_agent.run_async(context):
        # Extract text from events
        if hasattr(event, 'content') and event.content:
            if hasattr(event.content, 'parts'):
                for part in event.content.parts:
                    if hasattr(part, 'text') and part.text:
                        response_text += part.text
    
    return response_text.strip() or "No response generated."

def extract_yaml_from_response(response: str) -> str:
    """Extract YAML content from markdown code blocks in the response."""
    # Try to find YAML in code blocks
    yaml_pattern = r'```(?:yaml|yml)?\n(.*?)```'
    matches = re.findall(yaml_pattern, response, re.DOTALL)
    
    if matches:
        # Return the first YAML block found
        return matches[0].strip()
    
    # If no code block, try to find YAML starting with "version:"
    version_match = re.search(r'(version:\s*[\d.]+.*?)(?:\n\n|\Z)', response, re.DOTALL)
    if version_match:
        return version_match.group(1).strip()
    
    return None

def save_config_to_file(yaml_content: str, output_path: Path = None) -> bool:
    """Save YAML config to .circleci/config.yml file."""
    if output_path is None:
        # Default to current directory's .circleci/config.yml
        output_path = Path.cwd() / ".circleci" / "config.yml"
    
    try:
        # Create .circleci directory if it doesn't exist
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write the YAML content
        output_path.write_text(yaml_content + "\n")
        return True
    except Exception as e:
        print(f"\n❌ Error saving config: {e}")
        return False

async def main_async():
    """Run the agent in interactive chat mode (async version)."""
    print("🤖 CircleCI Config Generator Agent")
    print("=" * 50)
    print("Type your questions or requests. Type 'exit' or 'quit' to end the conversation.\n")
    
    while True:
        try:
            # Get user input
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() in ['exit', 'quit', 'q']:
                print("\nGoodbye! 👋")
                break
            
            if not user_input:
                continue
            
            # Run the agent with the user's message
            print("\nAgent: ", end="", flush=True)
            response = await run_agent(user_input)
            print(response)
            
            # Try to extract and save YAML config automatically
            yaml_content = extract_yaml_from_response(response)
            if yaml_content:
                # Ask user if they want to save
                print("\n" + "=" * 50)
                save_choice = input("💾 Save config to .circleci/config.yml? (y/n): ").strip().lower()
                if save_choice in ['y', 'yes', '']:
                    if save_config_to_file(yaml_content):
                        print("✅ Config saved to .circleci/config.yml")
                    else:
                        print("❌ Failed to save config")
                else:
                    print("⏭️  Config not saved")
                print("=" * 50)
            
        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋")
            break
        except Exception as e:
            print(f"\nError: {e}")
            import traceback
            traceback.print_exc()
            print("Please try again or type 'exit' to quit.")

def main():
    """Main entry point that runs the async main function."""
    try:
        asyncio.run(main_async())
    except KeyboardInterrupt:
        print("\n\nGoodbye! 👋")

if __name__ == "__main__":
    main()


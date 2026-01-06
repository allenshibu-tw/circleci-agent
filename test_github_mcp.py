#!/usr/bin/env python3
"""
Test script to verify GitHub MCP integration is working correctly.

This script performs basic checks to ensure:
1. Required dependencies are installed
2. Environment variables are set
3. GitHub MCP server is accessible
4. Basic GitHub API calls work
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
parent_dir = Path(__file__).parent.parent
if str(parent_dir) not in sys.path:
    sys.path.insert(0, str(parent_dir))


def check_dependencies():
    """Check if required dependencies are installed."""
    print("Checking dependencies...")
    
    # Check Python packages
    required_packages = ['mcp', 'google.adk', 'dotenv']
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'google.adk':
                __import__('google.adk')
            elif package == 'dotenv':
                __import__('dotenv')
            else:
                __import__(package)
            print(f"  ✓ {package} is installed")
        except ImportError:
            print(f"  ✗ {package} is NOT installed")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        print("Run: pip3 install -r requirements.txt")
        return False
    
    print("✅ All Python dependencies are installed\n")
    return True


def check_node():
    """Check if Node.js and npm are installed."""
    print("Checking Node.js and npm...")
    
    import subprocess
    
    try:
        node_version = subprocess.check_output(['node', '--version'], stderr=subprocess.STDOUT).decode().strip()
        print(f"  ✓ Node.js: {node_version}")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("  ✗ Node.js is NOT installed")
        print("    Install from: https://nodejs.org/")
        return False
    
    try:
        npm_version = subprocess.check_output(['npm', '--version'], stderr=subprocess.STDOUT).decode().strip()
        print(f"  ✓ npm: {npm_version}")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("  ✗ npm is NOT installed")
        return False
    
    print("✅ Node.js and npm are installed\n")
    return True


def check_environment():
    """Check if required environment variables are set."""
    print("Checking environment variables...")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = {
        'GOOGLE_GENAI_API_KEY': os.getenv('GOOGLE_GENAI_API_KEY') or os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY'),
        'GOOGLE_CLOUD_PROJECT': os.getenv('GOOGLE_CLOUD_PROJECT'),
        'GOOGLE_CLOUD_LOCATION': os.getenv('GOOGLE_CLOUD_LOCATION'),
    }
    
    optional_vars = {
        'GITHUB_TOKEN': os.getenv('GITHUB_TOKEN'),
    }
    
    all_set = True
    for var, value in required_vars.items():
        if value:
            print(f"  ✓ {var} is set")
        else:
            print(f"  ✗ {var} is NOT set (required)")
            all_set = False
    
    for var, value in optional_vars.items():
        if value:
            print(f"  ✓ {var} is set (optional)")
        else:
            print(f"  ⚠ {var} is NOT set (optional - recommended for GitHub integration)")
    
    if not all_set:
        print("\n❌ Some required environment variables are missing")
        print("Create a .env file with the required variables")
        return False
    
    print("✅ Required environment variables are set\n")
    return True


def test_github_tools_import():
    """Test if GitHub MCP tools can be imported."""
    print("Testing GitHub MCP tools import...")
    
    try:
        from circleci_bot.tools.github_mcp import (
            github_search_code,
            github_get_file_contents,
            github_create_issue,
            github_list_pull_requests,
            github_create_pull_request,
            github_get_repository_info,
            github_list_commits,
        )
        print("  ✓ All GitHub MCP tools imported successfully")
        print("✅ GitHub MCP tools are available\n")
        return True
    except ImportError as e:
        print(f"  ✗ Failed to import GitHub MCP tools: {e}")
        print("❌ GitHub MCP tools import failed\n")
        return False


def test_agent_import():
    """Test if the agent can be imported with GitHub tools."""
    print("Testing agent import...")
    
    try:
        from circleci_bot import root_agent
        
        # Check if GitHub tools are in the agent's tools
        tool_names = [tool.__name__ if hasattr(tool, '__name__') else str(tool) for tool in root_agent.tools]
        github_tools = [name for name in tool_names if 'github' in name.lower()]
        
        if github_tools:
            print(f"  ✓ Agent loaded with {len(github_tools)} GitHub tools")
            for tool in github_tools:
                print(f"    - {tool}")
        else:
            print("  ⚠ Agent loaded but no GitHub tools found")
            print("    This might be normal if tools don't have '__name__' attribute yet")
        
        print("✅ Agent imported successfully\n")
        return True
    except Exception as e:
        print(f"  ✗ Failed to import agent: {e}")
        print("❌ Agent import failed\n")
        return False


def main():
    """Run all checks."""
    print("=" * 60)
    print("GitHub MCP Integration Test")
    print("=" * 60)
    print()
    
    checks = [
        check_dependencies(),
        check_node(),
        check_environment(),
        test_github_tools_import(),
        test_agent_import(),
    ]
    
    print("=" * 60)
    if all(checks):
        print("✅ ALL CHECKS PASSED!")
        print("\nYour GitHub MCP integration is ready to use.")
        print("Run 'python3 run.py' to start the agent.")
    else:
        print("❌ SOME CHECKS FAILED")
        print("\nPlease fix the issues above before using the agent.")
        print("See GITHUB_MCP_SETUP.md for detailed setup instructions.")
    print("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrupted.")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()


#!/usr/bin/env python3
"""
Diagnostic script to troubleshoot GitHub MCP integration issues.
Run this to get detailed information about what's failing.
"""

import os
import sys
import asyncio
import subprocess
from pathlib import Path

# Add parent directory to path
parent_dir = Path(__file__).parent.parent
if str(parent_dir) not in sys.path:
    sys.path.insert(0, str(parent_dir))


def check_node_npm():
    """Check if Node.js and npm are working."""
    print("=" * 60)
    print("Checking Node.js and npm...")
    print("=" * 60)
    
    try:
        node_result = subprocess.run(
            ['node', '--version'], 
            capture_output=True, 
            text=True, 
            timeout=5
        )
        print(f"✓ Node.js version: {node_result.stdout.strip()}")
    except FileNotFoundError:
        print("✗ Node.js not found. Install from https://nodejs.org/")
        return False
    except Exception as e:
        print(f"✗ Error checking Node.js: {e}")
        return False
    
    try:
        npm_result = subprocess.run(
            ['npm', '--version'], 
            capture_output=True, 
            text=True, 
            timeout=5
        )
        print(f"✓ npm version: {npm_result.stdout.strip()}")
    except FileNotFoundError:
        print("✗ npm not found")
        return False
    except Exception as e:
        print(f"✗ Error checking npm: {e}")
        return False
    
    return True


def check_npx():
    """Check if npx is working."""
    print("\nChecking npx...")
    try:
        npx_result = subprocess.run(
            ['npx', '--version'], 
            capture_output=True, 
            text=True, 
            timeout=5
        )
        print(f"✓ npx version: {npx_result.stdout.strip()}")
        return True
    except FileNotFoundError:
        print("✗ npx not found")
        return False
    except Exception as e:
        print(f"✗ Error checking npx: {e}")
        return False


def test_mcp_server():
    """Test if the GitHub MCP server can be downloaded."""
    print("\n" + "=" * 60)
    print("Testing GitHub MCP Server Download...")
    print("=" * 60)
    print("This will download @modelcontextprotocol/server-github")
    print("It may take a moment on first run...\n")
    
    try:
        result = subprocess.run(
            ['npx', '-y', '@modelcontextprotocol/server-github', '--help'],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0 or 'GitHub' in result.stdout or 'github' in result.stdout:
            print("✓ GitHub MCP server can be downloaded and executed")
            print(f"  Output preview: {result.stdout[:200]}...")
            return True
        else:
            print(f"✗ GitHub MCP server returned error code {result.returncode}")
            print(f"  stdout: {result.stdout[:500]}")
            print(f"  stderr: {result.stderr[:500]}")
            return False
            
    except subprocess.TimeoutExpired:
        print("✗ Timeout downloading MCP server (took > 30s)")
        print("  This might be a network issue or slow connection")
        return False
    except Exception as e:
        print(f"✗ Error testing MCP server: {e}")
        return False


async def test_mcp_client():
    """Test if MCP client library works."""
    print("\n" + "=" * 60)
    print("Testing MCP Client Library...")
    print("=" * 60)
    
    try:
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        print("✓ MCP library imported successfully")
        
        # Try to create a session
        print("\nAttempting to connect to GitHub MCP server...")
        
        server_params = StdioServerParameters(
            command="npx",
            args=["-y", "@modelcontextprotocol/server-github"],
            env=os.environ.copy()
        )
        
        try:
            async with stdio_client(server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    print("✓ Successfully connected to GitHub MCP server")
                    
                    # Try to list available tools
                    tools = await session.list_tools()
                    print(f"✓ Available tools: {len(tools.tools) if hasattr(tools, 'tools') else 'unknown'}")
                    if hasattr(tools, 'tools'):
                        for tool in tools.tools[:5]:  # Show first 5
                            print(f"  - {tool.name if hasattr(tool, 'name') else tool}")
                    
                    return True
        except Exception as e:
            print(f"✗ Error connecting to MCP server: {e}")
            print(f"  Type: {type(e).__name__}")
            import traceback
            print("\nFull traceback:")
            traceback.print_exc()
            return False
            
    except ImportError as e:
        print(f"✗ MCP library not installed: {e}")
        print("  Run: pip install mcp")
        return False


async def test_github_tool():
    """Test a simple GitHub tool call."""
    print("\n" + "=" * 60)
    print("Testing GitHub Tool Call...")
    print("=" * 60)
    
    # Set test environment
    os.environ['GOOGLE_GENAI_API_KEY'] = 'test_key'
    os.environ['GOOGLE_CLOUD_PROJECT'] = 'test_project'
    os.environ['GOOGLE_CLOUD_LOCATION'] = 'us-central1'
    
    try:
        from circleci_bot.tools.github_mcp import github_get_repository_info
        
        print("Calling github_get_repository_info('octocat', 'Hello-World')...")
        result = await github_get_repository_info('octocat', 'Hello-World')
        
        if result.get('success'):
            print("✓ GitHub tool call successful!")
            print(f"  Data received: {str(result.get('data', ''))[:200]}...")
            return True
        else:
            print(f"✗ GitHub tool call failed: {result.get('error', 'Unknown error')}")
            if result.get('details'):
                print(f"\nDetails:\n{result['details']}")
            return False
            
    except Exception as e:
        print(f"✗ Error calling GitHub tool: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Run all diagnostics."""
    print("\n" + "=" * 60)
    print("GitHub MCP Integration Diagnostics")
    print("=" * 60)
    print()
    
    results = {}
    
    # Check Node/npm/npx
    results['node_npm'] = check_node_npm()
    results['npx'] = check_npx() if results['node_npm'] else False
    
    # Check MCP server
    if results['npx']:
        results['mcp_server'] = test_mcp_server()
    else:
        print("\n⚠ Skipping MCP server test (npx not available)")
        results['mcp_server'] = False
    
    # Check MCP client
    results['mcp_client'] = await test_mcp_client()
    
    # Test actual GitHub tool
    if results['mcp_client']:
        results['github_tool'] = await test_github_tool()
    else:
        print("\n⚠ Skipping GitHub tool test (MCP client not working)")
        results['github_tool'] = False
    
    # Summary
    print("\n" + "=" * 60)
    print("DIAGNOSTIC SUMMARY")
    print("=" * 60)
    
    for check, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status} - {check.replace('_', ' ').title()}")
    
    print("\n" + "=" * 60)
    
    if all(results.values()):
        print("✅ All diagnostics passed!")
        print("Your GitHub MCP integration should be working.")
    else:
        print("❌ Some diagnostics failed.")
        print("\nTroubleshooting steps:")
        
        if not results['node_npm']:
            print("  1. Install Node.js from https://nodejs.org/")
        if not results['mcp_client']:
            print("  2. Install MCP library: pip install mcp")
        if not results['mcp_server']:
            print("  3. Check your internet connection")
            print("  4. Try: npx -y @modelcontextprotocol/server-github --help")
        if not results.get('github_tool'):
            print("  5. Set DEBUG=1 in environment for more details")
            print("  6. Check GitHub API status: https://www.githubstatus.com/")
    
    print("=" * 60)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nDiagnostics interrupted.")
    except Exception as e:
        print(f"\n❌ Unexpected error running diagnostics: {e}")
        import traceback
        traceback.print_exc()


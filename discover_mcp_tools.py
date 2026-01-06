#!/usr/bin/env python3
"""
Discover available tools from the GitHub MCP server.
This will show us exactly what tools we can use.
"""

import asyncio
import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def discover_tools():
    """Connect to GitHub MCP server and list available tools."""
    print("Connecting to GitHub MCP server...")
    print("=" * 60)
    
    server_params = StdioServerParameters(
        command="npx",
        args=["-y", "@modelcontextprotocol/server-github"],
        env=os.environ.copy()
    )
    
    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                # Initialize the session
                await session.initialize()
                print("✓ Connected to GitHub MCP server\n")
                
                # List available tools
                tools_result = await session.list_tools()
                
                print(f"Found {len(tools_result.tools)} available tools:\n")
                
                for i, tool in enumerate(tools_result.tools, 1):
                    print(f"{i}. {tool.name}")
                    if hasattr(tool, 'description') and tool.description:
                        print(f"   Description: {tool.description}")
                    
                    if hasattr(tool, 'inputSchema') and tool.inputSchema:
                        schema = tool.inputSchema
                        if isinstance(schema, dict):
                            properties = schema.get('properties', {})
                            required = schema.get('required', [])
                            
                            if properties:
                                print(f"   Parameters:")
                                for param_name, param_info in properties.items():
                                    param_type = param_info.get('type', 'unknown')
                                    param_desc = param_info.get('description', '')
                                    is_required = ' (required)' if param_name in required else ' (optional)'
                                    print(f"     - {param_name}: {param_type}{is_required}")
                                    if param_desc:
                                        print(f"       {param_desc}")
                    
                    print()
                
                return tools_result.tools
    
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    print("\nGitHub MCP Server Tool Discovery")
    print("=" * 60)
    print()
    
    tools = asyncio.run(discover_tools())
    
    if tools:
        print("=" * 60)
        print("✅ Discovery complete!")
        print("\nNow we can update github_mcp.py to use these exact tool names.")
    else:
        print("=" * 60)
        print("❌ Could not discover tools.")
        print("Make sure Node.js and npm are installed.")


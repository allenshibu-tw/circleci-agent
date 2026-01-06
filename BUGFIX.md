# GitHub MCP Integration - Bug Fix

## Issue
After initial implementation, the module failed to load with the error:
```
cannot import name 'function_tool' from 'google.adk.tools.function_tool'
```

## Root Cause
The GitHub MCP tools were using the `@function_tool` decorator from `google.adk.tools.function_tool`, but this decorator doesn't exist or isn't available in the installed version of Google ADK.

## Solution
Removed the `@function_tool` decorator and changed all GitHub tool functions to match the pattern used by existing RAG tools in the project:

### Before (Broken)
```python
from google.adk.tools.function_tool import function_tool

@function_tool
async def github_search_code(query: str, ...) -> str:
    # ...
    return json.dumps(result, indent=2)
```

### After (Fixed)
```python
# No decorator needed
async def github_search_code(query: str, ...) -> dict:
    # ...
    return result  # Return dict directly, not JSON string
```

## Changes Made

### 1. Removed `@function_tool` Decorator
- Removed import: `from google.adk.tools.function_tool import function_tool`
- Removed `@function_tool` decorator from all 7 GitHub tool functions

### 2. Changed Return Types
- **Before**: Functions returned `str` (JSON-formatted)
- **After**: Functions return `dict` (Python dictionary)
- Removed `json.dumps()` calls

### 3. Updated Function Signatures
All functions now follow the same pattern as existing tools:
- Plain async functions (no decorators)
- Return dictionaries instead of JSON strings
- Google ADK automatically handles tool registration

### 4. Fixed Module References
Updated all references from `circleci_agent` to `circleci_bot`:
- `run.py`
- `examples/github_mcp_example.py`
- `test_github_mcp.py`
- `README.md`
- `GITHUB_MCP_SETUP.md`

## Verification

Successfully tested import:
```bash
python3 -c "from circleci_bot import root_agent; print(len(root_agent.tools))"
# Output: 10 (3 RAG tools + 7 GitHub tools)
```

## Files Modified
1. `/tools/github_mcp.py` - Removed decorators and changed return types
2. `run.py` - Fixed import statement
3. `examples/github_mcp_example.py` - Fixed import statement
4. `test_github_mcp.py` - Fixed import statements and module references
5. `README.md` - Fixed module name references
6. `GITHUB_MCP_SETUP.md` - Fixed module name references

## Result
✅ Module loads successfully
✅ All 10 tools (3 RAG + 7 GitHub) are registered
✅ No import errors
✅ Ready to use!

## Lesson Learned
When creating tools for Google ADK agents, follow the existing patterns in the codebase rather than assuming decorator-based registration. The ADK framework automatically discovers and registers functions based on their signatures and the way they're added to the `Agent` tools list.


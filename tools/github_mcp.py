"""
GitHub MCP (Model Context Protocol) Client tool.

This tool allows the agent to interact with GitHub repositories using the MCP protocol.
It can search code, read files, create issues, list PRs, and perform other GitHub operations.

Note: If MCP is not available, falls back to direct GitHub API calls.
"""

import os
import json
import base64
from typing import Any, Dict, List, Optional


async def _call_github_api_direct(endpoint: str, method: str = "GET", data: Optional[Dict] = None) -> Dict[str, Any]:
    """
    Fallback: Call GitHub REST API directly if MCP fails.
    """
    try:
        import aiohttp
        import ssl
        import certifi
        
        github_token = os.getenv("GITHUB_TOKEN", "")
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "CircleCI-Bot"
        }
        if github_token:
            headers["Authorization"] = f"token {github_token}"
        
        url = f"https://api.github.com/{endpoint}"
        
        # Create SSL context
        ssl_context = ssl.create_default_context(cafile=certifi.where())
        
        async with aiohttp.ClientSession() as session:
            if method == "GET":
                async with session.get(url, headers=headers, ssl=ssl_context) as response:
                    if response.status == 200:
                        result = await response.json()
                        return {"success": True, "data": result}
                    else:
                        error_text = await response.text()
                        return {"success": False, "error": f"GitHub API error {response.status}: {error_text}"}
            elif method == "POST":
                async with session.post(url, headers=headers, json=data, ssl=ssl_context) as response:
                    if response.status in [200, 201]:
                        result = await response.json()
                        return {"success": True, "data": result}
                    else:
                        error_text = await response.text()
                        return {"success": False, "error": f"GitHub API error {response.status}: {error_text}"}
    
    except ImportError as e:
        missing_pkg = "aiohttp" if "aiohttp" in str(e) else "certifi"
        return {
            "success": False,
            "error": f"{missing_pkg} not installed. Install with: pip install {missing_pkg}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"GitHub API error: {str(e)}"
        }


async def _call_github_mcp(operation: str, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Internal function to call the GitHub MCP server.
    
    This uses the MCP client library to communicate with a GitHub MCP server.
    """
    try:
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        import traceback
        
    except ImportError as e:
        return {
            "success": False,
            "error": f"MCP client library not installed. Please run: pip install mcp (Details: {str(e)})"
        }
    
    try:
        # GitHub MCP server configuration
        github_token = os.getenv("GITHUB_TOKEN", "")
        
        server_params = StdioServerParameters(
            command="npx",
            args=["-y", "@modelcontextprotocol/server-github"],
            env={
                **os.environ.copy(),
                "GITHUB_PERSONAL_ACCESS_TOKEN": github_token
            }
        )
        
        # Use the stdio_client context manager properly
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                # Initialize the session
                await session.initialize()
                
                # Call the appropriate tool on the MCP server
                result = await session.call_tool(operation, params)
                
                # Extract content from result
                if hasattr(result, 'content'):
                    content = result.content
                    # If content is a list of items, extract text/data
                    if isinstance(content, list) and len(content) > 0:
                        if hasattr(content[0], 'text'):
                            return {
                                "success": True,
                                "data": content[0].text
                            }
                        else:
                            return {
                                "success": True,
                                "data": str(content[0])
                            }
                    return {
                        "success": True,
                        "data": content
                    }
                else:
                    return {
                        "success": True,
                        "data": str(result)
                    }
    
    except FileNotFoundError as e:
        return {
            "success": False,
            "error": "npx command not found. Please install Node.js and npm from https://nodejs.org/"
        }
    except PermissionError as e:
        return {
            "success": False,
            "error": f"Permission denied when running npx. Check file permissions: {str(e)}"
        }
    except TimeoutError as e:
        return {
            "success": False,
            "error": "GitHub MCP server timeout. Check your internet connection."
        }
    except Exception as e:
        # Get more detailed error information
        error_details = traceback.format_exc()
        error_msg = str(e)
        
        # Check for common issues
        if "GITHUB_PERSONAL_ACCESS_TOKEN" in error_msg or "authentication" in error_msg.lower():
            return {
                "success": False,
                "error": f"GitHub authentication failed. Check your GITHUB_TOKEN in .env file. Error: {error_msg}"
            }
        elif "rate limit" in error_msg.lower():
            return {
                "success": False,
                "error": f"GitHub API rate limit exceeded. Add a GITHUB_TOKEN to .env for higher limits. Error: {error_msg}"
            }
        elif "not found" in error_msg.lower() or "404" in error_msg:
            return {
                "success": False,
                "error": f"Resource not found on GitHub. Check repository/file paths. Error: {error_msg}"
            }
        else:
            return {
                "success": False,
                "error": f"GitHub MCP error: {error_msg}",
                "details": error_details if os.getenv("DEBUG") else None
            }


async def github_search_code(
    query: str,
    repo: Optional[str] = None,
    max_results: int = 5
) -> dict:
    """
    Search for code in GitHub repositories.
    
    Args:
        query: The search query (e.g., "language:python sort algorithm")
        repo: Optional repository filter (e.g., "owner/repo")
        max_results: Maximum number of results to return (default: 5)
    
    Returns:
        dict with search results including file paths and code snippets.
    """
    params = {
        "query": query,
        "max_results": max_results
    }
    if repo:
        params["repo"] = repo
    
    result = await _call_github_mcp("search_code", params)
    return result


async def github_get_file_contents(
    owner: str,
    repo: str,
    path: str,
    branch: Optional[str] = None
) -> dict:
    """
    Get the contents of a file from a GitHub repository.
    
    Args:
        owner: Repository owner (user or organization)
        repo: Repository name
        path: Path to the file in the repository
        branch: Optional branch name (defaults to default branch)
    
    Returns:
        dict with file contents and metadata.
    """
    # Try direct GitHub API as fallback
    endpoint = f"repos/{owner}/{repo}/contents/{path}"
    if branch:
        endpoint += f"?ref={branch}"
    
    result = await _call_github_api_direct(endpoint)
    
    if result.get("success"):
        data = result.get("data", {})
        content = data.get("content", "")
        
        # Decode base64 content if present
        if content:
            try:
                decoded_content = base64.b64decode(content).decode('utf-8')
                return {
                    "status": "success",
                    "content": decoded_content,
                    "path": path,
                    "sha": data.get("sha"),
                    "size": data.get("size"),
                    "message": f"Retrieved {path} from {owner}/{repo}"
                }
            except Exception as e:
                return {
                    "status": "error",
                    "error": f"Failed to decode content: {str(e)}",
                    "message": f"Could not decode {path}"
                }
        else:
            return {
                "status": "error",
                "error": "No content found in response",
                "message": f"File {path} appears to be empty or is a directory"
            }
    else:
        return {
            "status": "error",
            "error": result.get("error", "Unknown error"),
            "message": f"Failed to get file {path} from {owner}/{repo}"
        }


async def github_create_issue(
    owner: str,
    repo: str,
    title: str,
    body: str,
    labels: Optional[List[str]] = None,
    assignees: Optional[List[str]] = None
) -> dict:
    """
    Create a new issue in a GitHub repository.
    
    Args:
        owner: Repository owner (user or organization)
        repo: Repository name
        title: Issue title
        body: Issue description/body
        labels: Optional list of label names
        assignees: Optional list of GitHub usernames to assign
    
    Returns:
        dict with created issue details including issue number and URL.
    """
    params = {
        "owner": owner,
        "repo": repo,
        "title": title,
        "body": body
    }
    if labels:
        params["labels"] = labels
    if assignees:
        params["assignees"] = assignees
    
    result = await _call_github_mcp("create_issue", params)
    return result


async def github_list_pull_requests(
    owner: str,
    repo: str,
    state: str = "open",
    max_results: int = 10
) -> dict:
    """
    List pull requests in a GitHub repository.
    
    Args:
        owner: Repository owner (user or organization)
        repo: Repository name
        state: PR state filter - "open", "closed", or "all" (default: "open")
        max_results: Maximum number of results to return (default: 10)
    
    Returns:
        dict with list of pull requests and their details.
    """
    params = {
        "owner": owner,
        "repo": repo,
        "state": state,
        "max_results": max_results
    }
    
    result = await _call_github_mcp("list_pull_requests", params)
    return result


async def github_create_pull_request(
    owner: str,
    repo: str,
    title: str,
    body: str,
    head: str,
    base: str
) -> dict:
    """
    Create a new pull request in a GitHub repository.
    
    Args:
        owner: Repository owner (user or organization)
        repo: Repository name
        title: PR title
        body: PR description/body
        head: The name of the branch where your changes are implemented
        base: The name of the branch you want the changes pulled into (e.g., "main")
    
    Returns:
        dict with created PR details including PR number and URL.
    """
    params = {
        "owner": owner,
        "repo": repo,
        "title": title,
        "body": body,
        "head": head,
        "base": base
    }
    
    result = await _call_github_mcp("create_pull_request", params)
    return result


async def github_get_repository_info(
    owner: str,
    repo: str
) -> dict:
    """
    Get information about a GitHub repository.
    
    Args:
        owner: Repository owner (user or organization)
        repo: Repository name
    
    Returns:
        dict with repository information including description, stars, language, etc.
    """
    # Try direct GitHub API as fallback
    endpoint = f"repos/{owner}/{repo}"
    result = await _call_github_api_direct(endpoint)
    
    if result.get("success"):
        return {
            "status": "success",
            "repository": result.get("data", {}),
            "message": f"Retrieved info for {owner}/{repo}"
        }
    else:
        return {
            "status": "error",
            "error": result.get("error", "Unknown error"),
            "message": f"Failed to get repository info for {owner}/{repo}"
        }


async def github_list_commits(
    owner: str,
    repo: str,
    branch: Optional[str] = None,
    max_results: int = 10
) -> dict:
    """
    List commits in a GitHub repository.
    
    Args:
        owner: Repository owner (user or organization)
        repo: Repository name
        branch: Optional branch name (defaults to default branch)
        max_results: Maximum number of results to return (default: 10)
    
    Returns:
        dict with list of commits and their details.
    """
    params = {
        "owner": owner,
        "repo": repo,
        "max_results": max_results
    }
    if branch:
        params["branch"] = branch
    
    result = await _call_github_mcp("list_commits", params)
    return result


async def github_create_branch(
    owner: str,
    repo: str,
    branch_name: str,
    from_branch: Optional[str] = None
) -> dict:
    """
    Create a new branch in a GitHub repository.
    
    Args:
        owner: Repository owner (user or organization)
        repo: Repository name
        branch_name: Name for the new branch (e.g., "add-circleci-config")
        from_branch: Optional source branch to branch from (defaults to default branch)
    
    Returns:
        dict with created branch details.
    """
    try:
        import aiohttp
        import ssl
        import certifi
        
        github_token = os.getenv("GITHUB_TOKEN", "")
        if not github_token:
            return {
                "status": "error",
                "error": "GITHUB_TOKEN not set. Please add it to your .env file.",
                "message": "Authentication required to create branches"
            }
        
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "CircleCI-Bot",
            "Authorization": f"token {github_token}"
        }
        
        ssl_context = ssl.create_default_context(cafile=certifi.where())
        
        async with aiohttp.ClientSession() as session:
            # First, get the SHA of the source branch
            source_branch = from_branch or "main"
            ref_url = f"https://api.github.com/repos/{owner}/{repo}/git/ref/heads/{source_branch}"
            
            async with session.get(ref_url, headers=headers, ssl=ssl_context) as response:
                if response.status == 404 and source_branch == "main":
                    # Try 'master' if 'main' doesn't exist
                    source_branch = "master"
                    ref_url = f"https://api.github.com/repos/{owner}/{repo}/git/ref/heads/{source_branch}"
                    async with session.get(ref_url, headers=headers, ssl=ssl_context) as retry_response:
                        if retry_response.status != 200:
                            error_text = await retry_response.text()
                            return {
                                "status": "error",
                                "error": f"Could not find source branch: {error_text}",
                                "message": f"Failed to find branch 'main' or 'master' in {owner}/{repo}"
                            }
                        ref_data = await retry_response.json()
                elif response.status != 200:
                    error_text = await response.text()
                    return {
                        "status": "error",
                        "error": f"Could not find source branch: {error_text}",
                        "message": f"Failed to get branch {source_branch} from {owner}/{repo}"
                    }
                else:
                    ref_data = await response.json()
            
            sha = ref_data["object"]["sha"]
            
            # Create the new branch
            create_url = f"https://api.github.com/repos/{owner}/{repo}/git/refs"
            create_data = {
                "ref": f"refs/heads/{branch_name}",
                "sha": sha
            }
            
            async with session.post(create_url, headers=headers, json=create_data, ssl=ssl_context) as response:
                if response.status == 201:
                    result = await response.json()
                    return {
                        "status": "success",
                        "branch": branch_name,
                        "sha": sha,
                        "from_branch": source_branch,
                        "message": f"Created branch '{branch_name}' from '{source_branch}' in {owner}/{repo}"
                    }
                elif response.status == 422:
                    return {
                        "status": "error",
                        "error": "Branch already exists",
                        "message": f"Branch '{branch_name}' already exists in {owner}/{repo}"
                    }
                else:
                    error_text = await response.text()
                    return {
                        "status": "error",
                        "error": f"GitHub API error {response.status}: {error_text}",
                        "message": f"Failed to create branch '{branch_name}'"
                    }
    
    except ImportError as e:
        missing_pkg = "aiohttp" if "aiohttp" in str(e) else "certifi"
        return {
            "status": "error",
            "error": f"{missing_pkg} not installed. Install with: pip install {missing_pkg}"
        }
    except Exception as e:
        return {
            "status": "error",
            "error": f"Error creating branch: {str(e)}",
            "message": f"Failed to create branch '{branch_name}'"
        }


async def github_create_or_update_file(
    owner: str,
    repo: str,
    path: str,
    content: str,
    message: str,
    branch: str,
    sha: Optional[str] = None
) -> dict:
    """
    Create or update a file in a GitHub repository.
    
    Args:
        owner: Repository owner (user or organization)
        repo: Repository name
        path: Path for the file in the repository (e.g., ".circleci/config.yml")
        content: The file content to write
        message: Commit message
        branch: Branch to commit to
        sha: Optional SHA of the file being replaced (required for updates, not for new files)
    
    Returns:
        dict with commit details and file information.
    """
    try:
        import aiohttp
        import ssl
        import certifi
        
        github_token = os.getenv("GITHUB_TOKEN", "")
        if not github_token:
            return {
                "status": "error",
                "error": "GITHUB_TOKEN not set. Please add it to your .env file.",
                "message": "Authentication required to create/update files"
            }
        
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "CircleCI-Bot",
            "Authorization": f"token {github_token}"
        }
        
        ssl_context = ssl.create_default_context(cafile=certifi.where())
        
        # Encode content to base64
        encoded_content = base64.b64encode(content.encode('utf-8')).decode('utf-8')
        
        url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"
        
        data = {
            "message": message,
            "content": encoded_content,
            "branch": branch
        }
        
        # If sha is not provided, check if file exists to get it
        if sha:
            data["sha"] = sha
        else:
            async with aiohttp.ClientSession() as session:
                check_url = f"{url}?ref={branch}"
                async with session.get(check_url, headers=headers, ssl=ssl_context) as response:
                    if response.status == 200:
                        existing_file = await response.json()
                        data["sha"] = existing_file.get("sha")
        
        async with aiohttp.ClientSession() as session:
            async with session.put(url, headers=headers, json=data, ssl=ssl_context) as response:
                if response.status in [200, 201]:
                    result = await response.json()
                    commit_info = result.get("commit", {})
                    return {
                        "status": "success",
                        "path": path,
                        "branch": branch,
                        "sha": result.get("content", {}).get("sha"),
                        "commit_sha": commit_info.get("sha"),
                        "commit_url": commit_info.get("html_url"),
                        "message": f"Successfully {'updated' if sha or data.get('sha') else 'created'} {path} on branch '{branch}'"
                    }
                else:
                    error_text = await response.text()
                    return {
                        "status": "error",
                        "error": f"GitHub API error {response.status}: {error_text}",
                        "message": f"Failed to create/update {path} on branch '{branch}'"
                    }
    
    except ImportError as e:
        missing_pkg = "aiohttp" if "aiohttp" in str(e) else "certifi"
        return {
            "status": "error",
            "error": f"{missing_pkg} not installed. Install with: pip install {missing_pkg}"
        }
    except Exception as e:
        return {
            "status": "error",
            "error": f"Error creating/updating file: {str(e)}",
            "message": f"Failed to create/update {path}"
        }


async def github_preview_circleci_push(
    owner: str,
    repo: str,
    config_content: str,
    branch_name: Optional[str] = None,
    base_branch: Optional[str] = None,
    pr_title: Optional[str] = None,
    pr_body: Optional[str] = None
) -> dict:
    """
    Preview what will happen when pushing a CircleCI config to a new branch and creating a PR.
    This does NOT make any changes - it only shows what WOULD be done.
    
    IMPORTANT: Always call this function FIRST to show the user what will happen,
    then ask for confirmation before calling github_push_circleci_config.
    
    Args:
        owner: Repository owner (user or organization)
        repo: Repository name
        config_content: The CircleCI config.yml content
        branch_name: Optional name for the new branch (defaults to "add-circleci-config-{timestamp}")
        base_branch: Optional base branch to create from and PR into (defaults to "main")
        pr_title: Optional PR title (defaults to "Add CircleCI configuration")
        pr_body: Optional PR description
    
    Returns:
        dict with preview of what will be done (no actual changes made).
    """
    import time
    
    # Generate default branch name with timestamp if not provided
    if not branch_name:
        timestamp = int(time.time())
        branch_name = f"add-circleci-config-{timestamp}"
    
    # Default values
    base = base_branch or "main"
    title = pr_title or "Add CircleCI configuration"
    body = pr_body or """## Summary
This pull request adds a CircleCI configuration file to enable CI/CD for this repository.

## Changes
- Added `.circleci/config.yml` with the generated pipeline configuration

## Generated by
CircleCI Config Generator Bot 🤖
"""
    
    # Calculate config file size
    config_lines = len(config_content.strip().split('\n'))
    config_size = len(config_content.encode('utf-8'))
    
    return {
        "status": "preview",
        "message": "⚠️ PREVIEW ONLY - No changes have been made yet. Please confirm to proceed.",
        "requires_confirmation": True,
        "planned_actions": [
            {
                "step": 1,
                "action": "Create branch",
                "details": f"Create new branch '{branch_name}' from '{base}'"
            },
            {
                "step": 2,
                "action": "Push file",
                "details": f"Create file '.circleci/config.yml' ({config_lines} lines, {config_size} bytes)"
            },
            {
                "step": 3,
                "action": "Create pull request",
                "details": f"Open PR titled '{title}' from '{branch_name}' → '{base}'"
            }
        ],
        "summary": {
            "repository": f"{owner}/{repo}",
            "new_branch": branch_name,
            "base_branch": base,
            "file_path": ".circleci/config.yml",
            "pr_title": title,
            "config_preview": config_content[:500] + ("..." if len(config_content) > 500 else "")
        },
        "confirmation_params": {
            "owner": owner,
            "repo": repo,
            "config_content": config_content,
            "branch_name": branch_name,
            "base_branch": base,
            "pr_title": title,
            "pr_body": body
        }
    }


async def github_push_circleci_config(
    owner: str,
    repo: str,
    config_content: str,
    branch_name: Optional[str] = None,
    base_branch: Optional[str] = None,
    pr_title: Optional[str] = None,
    pr_body: Optional[str] = None,
    confirmed: bool = False
) -> dict:
    """
    Push a CircleCI config to a new branch and create a pull request.
    This combines branch creation, file creation, and PR creation into one operation.
    
    IMPORTANT: The 'confirmed' parameter MUST be set to True to execute this action.
    Always call github_preview_circleci_push first to show the user what will happen,
    then only call this function with confirmed=True after the user explicitly confirms.
    
    Args:
        owner: Repository owner (user or organization)
        repo: Repository name
        config_content: The CircleCI config.yml content
        branch_name: Optional name for the new branch (defaults to "add-circleci-config-{timestamp}")
        base_branch: Optional base branch to create from and PR into (defaults to "main")
        pr_title: Optional PR title (defaults to "Add CircleCI configuration")
        pr_body: Optional PR description
        confirmed: REQUIRED - Must be True to execute. Set to True only after user confirms.
    
    Returns:
        dict with details about the created branch, commit, and pull request.
    """
    import time
    
    # Safety check: require explicit confirmation
    if not confirmed:
        return {
            "status": "error",
            "error": "Confirmation required",
            "message": "⚠️ This action requires explicit confirmation. Please call github_preview_circleci_push first to show the user what will happen, then call this function with confirmed=True only after the user explicitly confirms they want to proceed.",
            "hint": "Use github_preview_circleci_push to preview changes first"
        }
    
    # Generate default branch name with timestamp if not provided
    if not branch_name:
        timestamp = int(time.time())
        branch_name = f"add-circleci-config-{timestamp}"
    
    # Default values
    base = base_branch or "main"
    title = pr_title or "Add CircleCI configuration"
    body = pr_body or """## Summary
This pull request adds a CircleCI configuration file to enable CI/CD for this repository.

## Changes
- Added `.circleci/config.yml` with the generated pipeline configuration

## Generated by
CircleCI Config Generator Bot 🤖
"""
    
    results = {
        "branch": None,
        "file": None,
        "pull_request": None
    }
    
    # Step 1: Create the branch
    branch_result = await github_create_branch(
        owner=owner,
        repo=repo,
        branch_name=branch_name,
        from_branch=base
    )
    
    results["branch"] = branch_result
    
    if branch_result.get("status") != "success":
        return {
            "status": "error",
            "step": "create_branch",
            "error": branch_result.get("error"),
            "message": f"Failed to create branch: {branch_result.get('message')}",
            "results": results
        }
    
    # Update base branch if it was auto-detected as 'master'
    actual_base = branch_result.get("from_branch", base)
    
    # Step 2: Create the config file
    file_result = await github_create_or_update_file(
        owner=owner,
        repo=repo,
        path=".circleci/config.yml",
        content=config_content,
        message="Add CircleCI configuration",
        branch=branch_name
    )
    
    results["file"] = file_result
    
    if file_result.get("status") != "success":
        return {
            "status": "error",
            "step": "create_file",
            "error": file_result.get("error"),
            "message": f"Failed to create config file: {file_result.get('message')}",
            "results": results
        }
    
    # Step 3: Create the pull request
    pr_result = await github_create_pull_request(
        owner=owner,
        repo=repo,
        title=title,
        body=body,
        head=branch_name,
        base=actual_base
    )
    
    results["pull_request"] = pr_result
    
    # Check if PR was successful (handle both direct API and MCP responses)
    pr_success = pr_result.get("success") or pr_result.get("status") == "success"
    
    if not pr_success:
        return {
            "status": "error",
            "step": "create_pull_request",
            "error": pr_result.get("error"),
            "message": f"Failed to create pull request",
            "results": results
        }
    
    return {
        "status": "success",
        "message": f"✅ Successfully created branch '{branch_name}', pushed CircleCI config, and opened a pull request",
        "branch": branch_name,
        "base_branch": actual_base,
        "file_path": ".circleci/config.yml",
        "results": results
    }


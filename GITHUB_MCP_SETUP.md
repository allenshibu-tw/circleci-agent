# GitHub MCP Integration Setup Guide

This guide will help you set up the GitHub MCP (Model Context Protocol) integration for the CircleCI Config Generator Agent.

## Prerequisites

1. **Node.js and npm** (required for GitHub MCP server)
   - Node.js v16 or higher
   - npm v7 or higher

2. **Python packages** (install via requirements.txt)
   - `mcp` - Model Context Protocol client library
   - Other dependencies listed in requirements.txt

3. **GitHub Personal Access Token** (optional but recommended)

## Installation Steps

### 1. Install Python Dependencies

```bash
pip3 install -r requirements.txt
```

This will install:
- `google-adk` - Google Agent Development Kit
- `python-dotenv` - Environment variable management
- `vertexai` - Google Vertex AI for RAG
- `mcp` - Model Context Protocol client

### 2. Install Node.js Dependencies (Automatic)

The GitHub MCP server is automatically installed and run via `npx` when needed. No manual installation required!

The agent uses: `npx -y @modelcontextprotocol/server-github`

### 3. Set Up Environment Variables

Create a `.env` file in the project root with the following:

```bash
# Required: Google Generative AI API Key
GOOGLE_GENAI_API_KEY=your_google_genai_api_key_here

# Required for RAG: Google Cloud Project settings
GOOGLE_CLOUD_PROJECT=your_gcp_project_id
GOOGLE_CLOUD_LOCATION=us-central1

# Optional: GitHub Personal Access Token
GITHUB_TOKEN=your_github_personal_access_token_here
```

### 4. Generate GitHub Personal Access Token (Optional)

While the GitHub MCP integration can work without a token, having one provides:
- Higher rate limits
- Access to private repositories
- Better reliability

To create a token:

1. Go to GitHub Settings: https://github.com/settings/tokens
2. Click "Generate new token" → "Generate new token (classic)"
3. Give it a descriptive name (e.g., "CircleCI Agent MCP")
4. Select the following scopes:
   - `repo` (Full control of private repositories)
   - `read:org` (Read org and team membership)
5. Click "Generate token"
6. Copy the token and add it to your `.env` file

## Testing the Integration

### Quick Test

Run the interactive agent:

```bash
python3 run.py
```

Try these commands:

1. **Search for configs:**
   ```
   Search for CircleCI configs using Docker
   ```

2. **Get repository info:**
   ```
   Get information about the circleci/circleci-docs repository
   ```

3. **Read a config file:**
   ```
   Get the .circleci/config.yml file from facebook/react
   ```

### Run Examples

The `examples/github_mcp_example.py` file contains several usage examples:

```bash
cd circleci_bot
python3 examples/github_mcp_example.py
```

## Available GitHub Tools

The agent has access to these GitHub MCP tools:

1. **github_search_code** - Search for code across GitHub repositories
2. **github_get_file_contents** - Read files from any public repository
3. **github_create_issue** - Create issues in repositories
4. **github_list_pull_requests** - List PRs in a repository
5. **github_create_pull_request** - Create new pull requests
6. **github_get_repository_info** - Get repository metadata
7. **github_list_commits** - List recent commits

## Troubleshooting

### "MCP client library not installed"

Install the mcp package:
```bash
pip3 install mcp
```

### "npx command not found"

Install Node.js and npm:
- macOS: `brew install node`
- Ubuntu/Debian: `sudo apt install nodejs npm`
- Windows: Download from https://nodejs.org/

### "GitHub API rate limit exceeded"

Add a GitHub Personal Access Token to your `.env` file to increase rate limits.

### "Permission denied" or "401 Unauthorized"

Check that your GitHub token has the correct scopes (repo, read:org).

## Usage Examples

### Example 1: Analyze a Repository
```python
from circleci_bot import root_agent

chat = root_agent.start_chat()
response = chat.send_message(
    "Get the repository info for facebook/react and suggest a CircleCI config"
)
print(response.text)
```

### Example 2: Find Similar Configs
```python
response = chat.send_message(
    "Search for Python Django CircleCI configs in GitHub and show me the best examples"
)
print(response.text)
```

### Example 3: Read Existing Config
```python
response = chat.send_message(
    "Read the CircleCI config from circleci/circleci-docs and explain what it does"
)
print(response.text)
```

## Security Notes

- **Never commit your `.env` file** - it's already in `.gitignore`
- **Use tokens with minimal required scopes**
- **Rotate tokens regularly**
- **Don't share tokens in code or commits**

## Next Steps

1. ✅ Set up your `.env` file with required credentials
2. ✅ Test the integration with `python3 run.py`
3. ✅ Try the example queries above
4. ✅ Explore the examples in `examples/github_mcp_example.py`
5. ✅ Build your own workflows combining GitHub and config generation!

## Additional Resources

- [GitHub Personal Access Tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [CircleCI Documentation](https://circleci.com/docs/)
- [Google ADK Documentation](https://github.com/google/adk)

## Support

If you encounter issues:
1. Check that all prerequisites are installed
2. Verify your `.env` file has correct values
3. Test with simple queries first
4. Check the terminal output for detailed error messages


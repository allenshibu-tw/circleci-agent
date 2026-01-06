# CircleCI Config Generator Agent

A specialized DevOps AI Agent that generates high-quality, valid `.circleci/config.yml` files based on user requirements. Built with Google's Agent Development Kit (ADK) and powered by Gemini 2.5 Pro.

## Features

- 🤖 AI-powered CircleCI config generation
- 📚 RAG-enabled with access to CircleCI documentation
- 🛠️ Tools for managing Vertex AI RAG corpora
- 🔧 GitHub integration via MCP (Model Context Protocol)
- 🎯 Generates version 2.1 YAML configs with best practices

## Prerequisites

1. **Python 3.8+**
2. **Node.js and npm** (for GitHub MCP server)
3. **Google Cloud Project** with Vertex AI enabled (for RAG functionality)
4. **Environment Variables**:
   - `GOOGLE_GENAI_API_KEY` - Your Google Generative AI API key (or `GEMINI_API_KEY` or `GOOGLE_API_KEY`)
   - `GOOGLE_CLOUD_PROJECT` - Your GCP project ID (for RAG)
   - `GOOGLE_CLOUD_LOCATION` - Your GCP location (e.g., `us-central1`, for RAG)
   - `GITHUB_TOKEN` - Your GitHub Personal Access Token (for GitHub MCP integration, optional)

## Installation

1. Install dependencies:
```bash
pip3 install -r requirements.txt
```

Or install manually:
```bash
pip3 install google-adk python-dotenv vertexai mcp
```

2. Create a `.env` file in the project root:
```bash
GOOGLE_GENAI_API_KEY=your_api_key_here
GOOGLE_CLOUD_PROJECT=your_project_id
GOOGLE_CLOUD_LOCATION=us-central1
GITHUB_TOKEN=your_github_token_here  # Optional, for GitHub integration
```

3. Authenticate with Google Cloud (for RAG functionality):
```bash
gcloud auth application-default login
```

4. Ensure Node.js and npm are installed (for GitHub MCP server):
```bash
node --version  # Should be v16 or higher
npm --version
```

## Running the Agent

### Option 1: Interactive Chat Script

Run the interactive chat interface:

```bash
python3 run.py
```

This will start an interactive session where you can ask the agent to generate CircleCI configs.

### Option 2: Python Script

Use the agent programmatically:

```python
from circleci_bot import root_agent

# Start a chat session
chat = root_agent.start_chat()

# Send a message
response = chat.send_message("Generate a CircleCI config for a Node.js app with tests and AWS deployment")
print(response.text)
```

### Option 3: ADK CLI (if available)

If you have the ADK CLI installed:

```bash
adk run circleci_bot
```

## Example Usage

Once running, you can ask questions like:

- "Generate a CircleCI config for a Python Django app with PostgreSQL tests"
- "Create a config for a Node.js app that deploys to AWS S3"
- "I need a config for a React app with Jest tests and Docker builds"
- "Show me the CircleCI config from the owner/repo repository"
- "Search for CircleCI configs using Docker in GitHub"
- "Get the .circleci/config.yml file from facebook/react"

## Project Structure

```
circleci_bot/
├── agent.py              # Main agent definition
├── config.py             # Configuration settings
├── instructions.py       # Agent instructions/prompts
├── run.py                # Interactive runner script
├── requirements.txt      # Python dependencies
├── tools/                # Agent tools
│   ├── create_corpus.py  # Create RAG corpus
│   ├── list_corpora.py   # List available corpora
│   ├── rag_query.py      # Query RAG corpus
│   ├── github_mcp.py     # GitHub MCP client tools
│   └── utils.py          # Utility functions
└── README.md             # This file
```

## Tools

The agent has access to the following tools:

### RAG Tools
- `create_corpus` - Create a new Vertex AI RAG corpus
- `list_corpora` - List all available RAG corpora
- `rag_query` - Query a RAG corpus for relevant CircleCI documentation

### GitHub MCP Tools
- `github_search_code` - Search for code in GitHub repositories
- `github_get_file_contents` - Get contents of a file from a GitHub repository
- `github_create_issue` - Create a new issue in a GitHub repository
- `github_list_pull_requests` - List pull requests in a repository
- `github_create_pull_request` - Create a new pull request
- `github_get_repository_info` - Get information about a repository
- `github_list_commits` - List commits in a repository

## RAG (Retrieval-Augmented Generation)

The agent uses RAG to enhance config generation with up-to-date CircleCI documentation:

- **Simple requests** (e.g., "Node.js with npm tests"): Generated immediately without RAG
- **Complex requests**: Agent uses `rag_query` to find:
  - Latest orb versions
  - Deprecated feature alternatives
  - Best practices for advanced features
  - Project-specific documentation (if available in corpus)

### Setting Up RAG

1. **Create a corpus** (optional, for project-specific docs):
   - The agent can create corpora via the `create_corpus` tool
   - Or use Vertex AI console to create corpora with documentation

2. **Query the corpus**:
   - The agent automatically uses `rag_query` when needed
   - Or you can explicitly ask about specific features

## Notes

- The agent uses Gemini 2.5 Pro model
- RAG functionality requires Vertex AI setup
- Make sure your GCP project has Vertex AI API enabled
- RAG is optional - the agent works without it, but RAG enhances accuracy for complex queries
- GitHub integration requires Node.js and npm for the MCP server
- GitHub Personal Access Token is optional but recommended for higher rate limits and private repo access

## GitHub MCP Integration

The agent integrates with GitHub through the Model Context Protocol (MCP), allowing it to:

1. **Search Code**: Find CircleCI configs or examples across GitHub repositories
2. **Read Files**: Fetch existing CircleCI configs from any public repository
3. **Repository Analysis**: Get information about repositories to better understand project structure
4. **Create Issues/PRs**: Automatically create issues or pull requests with generated configs

### Setting up GitHub Integration

1. Create a GitHub Personal Access Token:
   - Go to GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
   - Generate a new token with `repo` and `read:org` scopes
   - Copy the token

2. Add to your `.env` file:
   ```bash
   GITHUB_TOKEN=your_github_personal_access_token
   ```

3. The agent will automatically use the GitHub MCP server via `npx @modelcontextprotocol/server-github`

### Example GitHub Commands

- "Get the CircleCI config from facebook/react"
- "Search for Python CircleCI configs in repositories"
- "Show me the repository info for owner/repo"
- "List recent commits in owner/repo"


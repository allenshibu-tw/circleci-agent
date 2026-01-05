# CircleCI Config Generator Agent

A specialized DevOps AI Agent that generates high-quality, valid `.circleci/config.yml` files based on user requirements. Built with Google's Agent Development Kit (ADK) and powered by Gemini 2.5 Pro.

## Features

- 🤖 AI-powered CircleCI config generation
- 📚 RAG-enabled with access to CircleCI documentation
- 🛠️ Tools for managing Vertex AI RAG corpora
- 🎯 Generates version 2.1 YAML configs with best practices

## Prerequisites

1. **Python 3.8+**
2. **Google Cloud Project** with Vertex AI enabled (for RAG functionality)
3. **Environment Variables**:
   - `GOOGLE_GENAI_API_KEY` - Your Google Generative AI API key (or `GEMINI_API_KEY` or `GOOGLE_API_KEY`)
   - `GOOGLE_CLOUD_PROJECT` - Your GCP project ID (for RAG)
   - `GOOGLE_CLOUD_LOCATION` - Your GCP location (e.g., `us-central1`, for RAG)

## Installation

1. Install dependencies:
```bash
pip3 install google-adk python-dotenv vertexai
```

2. Create a `.env` file in the project root:
```bash
GOOGLE_GENAI_API_KEY=your_api_key_here
GOOGLE_CLOUD_PROJECT=your_project_id
GOOGLE_CLOUD_LOCATION=us-central1
```

3. Authenticate with Google Cloud (for RAG functionality):
```bash
gcloud auth application-default login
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
from circleci_agent import root_agent

# Start a chat session
chat = root_agent.start_chat()

# Send a message
response = chat.send_message("Generate a CircleCI config for a Node.js app with tests and AWS deployment")
print(response.text)
```

### Option 3: ADK CLI (if available)

If you have the ADK CLI installed:

```bash
adk run circleci_agent
```

## Example Usage

Once running, you can ask questions like:

- "Generate a CircleCI config for a Python Django app with PostgreSQL tests"
- "Create a config for a Node.js app that deploys to AWS S3"
- "I need a config for a React app with Jest tests and Docker builds"

## Project Structure

```
circleci_agent/
├── agent.py              # Main agent definition
├── config.py             # Configuration settings
├── instructions.py       # Agent instructions/prompts
├── run.py                # Interactive runner script
├── tools/                # Agent tools
│   ├── create_corpus.py  # Create RAG corpus
│   ├── list_corpora.py   # List available corpora
│   ├── rag_query.py      # Query RAG corpus
│   └── utils.py          # Utility functions
└── README.md             # This file
```

## Tools

The agent has access to the following tools:

- `create_corpus` - Create a new Vertex AI RAG corpus
- `list_corpora` - List all available RAG corpora
- `rag_query` - Query a RAG corpus for relevant CircleCI documentation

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


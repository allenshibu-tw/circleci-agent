# Architecture Overview - GitHub MCP Integration

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface                          │
│                         (run.py CLI)                            │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      CircleCI Agent                             │
│                      (agent.py)                                 │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │               Gemini 2.5 Pro Model                       │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
         ▼               ▼               ▼
┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│  RAG Tools  │  │GitHub Tools │  │Other Tools  │
│             │  │  (NEW!)     │  │             │
├─────────────┤  ├─────────────┤  ├─────────────┤
│ create_     │  │ search_code │  │ ...         │
│  corpus     │  │ get_file    │  │             │
│ list_       │  │ get_repo    │  │             │
│  corpora    │  │ list_prs    │  │             │
│ rag_query   │  │ create_pr   │  │             │
│             │  │ create_issue│  │             │
│             │  │ list_commits│  │             │
└──────┬──────┘  └──────┬──────┘  └─────────────┘
       │                │
       ▼                ▼
┌─────────────┐  ┌─────────────────────────────┐
│ Vertex AI   │  │      MCP Protocol          │
│ RAG Service │  │  (_call_github_mcp)        │
└─────────────┘  └──────┬──────────────────────┘
                        │
                        ▼
                 ┌─────────────────────────────┐
                 │   MCP Client Session        │
                 │   (Python mcp library)      │
                 └──────┬──────────────────────┘
                        │
                        ▼
                 ┌─────────────────────────────┐
                 │   GitHub MCP Server         │
                 │   (npx @modelcontext        │
                 │    protocol/server-github)  │
                 └──────┬──────────────────────┘
                        │
                        ▼
                 ┌─────────────────────────────┐
                 │      GitHub REST API        │
                 │   (api.github.com)          │
                 └─────────────────────────────┘
```

## Component Details

### 1. User Interface Layer
- **File**: `run.py`
- **Purpose**: Interactive CLI for user queries
- **Features**: 
  - Chat-based interaction
  - Auto-save configs
  - Response formatting

### 2. Agent Layer
- **File**: `agent.py`
- **Purpose**: Core AI agent with Gemini 2.5 Pro
- **Components**:
  - Model: `Gemini(model="gemini-2.5-pro")`
  - Instructions: Defined in `instructions.py`
  - Tools: 11 tools (3 RAG + 7 GitHub + others)

### 3. Tool Layer

#### RAG Tools (`tools/rag_*.py`)
- Connect to Google Vertex AI
- Manage documentation corpora
- Query for CircleCI best practices

#### GitHub Tools (`tools/github_mcp.py`)
- **7 async functions** decorated with `@function_tool`
- Each function calls `_call_github_mcp()` internally
- Return JSON-formatted results

#### Tool Functions:
```python
@function_tool
async def github_search_code(query, repo, max_results) -> str:
    params = {...}
    result = await _call_github_mcp("search_code", params)
    return json.dumps(result)
```

### 4. MCP Integration Layer

#### `_call_github_mcp()` Function
```python
async def _call_github_mcp(operation, params):
    # 1. Import MCP libraries
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    
    # 2. Configure server
    server_params = StdioServerParameters(
        command="npx",
        args=["-y", "@modelcontextprotocol/server-github"],
        env={...GITHUB_TOKEN...}
    )
    
    # 3. Create client session
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # 4. Initialize session
            await session.initialize()
            
            # 5. Call tool on server
            result = await session.call_tool(operation, params)
            
            return result
```

### 5. External Services

#### GitHub MCP Server
- **Runtime**: Node.js via npx
- **Package**: `@modelcontextprotocol/server-github`
- **Installation**: Automatic (npx downloads on first use)
- **Authentication**: Via `GITHUB_TOKEN` environment variable

#### GitHub API
- **Endpoint**: `https://api.github.com`
- **Authentication**: Personal Access Token
- **Rate Limits**: 
  - Unauthenticated: 60 requests/hour
  - Authenticated: 5000 requests/hour

## Data Flow

### Example: Reading a File from GitHub

```
User Query: "Get the CircleCI config from facebook/react"
    │
    ▼
Agent processes query with Gemini
    │
    ▼
Agent decides to use github_get_file_contents tool
    │
    ▼
github_get_file_contents(
    owner="facebook",
    repo="react",
    path=".circleci/config.yml"
)
    │
    ▼
_call_github_mcp("get_file_contents", {...})
    │
    ▼
Launch npx @modelcontextprotocol/server-github
    │
    ▼
MCP Server → GitHub API → GET /repos/facebook/react/contents/.circleci/config.yml
    │
    ▼
GitHub API returns file content (base64)
    │
    ▼
MCP Server decodes and formats
    │
    ▼
MCP Client receives result
    │
    ▼
_call_github_mcp returns JSON
    │
    ▼
github_get_file_contents returns formatted string
    │
    ▼
Agent receives file content
    │
    ▼
Agent generates response with file content
    │
    ▼
User sees the CircleCI config
```

## File Organization

```
circleci_bot/
├── agent.py                    # Agent definition + tool registration
├── run.py                      # CLI interface
├── config.py                   # Configuration (inc. GITHUB_TOKEN)
├── instructions.py             # Agent instructions
├── requirements.txt            # Python dependencies
├── tools/
│   ├── __init__.py            # Tool exports
│   ├── github_mcp.py          # ⭐ GitHub MCP tools (NEW)
│   ├── create_corpus.py       # RAG tools
│   ├── list_corpora.py        # RAG tools
│   ├── rag_query.py           # RAG tools
│   └── utils.py               # Utilities
├── examples/
│   └── github_mcp_example.py  # Usage examples
├── test_github_mcp.py         # Integration test
├── README.md                  # Main documentation
├── GITHUB_MCP_SETUP.md        # Setup guide
├── QUICKSTART.md              # Quick start
└── CHANGES.md                 # Change log
```

## Technology Stack

### Backend
- **Language**: Python 3.8+
- **AI Model**: Google Gemini 2.5 Pro
- **Framework**: Google ADK (Agent Development Kit)
- **Protocol**: MCP (Model Context Protocol)

### Dependencies
```
google-adk       # Agent framework
vertexai         # Google Vertex AI (RAG)
python-dotenv    # Environment config
mcp              # MCP client library
```

### External Services
- **Google Generative AI**: Gemini model hosting
- **Google Vertex AI**: RAG corpus management
- **GitHub API**: Repository access
- **Node.js/npm**: MCP server runtime

## Security Architecture

### Authentication Flow
```
.env file
    │
    ├─→ GOOGLE_GENAI_API_KEY ──→ Gemini API
    │
    ├─→ GOOGLE_CLOUD_PROJECT ──→ Vertex AI
    │
    └─→ GITHUB_TOKEN ──→ Environment ──→ npx process ──→ GitHub API
```

### Security Features
1. **No Hardcoded Credentials**: All sensitive data in `.env`
2. **Environment Variable Isolation**: Each service has its own token
3. **Process Isolation**: MCP server runs in separate npx process
4. **Minimal Scopes**: GitHub token only needs `repo` and `read:org`
5. **Token Protection**: `.env` in `.gitignore`

## Scalability Considerations

### Current Limits
- **GitHub API**: 5000 requests/hour (authenticated)
- **Gemini API**: As per your quota
- **MCP Connections**: One per tool call (auto-managed)
- **Concurrent Requests**: Limited by Python async

### Optimization Strategies
1. **Caching**: Results could be cached
2. **Batch Requests**: Multiple files in one API call
3. **Connection Pooling**: Reuse MCP sessions
4. **Rate Limiting**: Implement exponential backoff

## Error Handling

### Error Propagation
```
GitHub API Error
    │
    ▼
MCP Server catches & formats
    │
    ▼
MCP Client receives error
    │
    ▼
_call_github_mcp returns {success: false, error: "..."}
    │
    ▼
Tool function returns error JSON
    │
    ▼
Agent sees error and responds to user
    │
    ▼
User sees friendly error message
```

### Error Types Handled
- **Import Errors**: Missing `mcp` library
- **Connection Errors**: MCP server failed to start
- **API Errors**: GitHub rate limits, 404s, auth failures
- **Network Errors**: Timeouts, connection refused
- **Parse Errors**: Invalid JSON responses

## Future Architecture Enhancements

### Phase 2 Ideas
1. **Persistent MCP Sessions**: Keep server running between calls
2. **Tool Chaining**: Combine multiple GitHub operations
3. **Webhook Integration**: Real-time GitHub event handling
4. **GraphQL Support**: More efficient GitHub queries
5. **Multi-Repository Analysis**: Compare configs across repos

### Phase 3 Ideas
1. **Custom MCP Servers**: Build specialized tools
2. **Plugin System**: Load tools dynamically
3. **Distributed Processing**: Multiple agent instances
4. **Real-time Collaboration**: Multi-user sessions

---

**Architecture designed for extensibility and maintainability! 🏗️**


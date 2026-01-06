# Quick Start Guide - GitHub MCP Integration

Get the CircleCI Config Generator Agent with GitHub MCP integration running in 5 minutes!

## 1. Install Dependencies (2 minutes)

```bash
# Install Python packages
pip3 install -r requirements.txt

# Verify Node.js and npm are installed
node --version  # Should be v16+
npm --version   # Should be v7+
```

If Node.js is not installed:
- **macOS**: `brew install node`
- **Ubuntu/Debian**: `sudo apt install nodejs npm`
- **Windows**: Download from https://nodejs.org/

## 2. Configure Environment (1 minute)

Create a `.env` file in the project root:

```bash
# Required
GOOGLE_GENAI_API_KEY=your_google_api_key_here
GOOGLE_CLOUD_PROJECT=your_gcp_project_id
GOOGLE_CLOUD_LOCATION=us-central1

# Optional (recommended for GitHub features)
GITHUB_TOKEN=your_github_token_here
```

### Get a GitHub Token (Optional but Recommended)

1. Visit: https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Select scopes: `repo` and `read:org`
4. Copy token and add to `.env`

## 3. Test the Setup (1 minute)

```bash
python3 test_github_mcp.py
```

You should see:
```
✅ ALL CHECKS PASSED!

Your GitHub MCP integration is ready to use.
Run 'python3 run.py' to start the agent.
```

## 4. Run the Agent (1 minute)

```bash
python3 run.py
```

### Try These Commands

1. **Generate a simple config:**
   ```
   Generate a CircleCI config for a Node.js app with npm test
   ```

2. **Search GitHub for examples:**
   ```
   Search for Python CircleCI configs with Docker
   ```

3. **Read a config from GitHub:**
   ```
   Get the CircleCI config from circleci/circleci-docs
   ```

4. **Analyze a repository:**
   ```
   Get info about the facebook/react repository
   ```

## 5. Explore Examples (Optional)

```bash
python3 examples/github_mcp_example.py
```

## Troubleshooting

### ❌ "MCP client library not installed"
```bash
pip3 install mcp
```

### ❌ "npx command not found"
Install Node.js (see step 1)

### ❌ "GitHub API rate limit exceeded"
Add a `GITHUB_TOKEN` to your `.env` file

### ❌ Environment variables not found
Make sure your `.env` file is in the project root directory

## What's Next?

- 📖 Read `GITHUB_MCP_SETUP.md` for detailed documentation
- 🔍 Explore `examples/github_mcp_example.py` for code examples
- 📝 Check `README.md` for full feature list
- 📋 Review `CHANGES.md` to see what was added

## Available GitHub Commands

The agent can now:
- ✅ Search for code in GitHub repositories
- ✅ Read files from any public repository
- ✅ Get repository information
- ✅ List commits and pull requests
- ✅ Create issues and pull requests
- ✅ Analyze repository structure

## Example Workflows

### Workflow 1: Learn from Existing Configs
```
You: Search for CircleCI configs using Docker Compose
Agent: [Searches GitHub and shows examples]
You: Show me the config from the most popular result
Agent: [Fetches and displays the config]
You: Generate a similar config for my Python Flask app
Agent: [Generates config based on the example]
```

### Workflow 2: Analyze a Repository
```
You: Get repository info for facebook/react
Agent: [Shows repo details]
You: What's their CircleCI setup?
Agent: [Reads their .circleci/config.yml]
You: Generate a config for my React app based on this
Agent: [Creates customized config]
```

### Workflow 3: Simple Generation (No GitHub)
```
You: Generate a CircleCI config for Python with pytest
Agent: [Generates config immediately]
```

## Support

- 🐛 Issues? Check `GITHUB_MCP_SETUP.md` troubleshooting section
- 🔍 Not working? Run `python3 test_github_mcp.py` to diagnose
- 📚 Need help? Read the full documentation in `README.md`

---

**You're all set! Start building better CI/CD configs with AI and GitHub integration! 🚀**


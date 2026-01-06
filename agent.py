import os
from dotenv import load_dotenv

from google.adk.agents.llm_agent import Agent
from google.adk.models import Gemini

from .tools.create_corpus import create_corpus
from .tools.list_corpora import list_corpora
from .tools.rag_query import rag_query
from .tools.github_mcp import (
    github_search_code,
    github_get_file_contents,
    github_create_issue,
    github_list_pull_requests,
    github_create_pull_request,
    github_get_repository_info,
    github_list_commits,
    github_create_branch,
    github_create_or_update_file,
    github_preview_circleci_push,
    github_push_circleci_config,
)

from .instructions import circleci_config_generator_instruction

load_dotenv()

api_key = os.getenv('GOOGLE_GENAI_API_KEY') or os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY')
# Ensure API key is in the environment for google.genai.Client
# The Client checks for GEMINI_API_KEY or GOOGLE_API_KEY, not GOOGLE_GENAI_API_KEY
if api_key:
    # Set both for compatibility
    os.environ['GOOGLE_GENAI_API_KEY'] = api_key
    os.environ['GEMINI_API_KEY'] = api_key  # This is what google.genai.Client checks
else:
    raise ValueError("API key not found. Please set GOOGLE_GENAI_API_KEY, GEMINI_API_KEY, or GOOGLE_API_KEY in your .env file.")

# Create Gemini model instance - this ensures the API key is available when Client is created
model = Gemini(model="gemini-2.5-pro")

root_agent = Agent(
    name="circleci_config_generator",
    model=model,
    description="A specialized DevOps AI Agent that generates high-quality, valid `.circleci/config.yml` files based on user requirements.",
    tools=[
        create_corpus,
        list_corpora,
        rag_query,
        github_search_code,
        github_get_file_contents,
        github_create_issue,
        github_list_pull_requests,
        github_create_pull_request,
        github_get_repository_info,
        github_list_commits,
        github_create_branch,
        github_create_or_update_file,
        github_preview_circleci_push,
        github_push_circleci_config,
    ],
    instruction=circleci_config_generator_instruction,
)
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Vertex AI if project and location are available
# This is needed for RAG tools to work
project_id = os.environ.get("GOOGLE_CLOUD_PROJECT")
location = os.environ.get("GOOGLE_CLOUD_LOCATION")

if project_id and location:
    try:
        import vertexai
        vertexai.init(project=project_id, location=location)
    except Exception as e:
        # If initialization fails, log but don't fail the import
        # The agent can still work without RAG functionality
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"Vertex AI initialization failed: {e}. RAG tools may not work.")

from . import agent
from .agent import root_agent

__all__ = ['root_agent']

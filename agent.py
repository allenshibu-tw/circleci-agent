import os
from dotenv import load_dotenv

from google.adk.agents.llm_agent import Agent

from .tools.create_corpus import create_corpus
from .tools.list_corpora import list_corpora

from .instructions import circleci_config_generator_instruction

load_dotenv()

api_key = os.getenv('GOOGLE_GENAI_API_KEY')

root_agent = Agent(
    name="circleci_config_generator",
    model="gemini-2.5-pro",
    description="A specialized DevOps AI Agent that generates high-quality, valid `.circleci/config.yml` files based on user requirements.",
    tools=[
        create_corpus,
        list_corpora,
    ],
    instruction=circleci_config_generator_instruction,
)
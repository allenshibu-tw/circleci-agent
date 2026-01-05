"""
Tool for querying a Vertex AI RAG corpus to retrieve relevant documents.
"""

import logging
from typing import Optional

from google.adk.tools.tool_context import ToolContext
from vertexai import rag

from ..config import (
    DEFAULT_TOP_K,
    DEFAULT_DISTANCE_THRESHOLD,
)
from .utils import get_corpus_resource_name

logger = logging.getLogger(__name__)


def rag_query(
    query: str,
    corpus_name: Optional[str] = None,
    top_k: Optional[int] = None,
    tool_context: Optional[ToolContext] = None,
) -> dict:
    """
    Query a Vertex AI RAG corpus to retrieve relevant documents.

    Args:
        query (str): The search query to find relevant documents
        corpus_name (str, optional): The name of the corpus to query. 
            If not provided, uses the current corpus from tool context.
        top_k (int, optional): Number of results to return. Defaults to config value.
        tool_context (ToolContext, optional): The tool context for state management

    Returns:
        dict: Query results containing:
            - status: "success" or "error"
            - message: Status message
            - results: List of retrieved contexts with text and metadata
            - query: The original query
    """
    try:
        # Determine which corpus to use
        if corpus_name:
            corpus_resource_name = get_corpus_resource_name(corpus_name)
        elif tool_context and tool_context.state.get("current_corpus"):
            corpus_name = tool_context.state["current_corpus"]
            corpus_resource_name = get_corpus_resource_name(corpus_name)
        else:
            # Try to get the first available corpus
            corpora = rag.list_corpora()
            if not corpora:
                return {
                    "status": "error",
                    "message": "No corpora available. Please create a corpus first.",
                    "results": [],
                    "query": query,
                }
            corpus_resource_name = corpora[0].name
            logger.info(f"No corpus specified, using first available: {corpus_resource_name}")

        # Set defaults
        if top_k is None:
            top_k = DEFAULT_TOP_K

        # Configure retrieval
        retrieval_config = rag.RagRetrievalConfig(
            top_k=top_k,
        )

        # Create RagResource from corpus
        rag_resource = rag.RagResource(rag_corpus=corpus_resource_name)

        # Perform the query
        retrieval_results = rag.retrieval_query(
            text=query,
            rag_resources=[rag_resource],
            rag_retrieval_config=retrieval_config,
        )

        # Process results
        results = []
        if hasattr(retrieval_results, "contexts") and retrieval_results.contexts:
            for context in retrieval_results.contexts:
                result = {
                    "text": context.text if hasattr(context, "text") else str(context),
                }
                # Add metadata if available
                if hasattr(context, "source_uri"):
                    result["source_uri"] = context.source_uri
                if hasattr(context, "distance"):
                    result["distance"] = context.distance
                results.append(result)

        return {
            "status": "success",
            "message": f"Retrieved {len(results)} results from corpus",
            "results": results,
            "query": query,
            "corpus": corpus_resource_name,
        }

    except Exception as e:
        logger.error(f"Error querying RAG corpus: {str(e)}")
        return {
            "status": "error",
            "message": f"Error querying corpus: {str(e)}",
            "results": [],
            "query": query,
        }


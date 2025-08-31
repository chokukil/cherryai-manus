import json
import logging
from typing import Annotated
from langchain_core.tools import tool
from duckduckgo_search import DDGS
from src.config import DDGS_MAX_RESULTS
from .decorators import create_logged_tool, log_io

logger = logging.getLogger(__name__)

def handle_ddgs_search(query):
    '''
    Use this tool to search the internet for real-time information, current events, or specific data. 
    Provides relevant search results from DuckDuckGo search engine.
    '''
    try:
        # Initialize DuckDuckGo search
        ddgs = DDGS()
        
        # Perform search
        results = list(ddgs.text(
            keywords=query,
            max_results=DDGS_MAX_RESULTS,
            safesearch='moderate'
        ))
        
        # Format results to match the previous Tavily format
        formatted_results = []
        for result in results:
            formatted_results.append({
                'title': result.get('title', ''),
                'url': result.get('href', ''),
                'content': result.get('body', '')
            })
        
        # Format output
        output = f"\n\n# Relative Search Results\n\n{json.dumps(formatted_results, ensure_ascii=False, indent=2)}"
        
        # Print for debugging
        print(f'Search Results: \n\n {formatted_results}')
        
        return output
        
    except Exception as e:
        logger.error(f"Error performing DuckDuckGo search: {e}")
        return f"Error performing search: {str(e)}"

# For backward compatibility - keep the same function name
def handle_tavily_tool(query):
    '''
    Backward compatibility wrapper - redirects to DuckDuckGo search
    '''
    return handle_ddgs_search(query)

# Create @tool decorated version for LangGraph
@tool
@log_io
def tavily_tool(query: Annotated[str, "The search query to find real-time information"]):
    """
    Use this tool to search the internet for real-time information, current events, or specific data.
    Provides relevant search results from DuckDuckGo search engine.
    """
    return handle_ddgs_search(query)

# Export both names for compatibility
__all__ = ['handle_ddgs_search', 'handle_tavily_tool', 'tavily_tool']
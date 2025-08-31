# This file is kept for backward compatibility
# All search functionality now uses DuckDuckGo Search

from src.tools.search import handle_ddgs_search, handle_tavily_tool

# Export for compatibility
__all__ = ['handle_ddgs_search', 'handle_tavily_tool']

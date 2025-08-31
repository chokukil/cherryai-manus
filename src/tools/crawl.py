import logging
from typing import Annotated

from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from .decorators import log_io

from src.crawler import Crawler

logger = logging.getLogger(__name__)


@tool
@log_io
def crawl_tool(
    url: Annotated[str, "The url to crawl."],
) -> str:
    """Use this to crawl a url and get a readable content in markdown format."""
    try:
        crawler = Crawler()
        article = crawler.crawl(url)
        # Get the message content
        content = article.to_message()[-1]["text"]
        return content
    except BaseException as e:
        error_msg = f"Failed to crawl. Error: {repr(e)}"
        logger.error(error_msg)
        return error_msg
    
#def handle_crawl_tool(input_data: Dict[str, Any]) -> str:
def handle_crawl_tool(input_data) -> str:
    """Handler for crawl_tool invocations - backward compatibility
    
    Args:
        input_data: Dictionary containing the 'url' parameter or string URL
        
    Returns:
        String containing the crawled content in markdown format
    """
    # Handle different input formats
    if isinstance(input_data, dict):
        url = input_data.get('url', input_data)
    else:
        url = input_data
        
    logger.info(f"Crawling URL: {url}")
    
    # Use the @tool decorated version
    return crawl_tool.invoke({"url": url})

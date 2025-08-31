import logging
import trafilatura
from typing import Optional

logger = logging.getLogger(__name__)


class JinaClient:
    """
    Replacement for Jina Reader API using Trafilatura for free web content extraction.
    Maintains the same interface for backward compatibility.
    """
    
    def crawl(self, url: str, return_format: str = "html") -> str:
        """
        Crawl a URL and return its content in the specified format.
        
        Args:
            url: The URL to crawl
            return_format: The format to return ('html' or 'markdown')
            
        Returns:
            The extracted content as a string
        """
        try:
            # Fetch the content from the URL
            downloaded = trafilatura.fetch_url(url)
            
            if not downloaded:
                logger.warning(f"Failed to fetch content from URL: {url}")
                return ""
            
            if return_format == "html":
                # Return the raw HTML
                return downloaded
            else:
                # Extract clean text/markdown from HTML
                # Trafilatura can output in various formats
                extracted = trafilatura.extract(
                    downloaded,
                    output_format='markdown' if return_format == 'markdown' else 'txt',
                    include_links=True,
                    include_images=True,
                    include_tables=True,
                    deduplicate=True,
                    target_language='en'
                )
                
                if extracted:
                    return extracted
                else:
                    logger.warning(f"Failed to extract content from HTML for URL: {url}")
                    # Fallback to basic extraction
                    extracted = trafilatura.extract(downloaded)
                    return extracted if extracted else ""
                    
        except Exception as e:
            logger.error(f"Error crawling URL {url}: {e}")
            return ""
    
    def extract_text(self, html_content: str, output_format: str = 'txt') -> Optional[str]:
        """
        Extract text from HTML content.
        
        Args:
            html_content: The HTML content to extract from
            output_format: The output format ('txt', 'markdown', 'xml')
            
        Returns:
            Extracted text or None if extraction fails
        """
        try:
            extracted = trafilatura.extract(
                html_content,
                output_format=output_format,
                include_links=True,
                include_images=True,
                include_tables=True,
                deduplicate=True
            )
            return extracted
        except Exception as e:
            logger.error(f"Error extracting text from HTML: {e}")
            return None


# For backward compatibility - create an instance
jina_client = JinaClient()
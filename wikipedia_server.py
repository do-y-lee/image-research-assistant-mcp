import wikipedia
from mcp.server.fastmcp import FastMCP
from typing import List, Dict, Any
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/wikipedia_server.log')
    ]
)
logger = logging.getLogger("WikipediaSearch")

# Initialize the FastMCP server
mcp = FastMCP("WikipediaSearch")


@mcp.tool()
def fetch_wikipedia_info(query: str, num_articles: int = 1) -> List[Dict[str, Any]]:
    """
    Searches Wikipedia for a given query and returns the title, URL, and a brief
    summary for the top matching articles.

    Args:
        query: The search term or topic to look up (e.g., "Eiffel Tower").
        num_articles: The number of top articles to return. Defaults to 1.

    Returns:
        A list of dictionaries, where each dictionary contains the 'title',
        'summary', and 'url' of an article. Returns a list with an error
        dictionary if something goes wrong.
    """
    try:
        # Validate input parameters
        if not query or not query.strip():
            return [{"error": "Query cannot be empty"}]

        if num_articles <= 0:
            num_articles = 1

        # Limit the number of articles to prevent excessive API calls
        num_articles = min(num_articles, 5)

        logger.info(
            f"Searching Wikipedia for: '{query}' (max {num_articles} articles)")

        # Get a list of potential page titles from the search
        search_results = wikipedia.search(query, results=num_articles)
        if not search_results:
            logger.warning(
                f"No Wikipedia articles found for query: '{query}'")
            return [{"error": f"No Wikipedia articles found for the query: '{query}'"}]

        articles_info = []
        for title in search_results:
            try:
                # Retrieve the page object for each title
                page = wikipedia.page(title, auto_suggest=False)

                # Clean up the summary - get first paragraph and limit length
                summary = page.summary.split('\n')[0]
                if len(summary) > 500:
                    summary = summary[:500] + "..."

                articles_info.append({
                    "title": page.title,
                    "summary": summary,
                    "url": page.url
                })

                logger.info(f"Successfully retrieved article: {page.title}")

            except wikipedia.DisambiguationError as e:
                logger.warning(f"Disambiguation error for '{title}': {e}")
                continue
            except wikipedia.PageError as e:
                logger.warning(f"Page error for '{title}': {e}")
                continue
            except Exception as e:
                logger.error(f"Unexpected error processing '{title}': {e}")
                continue

        if not articles_info:
            logger.error(
                f"Could not load any page details for query: '{query}'")
            return [{"error": f"Could not load page details for query: '{query}'"}]

        logger.info(
            f"Successfully retrieved {len(articles_info)} articles for query: '{query}'")
        return articles_info

    except Exception as e:
        logger.error(f"Unexpected error in fetch_wikipedia_info: {e}")
        return [{"error": f"An unexpected error occurred: {str(e)}"}]


# Run the MCP server
if __name__ == "__main__":
    logger.info("Starting Wikipedia Search Server")
    logger.info("Setting MCP logging level to WARNING")
    logging.getLogger("mcp").setLevel(logging.WARNING)

    try:
        logger.info("Running MCP server with stdio transport")
        mcp.run(transport="stdio")
    except Exception as e:
        logger.error(f"Error running MCP server: {e}", exc_info=True)
        raise

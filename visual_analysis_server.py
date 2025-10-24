import base64
import mimetypes
import os
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from anthropic import Anthropic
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
        logging.FileHandler('logs/visual_analysis_server.log')
    ]
)
logger = logging.getLogger("VisualAnalysisServer")

# Initialize the FastMCP server
mcp = FastMCP("VisualAnalysisServer")


@mcp.tool()
def get_image_description(base64_image_string: str, mime_type: str) -> str:
    """
    Performs a deep analysis of a Base64 encoded image and returns a detailed,
    descriptive paragraph about its content. If the image is of a known landmark,
    it will be specifically identified. This description is intended to be used
    as a high-quality search query for a research tool.

    Args:
        base64_image_string: The image file encoded as a Base64 string.
        mime_type: The MIME type of the image (e.g., "image/jpeg", "image/png").

    Returns:
        A single string containing a detailed description of the image.
        Returns an error message if analysis fails.
    """
    logger.info(f"Starting image analysis for MIME type: {mime_type}")
    logger.info(f"Base64 string length: {len(base64_image_string)} characters")

    try:
        # Initialize Claude client
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            logger.error(
                "ANTHROPIC_API_KEY not found in environment variables")
            return "Error: Anthropic API key not configured"

        logger.info("Initializing Claude client")
        client = Anthropic(api_key=api_key)

        # Decode the base64 image to verify it's valid
        try:
            image_bytes = base64.b64decode(base64_image_string)
            logger.info(
                f"Successfully decoded base64 image. Size: {len(image_bytes)} bytes")
        except Exception as decode_error:
            logger.error(f"Failed to decode base64 image: {decode_error}")
            return f"Error: Invalid base64 image data - {decode_error}"

        claude_model = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514")
        logger.info(f"Sending request to {claude_model} for image analysis")

        # Create the message with image
        message = client.messages.create(
            model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514"),
            max_tokens=1000,
            temperature=0,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": mime_type,
                                "data": base64_image_string
                            }
                        },
                        {
                            "type": "text",
                            "text": (
                                "Analyze this image in detail. Provide a concise, one-paragraph description. "
                                "If it is a famous landmark, work of art, or specific location, identify it by name. "
                                "Focus on the most important and defining elements in the image that would be useful for a web search. "
                                "For example, instead of 'a building', say 'the Eiffel Tower in Paris'. "
                                "Do not add any conversational filler; return only the description."
                            )
                        }
                    ]
                }
            ]
        )

        # Extract and return the description
        description = message.content[0].text.strip()
        logger.info(
            f"Successfully received image description. Length: {len(description)} characters")
        logger.debug(f"Image description: {description}")
        return description

    except Exception as e:
        logger.error(f"Error analyzing image: {e}", exc_info=True)
        return f"Error analyzing image: {e}"


@mcp.tool()
def analyze_preprocessed_image(base64_image_string: str = None, mime_type: str = None) -> str:
    """
    Analyzes a pre-processed base64 encoded image and returns a detailed description.
    This tool is designed to work with images that have already been loaded and encoded.
    If no parameters are provided, it will try to get the image data from the context.

    Args:
        base64_image_string: The image file encoded as a Base64 string (optional).
        mime_type: The MIME type of the image (optional).

    Returns:
        A single string containing a detailed description of the image.
        Returns an error message if analysis fails.
    """
    logger.info(
        f"Starting preprocessed image analysis for MIME type: {mime_type}")
    logger.info(
        f"Base64 string length: {len(base64_image_string) if base64_image_string else 'None'} characters")

    try:
        # If no parameters provided, try to get from context (this won't work in MCP, but shows intent)
        if not base64_image_string or not mime_type:
            logger.warning(
                "Image data not provided to analyze_preprocessed_image")
            return "Error: Image data not provided. Please ensure the image is properly loaded and encoded."

        # Initialize Claude client
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            logger.error(
                "ANTHROPIC_API_KEY not found in environment variables")
            return "Error: Anthropic API key not configured"

        logger.info("Initializing Claude client for preprocessed image")
        client = Anthropic(api_key=api_key)

        # Decode the base64 image to verify it's valid
        try:
            image_bytes = base64.b64decode(base64_image_string)
            logger.info(
                f"Successfully decoded preprocessed base64 image. Size: {len(image_bytes)} bytes")
        except Exception as decode_error:
            logger.error(
                f"Failed to decode preprocessed base64 image: {decode_error}")
            return f"Error: Invalid base64 image data - {decode_error}"

        claude_model = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514")
        logger.info(
            f"Sending request to {claude_model} for preprocessed image analysis")

        # Create the message with image
        message = client.messages.create(
            model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514"),
            max_tokens=1000,
            temperature=0,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": mime_type,
                                "data": base64_image_string
                            }
                        },
                        {
                            "type": "text",
                            "text": (
                                "Analyze this image in detail. Provide a concise, one-paragraph description. "
                                "If it is a famous landmark, work of art, or specific location, identify it by name. "
                                "Focus on the most important and defining elements in the image that would be useful for a web search. "
                                "For example, instead of 'a building', say 'the Eiffel Tower in Paris'. "
                                "Do not add any conversational filler; return only the description."
                            )
                        }
                    ]
                }
            ]
        )

        # Extract and return the description
        description = message.content[0].text.strip()
        logger.info(
            f"Successfully received preprocessed image description. Length: {len(description)} characters")
        logger.debug(f"Preprocessed image description: {description}")
        return description

    except Exception as e:
        logger.error(f"Error analyzing preprocessed image: {e}", exc_info=True)
        return f"Error analyzing image: {e}"


@mcp.tool()
def load_image_from_path(file_path: str) -> dict:
    """
    Loads an image from a server-accessible file path, encodes it to Base64,
    and determines its MIME type.

    Args:
        file_path: The absolute path to the image file, which must be
                   accessible by the server running this tool.

    Returns:
        A dictionary containing the 'base64_image_string' and 'mime_type',
        or an 'error' key if loading fails.
    """
    logger.info(f"Loading image from path: {file_path}")

    try:
        image_path = Path(file_path)
        if not image_path.is_file():
            logger.error(f"File not found at path: {file_path}")
            return {"error": f"File not found at path: {file_path}"}

        logger.info(f"File exists, reading image data from: {file_path}")

        # Open the file in binary read mode
        with open(image_path, "rb") as f:
            image_data = f.read()

        logger.info(
            f"Successfully read image data. Size: {len(image_data)} bytes")

        # Encode the binary data to a Base64 string
        base64_string = base64.b64encode(image_data).decode("utf-8")
        logger.info(
            f"Successfully encoded image to base64. Length: {len(base64_string)} characters")

        # Guess the MIME type from the file extension
        mime_type, _ = mimetypes.guess_type(image_path)
        logger.info(f"Detected MIME type: {mime_type}")

        if not mime_type:
            mime_type = "application/octet-stream"  # A generic default
            logger.warning(
                f"Could not determine MIME type, using default: {mime_type}")

        result = {
            "base64_image_string": base64_string,
            "mime_type": mime_type
        }

        logger.info("Successfully loaded and encoded image")
        return result

    except FileNotFoundError:
        logger.error(f"File not found at path: {file_path}")
        return {"error": f"File not found at path: {file_path}"}
    except Exception as e:
        logger.error(
            f"Unexpected error loading image from {file_path}: {e}", exc_info=True)
        return {"error": f"An unexpected error occurred while loading the image: {str(e)}"}


if __name__ == "__main__":
    logger.info("Starting Visual Analysis Server")
    logger.info("Setting MCP logging level to WARNING")
    logging.getLogger("mcp").setLevel(logging.WARNING)

    try:
        logger.info("Running MCP server with stdio transport")
        mcp.run(transport="stdio")
    except Exception as e:
        logger.error(f"Error running MCP server: {e}", exc_info=True)
        raise

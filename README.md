# Image Research Assistant

An intelligent research assistant that combines image analysis with Wikipedia research to provide comprehensive information about uploaded images.

<div align="center">
  <img src="images/hero_image.png" alt="Image Research Assistant" style="max-width: 800px; height: auto;">
</div>

## 🎯 What It Does

The Image Research Assistant uses AI to:

1. **Analyze uploaded images** using Claude's vision capabilities
2. **Identify landmarks, artwork, and objects** in the images
3. **Research topics** using Wikipedia integration
4. **Provide comprehensive answers** combining visual analysis with factual research

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Anthropic API key

### Installation

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd image-research-assistant-mcp
   ```

2. **Install dependencies**

   ```bash
   uv sync
   ```

3. **Set up environment variables**

   ```bash
   cp .env.example .env
   # Edit .env and add your ANTHROPIC_API_KEY
   ```

4. **Run the application**

   ```bash
   uv run python mcp_client.py
   ```

5. **Open your browser**
   - Navigate to `http://localhost:7861`
   - Upload an image and ask questions!

## 🔧 How It Works

### Main Flow

1. **Upload Image** → User uploads an image through the Gradio interface
2. **Image Analysis** → Claude analyzes the image and provides a description
3. **Research Phase** → Wikipedia tools research the identified objects/landmarks
4. **Comprehensive Answer** → AI combines visual analysis with research findings

### Architecture

- **MCP Client** (`mcp_client.py`) - Main Gradio application
- **Visual Analysis Server** (`visual_analysis_server.py`) - Image processing with Claude
- **Wikipedia Server** (`wikipedia_server.py`) - Research integration
- **LangGraph** - Orchestrates the AI workflow

## 🛠️ Features

- **Smart Image Recognition** - Identifies landmarks, artwork, objects
- **Wikipedia Integration** - Automatic research on identified items
- **Conversational Interface** - Natural language interactions
- **Comprehensive Logging** - Detailed logs in `logs/` directory
- **Environment Configuration** - Easy model and API key management

## 📁 Project Structure

```
image-research-assistant-mcp/
├── mcp_client.py              # Main Gradio application
├── visual_analysis_server.py  # Image analysis MCP server
├── wikipedia_server.py        # Wikipedia research MCP server
├── logs/                      # Application logs
├── .env                       # Environment variables
├── pyproject.toml            # Dependencies
└── README.md                  # This file
```

## 🔑 Environment Variables

```bash
# Required
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Optional (defaults provided)
CLAUDE_MODEL=claude-sonnet-4-20250514
```

## 📝 Usage Examples

### Example 1: Landmark Recognition

- **Upload**: Photo of the Eiffel Tower
- **Query**: "What is this building?"
- **Result**: Detailed information about the Eiffel Tower from Wikipedia

### Example 2: Artwork Analysis

- **Upload**: Image of a famous painting
- **Query**: "Tell me about this artwork"
- **Result**: Artist information, historical context, and significance

### Example 3: General Research

- **Upload**: Any image
- **Query**: "What can you tell me about this?"
- **Result**: Comprehensive analysis combining visual and factual information

## 🚀 Development

### Running in Development

```bash
# Activate virtual environment
source .venv/bin/activate

# Run the application
python mcp_client.py
```

### Logs

- **Visual Analysis**: `logs/visual_analysis_server.log`
- **Wikipedia Research**: `logs/wikipedia_server.log`
- **Console Output**: Real-time monitoring

## 🛠️ Technology Stack

- **Python 3.11+** - Core language
- **Gradio** - Web interface
- **Claude Sonnet 4** - AI model for analysis
- **LangGraph** - AI workflow orchestration
- **MCP (Model Context Protocol)** - Server communication
- **Wikipedia API** - Research integration
- **uv** - Package management

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📞 Support

For issues and questions, please open an issue in the repository.

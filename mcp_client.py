import gradio as gr
import asyncio
import os
import base64
import mimetypes
from pathlib import Path
from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import AnyMessage, add_messages
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import tools_condition, ToolNode
from typing import Annotated, List
from typing_extensions import TypedDict

from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

# Import the MultiServerMCPClient
from langchain_mcp_adapters.client import MultiServerMCPClient


# --- Multi-server configuration dictionary ---
# This dictionary defines all the servers the client will connect to
server_configs = {
    "wikipedia": {
        "command": "python",
        "args": ["wikipedia_server.py"],
        "transport": "stdio",
    },
    "vision": {
        "command": "python",
        "args": ["visual_analysis_server.py"],
        "transport": "stdio",
    }
}


# LangGraph state definition
class State(TypedDict):
    messages: Annotated[List[AnyMessage], add_messages]


# --- 'create_graph' now accepts the list of tools directly ---
def create_graph(tools: list):
    # 1. Set up Claude LLM
    llm = ChatAnthropic(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514"),
        temperature=0,
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY")
    )

    # 2. Bind tools to LLM
    llm_with_tools = llm.bind_tools(tools)

    # 3. Create system prompt
    prompt_template = ChatPromptTemplate.from_messages([
        ("system", "You are an expert research assistant powered by Claude. Your purpose is to provide comprehensive answers to user requests. "
         "You have access to a specialized set of tools for researching topics on Wikipedia. "
         "When you receive a message that starts with 'Based on this image analysis:', the image has already been analyzed and you should use the provided description to answer the user's question. "
         "Use the Wikipedia research tools to provide additional information about what was identified in the image."),
        MessagesPlaceholder("messages")
    ])

    # Pipe them together to create the chat LLM
    chat_llm = prompt_template | llm_with_tools

    # Define chat node that will use the chat LLM
    def chat_node(state: State) -> State:
        response = chat_llm.invoke({"messages": state["messages"]})
        return {"messages": [response]}

    # 4. Build the graph
    graph = StateGraph(State)
    graph.add_node("chat_node", chat_node)
    graph.add_node("tool_node", ToolNode(tools=tools))
    graph.add_edge(START, "chat_node")
    graph.add_conditional_edges("chat_node", tools_condition, {
        "tools": "tool_node",
        "__end__": END
    })
    graph.add_edge("tool_node", "chat_node")

    return graph.compile(checkpointer=MemorySaver())


# --- Main function with Gradio UI ---
async def main():
    # Load environment variables from .env file
    load_dotenv()

    # This setup runs only ONCE when the application starts
    client = MultiServerMCPClient(server_configs)
    all_tools = await client.get_tools()
    agent = create_graph(all_tools)

    # --- Gradio UI Implementation ---
    with gr.Blocks(theme=gr.themes.Default(primary_hue="blue")) as demo:
        gr.Markdown("# Image Research Assistant")
        chatbot = gr.Chatbot(label="Conversation", height=500)

        with gr.Row():
            # The gr.Image component will handle the upload
            # Setting type="filepath" is crucial, as it gives our tool a path to work with
            image_box = gr.Image(type="filepath", label="Upload an Image")

            # The textbox is for the user's text query.
            text_box = gr.Textbox(
                label="Ask a question about the image or a general research question.",
                scale=2  # Makes the textbox wider than the image box
            )

        submit_btn = gr.Button("Submit", variant="primary")

        # This function handles the agent's response
        # It now accepts an image_path from the gr.Image component
        async def get_agent_response(user_text, image_path, chat_history):
            # If an image is provided, analyze it directly first
            if image_path:
                try:
                    # Pre-process the image: load and encode it
                    image_path_obj = Path(image_path)
                    if not image_path_obj.is_file():
                        full_message = f"Error: Image file not found at {image_path}"
                        chat_history.append(((image_path,), None))
                        chat_history.append((user_text, None))
                        chat_history.append((None, full_message))
                        return "", chat_history, None

                    # Load the image file
                    with open(image_path, "rb") as f:
                        image_data = f.read()

                    # Encode to base64
                    base64_image = base64.b64encode(image_data).decode()

                    # Get MIME type
                    mime_type, _ = mimetypes.guess_type(image_path)
                    if not mime_type:
                        mime_type = "image/jpeg"  # Default fallback

                    # Analyze the image directly using Claude
                    from anthropic import Anthropic
                    client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

                    message = client.messages.create(
                        model=os.getenv(
                            "CLAUDE_MODEL", "claude-sonnet-4-20250514"),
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
                                            "data": base64_image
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

                    image_description = message.content[0].text.strip()

                    # Now create a message for the agent with the image description
                    full_message = f"Based on this image analysis: '{image_description}'. {user_text}" if user_text else f"Based on this image analysis: '{image_description}'."

                    # Add the user's turn to the chat history
                    chat_history.append(((image_path,), None))
                    chat_history.append((user_text, None))

                except Exception as e:
                    full_message = f"Error processing image: {str(e)}"
                    chat_history.append(((image_path,), None))
                    chat_history.append((user_text, None))
                    chat_history.append((None, full_message))
                    return "", chat_history, None
            else:
                # If no image, just use the text
                full_message = user_text
                chat_history.append((user_text, None))

            # The agent.ainvoke call with the message that includes the image description
            response = await agent.ainvoke(
                {"messages": [("user", full_message)]},
                config={"configurable": {"thread_id": "gradio-session"}}
            )

            # The agent's final response is added to the history
            bot_message = response["messages"][-1].content
            chat_history.append((None, bot_message))

            # Clear textbox, return updated history, clear image box
            return "", chat_history, None

        # Wire up the submit button to the handler function
        submit_btn.click(
            get_agent_response,
            [text_box, image_box, chatbot],
            [text_box, chatbot, image_box]
        )

    # Launch the Gradio web server.
    demo.launch(server_name="0.0.0.0")

if __name__ == "__main__":
    asyncio.run(main())

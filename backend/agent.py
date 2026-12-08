"""Create Gemini client agent, to call Gemini model 3.6 flash, and then to answer user question which we received in the fastapi, and return it streaming response to the frontend."""

import os
import time
import logging
from google import genai
from google.genai import types
from dotenv import load_dotenv
from prompts import ORCHESTRATOR_SYSTEM_PROMPT, GOOGLE_SEARCH_PROMPT
from vector_store import vector_store
from embeddings import embed_texts
import config

logger = logging.getLogger(__name__)

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

# Gemini's built-in Google Search. Gemini decides when to search and what to search for.
# Off by default: it needs a key with billing enabled.
search_tool = types.Tool(google_search=types.GoogleSearch())


async def search_documents(query: str):
    """
    Search for relevant documents in the vector store based on the query.
    """
    if not vector_store.metadata:
        logger.warning("No file is uploaded")
        return "No sources available. Please upload sources first."

    # Embed the query
    query_embedding = await embed_texts([query], input_type="RETRIEVAL_QUERY")

    # Search the vector store for relevant documents
    results = vector_store.search(query_embedding[0], top_k=config.TOP_K)

    # log the search results for debugging
    logger.info(f"Search for '{query}' found {len(results)} passages")
    
    # Label each passage so the model can cite it, e.g. [study.txt, part 2]
    return "\n\n".join(f"[{r.filename}, part {r.index}]\n{r.content}" for r in results)


# async def research_agent(question: str, sources: list[str] | None):
async def research_agent(question: str):
    """
    Research agent that takes a question and optional sources, and returns a streaming response.
    """
    started_at = time.perf_counter()

    tools = [search_documents]
    system_prompt = ORCHESTRATOR_SYSTEM_PROMPT

    # If Google Search is enabled, add the search tool to the tools list
    if config.ENABLE_GOOGLE_SEARCH:
        tools.append(search_tool)
        system_prompt += GOOGLE_SEARCH_PROMPT

    
    automatic_function_calling_config = types.AutomaticFunctionCallingConfig(
        maximum_remote_calls=config.MAX_TOOL_CALLS
    )

    agent_config = types.GenerateContentConfig(
        system_instruction=system_prompt, 
        tools=tools,
        automatic_function_calling=automatic_function_calling_config,)


    # Create a chat session with the Gemini model
    # chat runs tool loops automatically, so we don't have to handle tool calls manually
    chat = client.aio.chats.create(model=config.GEMINI_MODEL, config=agent_config)
    
    # Send the question to the chat session and get a streaming response
    stream = await chat.send_message_stream(question)

    # Stream the response back to the caller
    async for chunk in stream:
        for part in chunk.candidates[0].content.parts or []:
            if part.function_call:
                logger.info(f"Tool called: {part.function_call.name}({part.function_call.args})")
            elif part.text and not part.thought:  # skip hidden thinking
                yield part.text

    logger.info(f"Answer done in {time.perf_counter() - started_at:.2f}s")

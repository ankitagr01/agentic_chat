"""Create Gemini client agent, to call Gemini model 3.6 flash, and then to answer user question which we received in the fastapi, and return it streaming response to the frontend."""

import os
import time
import logging
from google import genai
from google.genai import types
from dotenv import load_dotenv
from prompts import ORCHESTRATOR_SYSTEM_PROMPT, WEB_SEARCH_TOOL_PROMPT


load_dotenv()

logger = logging.getLogger(__name__)

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
client = genai.Client()

# Gemini's built-in Google Search. Gemini decides when to search and what to search for.
search_tool = types.Tool(google_search=types.GoogleSearch())


# async def research_agent(question: str, sources: list[str] | None):
async def research_agent(question: str):
    """
    Research agent that takes a question and optional sources, and returns a streaming response.
    """
    config = types.GenerateContentConfig(system_instruction=ORCHESTRATOR_SYSTEM_PROMPT, tools=[search_tool],)
    started_at = time.perf_counter()
    logger.info(f"Calling Gemini model {MODEL} with question: {question}")


    # Call the Gemini model with the prompt and stream the response back
    stream = await client.aio.models.generate_content_stream(
        model=MODEL, contents=question, config=config
    )

    async for chunk in stream:
        if chunk.text:
            yield chunk.text

    logger.info(f"Received complete answer from Gemini model in {time.perf_counter() - started_at:.2f} seconds")



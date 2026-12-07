"""Create Gemini client agent, to call Gemini model 3.6 flash, and then to answer user question which we received in the fastapi, and return it streaming response to the frontend."""

import os
import time
import logging
from google import genai
from google.genai import types
from dotenv import load_dotenv
from typer import prompt
from prompts import ORCHESTRATOR_SYSTEM_PROMPT


load_dotenv()

logger = logging.getLogger(__name__)

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
client = genai.Client()


async def research_agent(question: str, sources: list[str] = None):
    """
    Research agent that takes a question and optional sources, and returns a streaming response.
    """
    config = types.GenerateContentConfig(system_instruction=ORCHESTRATOR_SYSTEM_PROMPT)
    started_at = time.perf_counter()
    logger.info(f"Calling Gemini model {MODEL} with question: {question}")

    # Call the Gemini model with the prompt and stream the response back
    stream = await client.aio.models.generate_content_stream(
        model=MODEL, contents=question, config=config
    )

    async for chunk in stream:
        yield chunk.text

    logger.info(f"Received complete answer from Gemini model in {time.perf_counter() - started_at:.2f} seconds")



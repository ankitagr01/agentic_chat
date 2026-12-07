"""All settings in one place. Anything here can be overridden in .env."""

import os

from dotenv import load_dotenv

load_dotenv()

GEMINI_MODEL = 'gemini-3.1-flash-lite'
EMBEDDING_MODEL = 'gemini-embedding-001'
EMBEDDING_DIMENSION = 768
EMBEDDING_BATCH_SIZE = 10

CHUNK_WORDS = 300
CHUNK_OVERLAP = 50
TOP_K = 4  # passages returned per document search
MAX_TOOL_CALLS = 4  # stops the agent from looping forever

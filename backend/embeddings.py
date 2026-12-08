import os
import asyncio
from google import genai
from google.genai import types
import config   

client = genai.Client()


async def embed_texts(texts: list[str], input_type: str) -> list[list[float]]:
    """Embed texts in batches; all batches are sent at the same time.

    input_type: "RETRIEVAL_DOCUMENT" for file chunks, "RETRIEVAL_QUERY" for search queries.
    """
    batch_size = config.EMBEDDING_BATCH_SIZE
    batches = [texts[i : i + batch_size] for i in range(0, len(texts), batch_size)]
    embed_config = types.EmbedContentConfig(
        task_type=input_type, output_dimensionality=config.EMBEDDING_DIMENSION
    )

    embedding_calls = []
    for batch in batches:
        embedding_calls.append(
            client.aio.models.embed_content(model=config.EMBEDDING_MODEL, contents=batch, config=embed_config)
        )

    responses = await asyncio.gather(*embedding_calls)

    vectors = []
    for response in responses:
        for embedding in response.embeddings:
            vectors.append(embedding.values)
    return vectors

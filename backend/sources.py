
from dataclasses import dataclass

import config


@dataclass
class Chunk:
    filename: str
    index: int
    content: str


def split_source(filename: str, text: str) -> list[Chunk]:
    """
    Split the source into chunks of 300 words each.
    """
    chunks = []
    words = text.split()
    for i in range(0, len(words), config.CHUNK_WORDS - config.CHUNK_OVERLAP):
            chunk = " ".join(words[i:i + config.CHUNK_WORDS])
            chunks.append(Chunk(filename=filename, index=len(chunks) + 1, content=chunk))
            if i + config.CHUNK_WORDS >= len(words):
                break
    return chunks
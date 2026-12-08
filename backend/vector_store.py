import faiss
import numpy as np
import config
from sources import Chunk


class VectorStore:
    def __init__(self):
        self.index = faiss.IndexFlatIP(config.EMBEDDING_DIMENSION)
        self.metadata: list[Chunk] = []  # metadata[i] describes vector i in the index
        self.file_hashes: set[str] = set()  # files already stored, to skip duplicates

    def add_vectors(self, vectors: list[list[float]], metadata: list[Chunk]):
        """
        Add vectors and their corresponding metadata to the index.
        """
        normalized_vectors = np.array(vectors, dtype=np.float32)
        faiss.normalize_L2(normalized_vectors)
        self.index.add(normalized_vectors)
        self.metadata.extend(metadata)

    def search(self, query_vector: list[float], top_k: int):
        """
        Search for the top_k most similar vectors to the query_vector.
        Returns the indices of the top_k vectors and their corresponding metadata.
        """
        if not self.metadata:
            return []
        
        query_vector_np = np.array([query_vector], dtype=np.float32)
        faiss.normalize_L2(query_vector_np)
        _, indices = self.index.search(query_vector_np, min(top_k, len(self.metadata)))
        
        results_metadata = [self.metadata[i] for i in indices[0]]
        
        return results_metadata

# initialize a global instance of VectorStore
vector_store = VectorStore()
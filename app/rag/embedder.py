import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")


def embed(texts: list[str]) -> np.ndarray:
    vectors = model.encode(texts, convert_to_numpy=True, show_progress_bar=True)
    vectors = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors


def build_index(vectors: np.ndarray) -> faiss.IndexFlatIP:
    dimension = vectors.shape[1]
    index = faiss.IndexFlatIP(dimension)
    index.add(vectors.astype(np.float32))
    return index


def search(query: str, chunks: list[str], index: faiss.IndexFlatIP, top_k: int = 10):
    query_vector = model.encode([query], convert_to_numpy=True)
    query_vector = query_vector / np.linalg.norm(query_vector, axis=1, keepdims=True)

    scores, indices = index.search(query_vector.astype(np.float32), k=top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        results.append({"chunk": chunks[idx], "score": float(score)})

    return results
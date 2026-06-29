# src/faiss_searcher.py
import pickle
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

MODEL = "paraphrase-multilingual-MiniLM-L12-v2"

def search(query: str, k: int = 5):
    index = faiss.read_index("data/faiss_football.bin")
    with open("data/faiss_meta.pkl", "rb") as f:
        data = pickle.load(f)
    model = SentenceTransformer(MODEL, device="cpu")  # Load the model on CPU for inference

    # Convert query to vector and cast to float32
    vec = model.encode([query]).astype(np.float32)
    distances, indices = index.search(vec, k)

    print(f'\nQuery: "{query}"\n' + "="*60)
    for dist, idx in zip(distances[0], indices[0]):
        print(f"[{dist:.3f}] {data['metas'][idx]['source']}")
        print(f"  {data['texts'][idx]}\n")

if __name__ == "__main__":
    # Test queries — searching for semantic meaning, not exact text matches
    search("World Cup top scorer standings")
    search("national team leading the group stage")
    search("high-scoring World Cup match")
    search("dramatic second-half comeback in the tournament")
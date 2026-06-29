# src/faiss_indexer.py
import json
import os
import pickle
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from research.faiss_prototype.src.chuncker import chunk_texts

MODEL = "paraphrase-multilingual-MiniLM-L12-v2"

def build_index():
    # Load serialized texts
    with open("data/processed/all_texts.json", encoding="utf-8") as f:
        raw = json.load(f)

    chunks = chunk_texts(raw)
    texts  = [c["text"] for c in chunks]
    metas  = [{"source": c["source"]} for c in chunks]

    print(f"Indexing {len(texts)} football records...")
    model = SentenceTransformer(MODEL,device="cpu")
    embeddings = model.encode(texts, batch_size=32,
                              show_progress_bar=True).astype(np.float32)

    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(embeddings)

    os.makedirs("data", exist_ok=True)
    faiss.write_index(index, "data/faiss_football.bin")
    with open("data/faiss_meta.pkl", "wb") as f:
        pickle.dump({"texts": texts, "metas": metas}, f)

    print(f"✓ {index.ntotal} vectors indexed")

if __name__ == "__main__":
    build_index()
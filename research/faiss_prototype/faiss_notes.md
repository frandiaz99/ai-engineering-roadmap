# Phase 1 Research: FAISS Prototyping & Architecture Notes

This document captures the initial experimentation phase (Phase 1) of the football RAG pipeline. It details the legacy architecture, the data ingestion workflow, and the technical bottlenecks that motivated the architectural pivot to **LanceDB**.

---

## 1. Legacy Architecture Overview (Phase 1)

The prototype focused on fetching live/recent football data, transforming unstructured relational endpoints into descriptive text prose, generating embeddings, and performing vector similarity searches using a raw mathematical index.

### The Initial Tech Stack
* **Data Source:** `football-data.org` (Free Tier API)
* **Data Serialization:** Standard `JSON` (Intermediate stages)
* **Metadata Storage:** `pickle` (Python object serialization)
* **Embedding Model:** `sentence-transformers` (Local execution)
* **Vector Index:** `FAISS` (Facebook AI Similarity Search)

---

## 2. The Original Data Pipeline Workflow

Before introducing historical datasets, the pipeline relied on an API-to-prose transformation pipeline split into discrete serialization steps:

1. **Extraction:** Fetched match, team, and competition data from the `football-data.org` free endpoints and dumped the payload into a raw `raw_data.json` file.
2. **Prose Synthesis:** To make the tabular API data digestible for a semantic embedding model, a transformation script parsed the raw JSON and synthesized contextual prose sentences.
   > **Example Synthesis:** > *Raw API:* `{date: "2026-03-10", home: "Arsenal", away: "Chelsea", homeScore: 2, awayScore: 1, competition: "Premier League"}`
   > *Generated Prose:* `"On 2026-03-10, Arsenal played against Chelsea in the Premier League. The match ended in a 2-1 victory for Arsenal."`
3. **Structured Storage:** Saved these generated text strings into a secondary `formatted_text.json` file.
4. **Vectorization & Indexing:** Loaded the strings into `sentence-transformers` in batches to generate numerical vectors, which were then inserted sequentially into a standard `faiss.IndexFlatL2` index.
5. **Metadata Mapping:** Because FAISS is completely blind to text strings and only returns integer IDs (e.g., `0, 1, 2, 3...`), a Python dictionary mapping `{faiss_id: generated_prose_text}` was serialized to disk using `pickle`.

---

## 3. Why I Pivoted Away from FAISS & Pickle

While this setup was excellent for understanding vector space mechanics and nearest-neighbor search mathematics, it introduced critical limitations that made it unviable for a production-grade RAG application:

### A. The Metadata Disconnection Problem
FAISS does not store metadata. Maintaining a secondary `pickle` file to map numerical IDs back to the actual text context created a fragile architecture. If the order of insertion shifted or the index became corrupted, the vector IDs no longer matched the text metadata, breaking the RAG retrieval entirely.

### B. Inefficiencies of `pickle`
* **Memory Overhead:** Unpickling a large dictionary loads the entire object into RAM at once, which scales poorly as the dataset grows.
* **Lack of Querying Capabilities:** You cannot search inside a pickled file without loading it completely and writing custom Python loop logic.
* **Security & Portability:** Pickled files are inherently insecure (vulnerable to arbitrary code execution) and tightly coupled to Python-specific environments.

### C. Absence of Hybrid Filtering
Football queries often demand explicit metadata filters combined with semantic meaning (e.g., *"Show me matches similar to X, **but only from the year 2022**"*). FAISS cannot read attributes like dates or team names. Achieving this required costly "post-filtering" in Python, fetching hundreds of vectors from FAISS and discarding the ones that didn't match the criteria manually.

### D. Upgrading the Data Core
The free tier of `football-data.org` offered restricted historical limits and rate-throttling. Pivoting to the **Kaggle Historical Dataset** combined with **Wikidata SPARQL enrichments** provides an exponentially larger data volume spanning back to 1872, including rich entity layers (FIFA codes, geographical coordinates, and tournament lineages).

---

## 4. The Solution: Transitioning to LanceDB

To resolve these bottlenecks without adding the infrastructure overhead of a heavy server-managed vector database (like pgvector or Qdrant), the architecture has been upgraded to **LanceDB**.

* **Unified Storage:** LanceDB stores the embeddings (`vector`), the text chunk, and the metadata columns (`date`, `home_team`, `tournament`, `wikidata_id`) within the **exact same table row**.
* **Native Metadata Filtering:** LanceDB allows SQL-like filtering directly on disk during the vector search process (e.g., `table.search(vec).where("date > '2020-01-01'")`).
* **Serverless & Columnar Performance:** Built on top of the **Apache Arrow** format in Rust, it delivers lightning-fast I/O operations directly from local disk files, completely replacing the need for fragile `.json`, `.index`, and `.pkl` multi-file management.
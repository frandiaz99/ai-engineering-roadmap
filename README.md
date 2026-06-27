# AI Engineering Laboratory & Roadmap

A structured, production-oriented repository tracking my progression into AI Engineering. This laboratory documents the hands-on implementation of production-grade LLM architectures, advanced vector search mechanics, and custom retrieval-augmented generation (RAG) pipelines.

The core objective is to master data orchestration, latency optimization, and system portability from the ground up.

---

## 🏗️ Architectural Philosophy

This roadmap is built upon a hybrid, highly efficient infrastructure design:
* **Compute Sovereignty:** Heavy LLM inference is offloaded to ultra-low latency hardware APIs.
* **Data Sovereignty:** Document parsing, semantic chunking, embedding generation, and vector storage are handled entirely in localized, isolated environments.

---

## 🛠️ Tech Stack & Ecosystem

| Component | Technology | Implementation Type | Selection Rationality |
| :--- | :--- | :--- | :--- |
| **LLM (Inference)** | Groq API (`llama-3.3-70b`) | Cloud (Free Tier) | 500+ tokens/sec inference speed via LPU hardware. |
| **Embeddings** | `sentence-transformers` | 100% Local (CPU) | High-quality open-weight models (`all-MiniLM-L6-v2`) with zero token costs. |
| **Vector Store** | FAISS & pgvector | Local / Containerized | In-memory indexing speed paired with enterprise relational persistence. |
| **Orchestration** | LlamaIndex | Open Source Framework | Advanced data-centric abstractions for optimized document chunking and retrieval. |
| **API Layer** | FastAPI | Asynchronous Backend | High-performance, production-ready async endpoints with automatic OpenAPI docs. |
| **Deployment** | Docker | Containerization | Absolute infrastructure portability and environment isolation. |

---

## 📅 Roadmap & Progression Log

### 🔹 Week 1: Embeddings & Vector Search (Current)
* **Focus:** Deep dive into the vector space. Understanding text tokenization, dense vector representations, and distance metrics.
* **Deliverables:** * A native Python script implementing document parsing and semantic chunking.
  * Local embedding generation via `sentence-transformers`.
  * Comparative index implementations using raw **FAISS** files and **pgvector** inside a containerized PostgreSQL instance.
* **Status:** 🚀 In Progress

### 🔹 Week 2: Orchestration & Inference Integration
* **Focus:** Connecting the retrieval pipeline to fast inference engines.
* **Deliverables:** Combining LlamaIndex with the Week 1 vector indices to feed contextual data into the Groq API, completing a robust RAG loop.
* **Status:** ⏳ Scheduled

### 🔹 Week 3: API Hardening & Containerization
* **Focus:** Transitioning from scripts to microservices.
* **Deliverables:** Wrapping the entire architecture into an asynchronous FastAPI backend and packaging the application using multi-container Docker Compose files.
* **Status:** ⏳ Scheduled

---

## 🌿 Git & Branching Workflow

To simulate enterprise-level software engineering standards, this repository strictly avoids pushing directly to `main`. 

1. Every weekly feature is developed on an isolated branch (`feature/semana-X`).
2. Implementations are thoroughly tested locally.
3. Code is integrated into the production branch via documented **Pull Requests**, showcasing architectural decisions, performance challenges, and key learnings.

# Secure Multi-Source Agentic RAG

A local, permission-aware Agentic RAG pipeline built with **LangGraph**, **Ollama (`llama3.2` & `nomic-embed-text`)**, **ChromaDB**, **Microsoft Presidio**, **FastAPI**, and **Streamlit**.

## Architecture Pipeline
1. **Input Guardrail & Permission Layer:** Blocks prompt injections and enforces role-based workspace access (`Project Manager`, `Engineer`, `Intern`).
2. **Query Decomposition:** Splits broad questions into targeted sub-queries routed to **Gmail**, **Notion**, and **Jira**.
3. **Retrieval & PII Redaction:** Fetches role-authorized chunks from ChromaDB and masks emails, phone numbers, and personal names via Microsoft Presidio before synthesis.
4. **Cited Synthesis & Validation:** Enforces Pydantic-structured inline citations (`[1]`, `[2]`, `[3]`) and runs automated citation and PII-leak validation checks.

## Local Setup & Run
1. Pull the required Ollama models:
   ```bash
   ollama pull llama3.2
   ollama pull nomic-embed-text
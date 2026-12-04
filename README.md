# Secure Multi-Source Agentic RAG

A local, privacy-first **Agentic Retrieval-Augmented Generation (RAG)** pipeline built with **LangGraph**, **Ollama (`llama3.2` & `nomic-embed-text`)**, **ChromaDB**, **Microsoft Presidio**, **FastAPI**, and **Streamlit**.

This system answers complex, multi-part workplace questions across **Gmail**, **Notion**, and **Jira** while enforcing role-based access controls, stripping Personally Identifiable Information (PII) prior to LLM synthesis, and validating every claim against verifiable inline citations (`[1]`, `[2]`, `[3]`).

---

## Architecture & Pipeline Flow

1. **Permission Layer & Input Guardrail (`guardrail_and_permissions`)**
   * Screens incoming prompts using regex rules and a structured `llama3.2` safety classifier to block prompt injections and jailbreaks.
   * Intersects the user's active role (`Project Manager`, `Engineer`, `Intern`) with requested workspaces to enforce Role-Based Access Control (RBAC).
2. **Query Decomposition (`decompose`)**
   * Uses `llama3.2` with Pydantic structured outputs to break broad questions (e.g., *"Summarize Project X"*) into targeted sub-queries routed to `Gmail`, `Notion`, or `Jira`.
3. **Role-Filtered Retrieval & PII Redaction (`retrieve_and_redact`)**
   * Queries **ChromaDB** per sub-query using metadata filtering so unauthorized records are never retrieved.
   * Passes retrieved snippets through **Microsoft Presidio** (`AnalyzerEngine` + `AnonymizerEngine`) and regex fallbacks to mask `<PERSON>`, `<EMAIL_ADDRESS>`, `<PHONE_NUMBER>`, and `<CREDIT_CARD>` entities before synthesis.
4. **Grounded Synthesis (`synthesize`)**
   * Prompts `llama3.2` strictly on the numbered, redacted evidence chunks to produce structured claims mapped to exact evidence IDs (`[1]`, `[2]`, `[3]`).
5. **Citation & Output Validation (`validate`)**
   * Verifies that every cited ID exists in the retrieved evidence set and scans the final output for any raw PII leaks.
   * Automatically routes back to `synthesize` with corrective feedback (up to 2 retries) if validation fails.

---

## Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **LLM & Embeddings** | **Ollama** (`llama3.2`, `nomic-embed-text`), `langchain-ollama` | 100% local inference, structured JSON generation, and 768-dim text embeddings |
| **Agent Orchestration** | **LangGraph**, **LangChain** | Stateful directed graph (`StateGraph`) with conditional routing and self-correction loops |
| **Vector Database** | **ChromaDB** (`langchain-chroma`) | Local persistent vector store with workspace and role metadata filtering |
| **PII Redaction** | **Microsoft Presidio**, **spaCy** (`en_core_web_sm`) | Automated NER detection and anonymization of sensitive entities in retrieved evidence |
| **Guardrails & Schemas** | **Pydantic v2**, **pydantic-settings** | Enforces strict JSON schemas for query decomposition, citation validation, and config |
| **Backend API** | **FastAPI**, **Uvicorn** | Exposes the `/query` and `/health` REST endpoints with startup document ingestion |
| **Frontend UI** | **Streamlit** | Interactive chat interface with role/workspace toggles, live pipeline status, and citation popovers |
| **Testing** | **Pytest** | Unit and end-to-end graph verification tests |

---

## Project Structure

```text
Agentic-rag/
├── .env                          # Local Ollama URL, model names, and ChromaDB path
├── .gitignore                    # Ignores .venv/, .env, data/chroma_db/, and cache files
├── requirements.txt              # Python package dependencies
├── README.md                     # Project documentation
│
├── app/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py             # Environment settings loader (pydantic-settings)
│   │   └── llm.py                # ChatOllama (llama3.2) & OllamaEmbeddings initialization
│   │
│   ├── security/
│   │   ├── __init__.py
│   │   ├── permissions.py        # Role-Based Access Control (RBAC) workspace rules
│   │   └── pii_redactor.py       # Microsoft Presidio + regex PII masking
│   │
│   ├── guardrails/
│   │   ├── __init__.py
│   │   ├── input_guardrail.py    # Prompt injection & safety screening
│   │   ├── output_validator.py   # Post-generation PII leak & policy check
│   │   └── citation_validator.py # Verifies inline [1], [2], [3] IDs against retrieved chunks
│   │
│   ├── connectors/
│   │   ├── __init__.py
│   │   ├── base.py               # Abstract base connector interface
│   │   ├── gmail_connector.py    # Loads Gmail threads (mock JSON / extensible to Gmail API)
│   │   ├── notion_connector.py   # Loads Notion pages (mock JSON / extensible to Notion SDK)
│   │   └── jira_connector.py     # Loads Jira issues (mock JSON / extensible to Jira SDK)
│   │
│   ├── retrieval/
│   │   ├── __init__.py
│   │   ├── schemas.py            # Pydantic models (SubQuery, DecomposedQuery, CitedAnswer)
│   │   └── vector_store.py       # ChromaDB ingestion and role-filtered similarity search
│   │
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── state.py              # LangGraph AgentState TypedDict definition
│   │   ├── graph.py              # StateGraph compilation, conditional edges, and retry logic
│   │   └── nodes/
│   │       ├── __init__.py
│   │       ├── decompose.py      # Multi-source query decomposition node
│   │       ├── retrieve.py       # Parallel retrieval + PII redaction node
│   │       └── synthesize.py     # Grounded answer generation node
│   │
│   └── api/
│       ├── __init__.py
│       ├── main.py               # FastAPI app initialization & lifespan ingestion
│       └── routes.py             # POST /query endpoint
│
├── frontend/
│   └── streamlit_app.py          # Streamlit UI with Permission Layer sidebar & evidence popovers
│
├── data/
│   ├── chroma_db/                # Local persistent ChromaDB storage (auto-generated)
│   └── mock_data/                # Offline workspace datasets with sample PII
│       ├── gmail.json
│       ├── notion.json
│       └── jira.json
│
└── tests/
    ├── __init__.py
    ├── test_guardrails.py        # Input guardrail, citation, and output validation tests
    ├── test_pii.py               # Presidio PII redaction tests
    └── test_graph.py             # End-to-end LangGraph execution test
```

---

## Local Setup & Installation

### 1. Prerequisites
* **Python 3.10+**
* **Ollama** installed and running locally

### 2. Pull Local Ollama Models
```bash
ollama pull llama3.2
ollama pull nomic-embed-text
```

### 3. Clone & Install Dependencies
```bash
git clone [https://github.com/](https://github.com/)<YOUR-USERNAME>/enterprise-agentic-rag.git
cd enterprise-agentic-rag

python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 4. Configure Environment Variables
Create a `.env` file in the project root:
```env
OLLAMA_BASE_URL=[http://127.0.0.1:11434](http://127.0.0.1:11434)
LLM_MODEL=llama3.2
EMBED_MODEL=nomic-embed-text
CHROMA_PERSIST_DIR=data/chroma_db
```

---

## Running the Application

Open three terminal tabs in VS Code (with `.venv` activated):

1. **Terminal 1 — Start Ollama Server** *(skip if the Ollama desktop app is already running)*:
   ```bash
   ollama serve
   ```
2. **Terminal 2 — Start FastAPI Backend**:
   ```bash
   uvicorn app.api.main:app --reload --port 8000
   ```
3. **Terminal 3 — Start Streamlit Frontend**:
   ```bash
   streamlit run frontend/streamlit_app.py
   ```

---

## Testing & Verification

Run the unit test suite:
```bash
pytest -v
```

Run the end-to-end LangGraph pipeline test in the terminal:
```bash
python -m tests.test_graph
```

### Role-Based Access Scenarios (Demo Data)

| Active Role | Accessible Workspaces | Document Access Scope |
| :--- | :--- | :--- |
| **Project Manager** | Gmail, Notion, Jira | Full access including confidential vendor pricing, roadmaps, deadlines, and blockers |
| **Engineer** | Gmail, Notion, Jira | Project goals, quarterly tasks, deadlines, and blockers (excludes confidential pricing) |
| **Intern** | Gmail, Notion | Public kickoff goals and roadmap only (Jira blockers and deadlines are blocked) |

from langchain_chroma import Chroma
from langchain_core.documents import Document
from app.core.config import settings
from app.core.llm import get_embeddings
from app.connectors.gmail_connector import GmailConnector
from app.connectors.notion_connector import NotionConnector
from app.connectors.jira_connector import JiraConnector

COLLECTION_NAME = "enterprise_workspace"


def get_vector_store() -> Chroma:
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(),
        persist_directory=settings.chroma_persist_dir,
    )


def ingest_all_sources() -> int:
    """Loads mock Gmail, Notion, and Jira docs into ChromaDB."""
    connectors = [GmailConnector(), NotionConnector(), JiraConnector()]
    docs: list[Document] = []
    ids: list[str] = []

    for connector in connectors:
        for item in connector.fetch_documents():
            docs.append(
                Document(
                    page_content=f"{item['title']}\n{item['content']}",
                    metadata={
                        "doc_id": item["id"],
                        "source": item["source"],
                        "title": item["title"],
                        # Store roles as comma-separated string for Chroma metadata compatibility
                        "allowed_roles": ",".join(item["allowed_roles"]),
                    },
                )
            )
            ids.append(item["id"])

    vector_store = get_vector_store()
    vector_store.add_documents(documents=docs, ids=ids)
    return len(docs)


def search_evidence(query: str, source: str, role: str, k: int = 3) -> list[dict]:
    """Retrieves top-k chunks for a specific workspace, filtered by user role."""
    vector_store = get_vector_store()
    results = vector_store.similarity_search(
        query=query,
        k=k,
        filter={"source": source},
    )

    authorized_chunks = []
    for doc in results:
        allowed = [r.strip() for r in doc.metadata.get("allowed_roles", "").split(",")]
        if role in allowed:
            authorized_chunks.append(
                {
                    "doc_id": doc.metadata.get("doc_id"),
                    "source": doc.metadata.get("source"),
                    "title": doc.metadata.get("title"),
                    "content": doc.page_content,
                }
            )
    return authorized_chunks
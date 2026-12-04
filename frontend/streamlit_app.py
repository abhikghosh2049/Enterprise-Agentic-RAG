import requests
import streamlit as st

st.set_page_config(page_title="Enterprise Agentic RAG", layout="wide")
st.title("Enterprise Agentic RAG")
st.caption("Local Multi-Source RAG with Permission Layer, PII Redaction & Citation Validation")

with st.sidebar:
    st.header("Permission Layer")
    user_role = st.selectbox("Active Role", ["Project Manager", "Engineer", "Intern"])
    allowed_sources = st.multiselect(
        "Authorized Workspaces",
        ["Gmail", "Notion", "Jira"],
        default=["Gmail", "Notion", "Jira"],
    )
    st.info(
        "**Role Rules:**\n"
        "- **Project Manager:** All docs\n"
        "- **Engineer:** Excludes confidential vendor pricing\n"
        "- **Intern:** Gmail & Notion only (no Jira)"
    )

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sub_queries"):
            with st.expander("Decomposed Sub-Queries"):
                for sq in msg["sub_queries"]:
                    st.markdown(f"- **{sq['target_source']}**: {sq['question']}")
        if msg.get("citations"):
            with st.popover("View Redacted Evidence"):
                for cite in msg["citations"]:
                    st.markdown(
                        f"**[{cite['id']}] {cite['source']} — {cite['title']}**\n\n{cite['snippet']}"
                    )

if prompt := st.chat_input("Ask a question (e.g., Summarize Project X)..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.status("Running agentic pipeline...", expanded=True) as status:
            st.write("Evaluating Input Guardrail & Role Permissions...")
            try:
                res = requests.post(
                    "http://127.0.0.1:8000/query",
                    json={
                        "question": prompt,
                        "role": user_role,
                        "allowed_sources": allowed_sources,
                    },
                    timeout=120,
                )
                res.raise_for_status()
                data = res.json()
                if not data.get("is_safe", True):
                    status.update(label="Blocked by Input Guardrail", state="error")
                else:
                    status.update(label="Pipeline complete & citations validated", state="complete")
            except Exception as e:
                status.update(label="Backend connection failed", state="error")
                st.error(f"Could not reach FastAPI backend: {e}")
                st.stop()

        answer = data.get("answer", "No response generated.")
        citations = data.get("citations", [])
        sub_queries = data.get("sub_queries", [])

        st.markdown(answer)

        if sub_queries:
            with st.expander("Decomposed Sub-Queries"):
                for sq in sub_queries:
                    st.markdown(f"- **{sq['target_source']}**: {sq['question']}")

        if citations:
            with st.popover("View Redacted Evidence"):
                for cite in citations:
                    st.markdown(
                        f"**[{cite['id']}] {cite['source']} — {cite['title']}**\n\n{cite['snippet']}"
                    )

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer,
                "citations": citations,
                "sub_queries": sub_queries,
            }
        )
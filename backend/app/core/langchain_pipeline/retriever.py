
from dataclasses import dataclass, field

from langchain_core.documents import Document

from app.config import get_settings
from app.core.langchain_pipeline.vectorstore import company_kb_store, jd_store, resume_store

settings = get_settings()


@dataclass
class RetrievedContext:
    resume_chunks: list[Document] = field(default_factory=list)
    jd_chunks: list[Document] = field(default_factory=list)
    company_chunks: list[Document] = field(default_factory=list)

    def as_context_ids(self) -> list[str]:
        ids = []
        for group in (self.resume_chunks, self.jd_chunks, self.company_chunks):
            for d in group:
                ids.append(d.metadata.get("source", "") + f"#{d.metadata.get('chunk_index', '')}")
        return ids

    def as_prompt_text(self) -> str:
        def fmt(label: str, docs: list[Document]) -> str:
            if not docs:
                return f"[{label}]\n(none retrieved)"
            joined = "\n---\n".join(d.page_content.strip() for d in docs)
            return f"[{label}]\n{joined}"

        return "\n\n".join(
            [
                fmt("RESUME CONTEXT", self.resume_chunks),
                fmt("JOB DESCRIPTION CONTEXT", self.jd_chunks),
                fmt("COMPANY KNOWLEDGE BASE CONTEXT", self.company_chunks),
            ]
        )


def retrieve_context(
    query: str,
    session_id: str,
    company: str,
    top_k: int | None = None,
) -> RetrievedContext:
    k = top_k or settings.RETRIEVER_TOP_K

    resume_docs = resume_store().similarity_search(query, k=k, filter={"session_id": session_id})
    jd_docs = jd_store().similarity_search(query, k=k, filter={"session_id": session_id})

    try:
        company_docs = company_kb_store().similarity_search(query, k=k, filter={"company": company.lower()})
    except Exception:
        company_docs = []

    return RetrievedContext(resume_chunks=resume_docs, jd_chunks=jd_docs, company_chunks=company_docs)

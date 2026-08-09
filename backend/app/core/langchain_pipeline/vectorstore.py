
from pathlib import Path

from app.core.langchain_pipeline.loaders import load_document
from app.core.langchain_pipeline.splitter import split_documents

from functools import lru_cache

from langchain_chroma import Chroma
from langchain_core.documents import Document

from app.config import get_settings
from app.core.langchain_pipeline.embeddings import get_embeddings

settings = get_settings()


@lru_cache
def _store(collection_name: str) -> Chroma:
    return Chroma(
        collection_name=collection_name,
        embedding_function=get_embeddings(),
        persist_directory=settings.CHROMA_PERSIST_DIR,
    )


def resume_store() -> Chroma:
    return _store(settings.CHROMA_COLLECTION_RESUME)


def jd_store() -> Chroma:
    return _store(settings.CHROMA_COLLECTION_JD)


def company_kb_store() -> Chroma:
    return _store(settings.CHROMA_COLLECTION_COMPANY_KB)


def index_documents(store: Chroma, docs: list[Document], session_id: str) -> list[str]:
    
    for d in docs:
        d.metadata["session_id"] = session_id
    ids = [f"{session_id}:{d.metadata.get('chunk_index', i)}" for i, d in enumerate(docs)]
    return store.add_documents(documents=docs, ids=ids)


def index_company_knowledge(docs: list[Document], company: str) -> list[str]:
    
    store = company_kb_store()
    for d in docs:
        d.metadata["company"] = company.lower()
    return store.add_documents(documents=docs)


def clear_session(session_id: str) -> None:
    for store in (resume_store(), jd_store()):
        try:
            store.delete(where={"session_id": session_id})
        except Exception:
            pass

def ingest_company_kb(company_kb_dir: str) -> None:

    root = Path(company_kb_dir)

    if not root.exists():
        raise FileNotFoundError(f"{company_kb_dir} does not exist.")

    store = company_kb_store()

    supported = {".pdf", ".docx", ".txt", ".md"}

    for company_folder in root.iterdir():

        if not company_folder.is_dir():
            continue

        company = company_folder.name.lower()

        print(f"\nIndexing company: {company}")

        # Remove old embeddings for this company
        try:
            store.delete(where={"company": company})
            print(f"Removed old vectors for {company}")
        except Exception:
            pass

        total_chunks = 0

        for file in company_folder.iterdir():

            if file.suffix.lower() not in supported:
                continue

            print(f"Loading {file.name}")

            docs = load_document(str(file))

            chunks = split_documents(docs)

            for chunk in chunks:
                chunk.metadata["company"] = company
                chunk.metadata["source_file"] = file.name

            index_company_knowledge(
                docs=chunks,
                company=company,
            )

            total_chunks += len(chunks)

        

    
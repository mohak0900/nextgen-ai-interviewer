
from pathlib import Path

import docx
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document


class UnsupportedFileTypeError(ValueError):
    pass


def _load_docx(path: str) -> list[Document]:
    file = docx.Document(path)
    paragraphs = [p.text for p in file.paragraphs if p.text.strip()]
    
    for table in file.tables:
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells if c.text.strip()]
            if cells:
                paragraphs.append(" | ".join(cells))
    text = "\n".join(paragraphs)
    return [Document(page_content=text, metadata={"source": path, "file_type": "docx"})]


def _load_pdf(path: str) -> list[Document]:
    loader = PyPDFLoader(path)
    return loader.load()


def _load_txt(path: str) -> list[Document]:
    text = Path(path).read_text(encoding="utf-8", errors="ignore")
    return [Document(page_content=text, metadata={"source": path, "file_type": "txt"})]


def load_document(path: str) -> list[Document]:
    
    suffix = Path(path).suffix.lower()
    if suffix == ".pdf":
        return _load_pdf(path)
    if suffix == ".docx":
        return _load_docx(path)
    if suffix in {".txt", ".md"}:
        return _load_txt(path)
    raise UnsupportedFileTypeError(f"Unsupported file type: {suffix}")


def load_resume(path: str) -> list[Document]:
    docs = load_document(path)
    for d in docs:
        d.metadata["doc_kind"] = "resume"
    return docs


def load_job_description(path: str | None, raw_text: str | None = None) -> list[Document]:
    if raw_text:
        docs = [Document(page_content=raw_text, metadata={"source": "inline_text", "file_type": "txt"})]
    elif path:
        docs = load_document(path)
    else:
        raise ValueError("Either a job description file path or raw_text must be provided.")
    for d in docs:
        d.metadata["doc_kind"] = "job_description"
    return docs

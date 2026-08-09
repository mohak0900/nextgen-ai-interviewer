import sys
from pathlib import Path

# Make app importable
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.core.langchain_pipeline.vectorstore import ingest_company_kb

BASE_DIR = Path(__file__).resolve().parent

COMPANY_KB_DIR = BASE_DIR / "data" / "company_kb"

if __name__ == "__main__":
    ingest_company_kb(str(COMPANY_KB_DIR))
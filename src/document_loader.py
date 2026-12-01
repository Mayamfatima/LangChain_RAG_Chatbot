from pathlib import Path
from typing import List
from langchain_core.documents import Document
from pypdf import PdfReader
from docx import Document as DocxDocument
import pandas as pd


def load_pdf(path: Path) -> List[Document]:
    reader = PdfReader(str(path))
    docs = []
    for page_no, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            docs.append(Document(
                page_content=text,
                metadata={"source": str(path), "file_name": path.name,
                          "file_type": "pdf", "page": page_no}
            ))
    return docs


def load_docx(path: Path) -> List[Document]:
    doc = DocxDocument(str(path))
    parts = [p.text for p in doc.paragraphs if p.text.strip()]
    for table_no, table in enumerate(doc.tables, start=1):
        for row in table.rows:
            parts.append(" | ".join(cell.text.strip() for cell in row.cells))
    text = "\n".join(parts)
    return [Document(page_content=text, metadata={
        "source": str(path), "file_name": path.name, "file_type": "docx"
    })] if text.strip() else []


def load_txt(path: Path) -> List[Document]:
    text = path.read_text(encoding="utf-8", errors="replace")
    return [Document(page_content=text, metadata={
        "source": str(path), "file_name": path.name, "file_type": "txt"
    })] if text.strip() else []


def load_excel(path: Path) -> List[Document]:
    sheets = pd.read_excel(path, sheet_name=None, dtype=str)
    docs = []
    for sheet_name, frame in sheets.items():
        frame = frame.fillna("")
        # Represent rows as readable key/value records so retrieval can find fields.
        lines = []
        for row_no, (_, row) in enumerate(frame.iterrows(), start=1):
            values = [f"{col}: {row[col]}" for col in frame.columns if str(row[col]).strip()]
            if values:
                lines.append(f"Row {row_no}: " + "; ".join(values))
        text = f"Workbook: {path.name}\nSheet: {sheet_name}\n" + "\n".join(lines)
        if text.strip():
            docs.append(Document(page_content=text, metadata={
                "source": str(path), "file_name": path.name,
                "file_type": path.suffix.lower().lstrip("."), "sheet": str(sheet_name)
            }))
    return docs


def load_document(path: Path) -> List[Document]:
    ext = path.suffix.lower()
    if ext == ".pdf":
        return load_pdf(path)
    if ext == ".docx":
        return load_docx(path)
    if ext == ".txt":
        return load_txt(path)
    if ext in {".xlsx", ".xls"}:
        return load_excel(path)
    return []


def load_directory(directory: Path) -> List[Document]:
    if not directory.exists():
        directory.mkdir(parents=True, exist_ok=True)
    documents = []
    for path in sorted(directory.rglob("*")):
        if path.is_file() and path.suffix.lower() in {".pdf", ".docx", ".txt", ".xlsx", ".xls"}:
            try:
                loaded = load_document(path)
                documents.extend(loaded)
                print(f"  Loaded {path.name}: {len(loaded)} section(s)")
            except Exception as exc:
                print(f"  [WARNING] Could not load {path.name}: {exc}")
    return documents

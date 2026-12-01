from pathlib import Path
from langchain_chroma import Chroma
from langchain_core.documents import Document
from .config import CHROMA_DIR
from .embeddings import get_embeddings

COLLECTION_NAME = "task3_knowledge_base"


def get_vector_store() -> Chroma:
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(),
        persist_directory=str(CHROMA_DIR)
    )


def add_documents(chunks: list[Document]) -> int:
    if not chunks:
        return 0
    store = get_vector_store()
    # Chroma persists automatically when using a persistent directory.
    store.add_documents(chunks)
    return len(chunks)


def clear_vector_store() -> None:
    store = get_vector_store()
    store.delete_collection()

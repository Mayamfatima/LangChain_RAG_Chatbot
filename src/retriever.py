from .vector_store import get_vector_store
from .config import RETRIEVER_K


def retrieve(question: str, k: int = RETRIEVER_K):
    store = get_vector_store()
    return store.similarity_search(question, k=k)

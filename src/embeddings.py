from langchain_openai import OpenAIEmbeddings
from .config import OPENAI_API_KEY, EMBEDDING_MODEL


def get_embeddings():
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is missing. Add it to your .env file.")
    return OpenAIEmbeddings(
        model=EMBEDDING_MODEL,
        api_key=OPENAI_API_KEY
    )

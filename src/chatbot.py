from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from .config import OPENAI_API_KEY, CHAT_MODEL, RETRIEVER_K
from .vector_store import get_vector_store
from .prompt import QA_PROMPT, REWRITE_PROMPT


class RAGChatbot:
    def __init__(self):
        if not OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY is missing. Add it to your .env file.")
        self.llm = ChatOpenAI(
            model=CHAT_MODEL,
            temperature=0,
            api_key=OPENAI_API_KEY
        )
        self.store = get_vector_store()
        self.history = []

    def clear_history(self):
        self.history = []

    def ask(self, question: str) -> dict:
        question = question.strip()
        if not question:
            return {"answer": "Please enter a question.", "sources": []}

        # Resolve follow-up questions using recent conversation turns.
        rewrite_messages = REWRITE_PROMPT.format_messages(
            chat_history=self.history[-10:],
            question=question
        )
        standalone_query = self.llm.invoke(rewrite_messages).content.strip()
        if not standalone_query:
            standalone_query = question

        docs = self.store.similarity_search(standalone_query, k=RETRIEVER_K)
        context_parts = []
        sources = []
        seen = set()
        for doc in docs:
            meta = doc.metadata or {}
            source = meta.get("file_name") or meta.get("source") or "Unknown source"
            location = ""
            if meta.get("page"):
                location = f", page {meta['page']}"
            elif meta.get("sheet"):
                location = f", sheet {meta['sheet']}"
            context_parts.append(
                f"[Source: {source}{location}]\n{doc.page_content}"
            )
            key = (source, location)
            if key not in seen:
                sources.append({"file": source, "location": location.lstrip(", ")})
                seen.add(key)

        context = "\n\n---\n\n".join(context_parts) if context_parts else (
            "No relevant document passages were retrieved."
        )
        messages = QA_PROMPT.format_messages(
            context=context,
            chat_history=self.history[-10:],
            question=question
        )
        answer = self.llm.invoke(messages).content.strip()

        self.history.extend([
            HumanMessage(content=question),
            AIMessage(content=answer)
        ])
        return {"answer": answer, "sources": sources}

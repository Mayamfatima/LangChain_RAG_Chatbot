import argparse
from pathlib import Path
from .config import DATA_DIR
from .document_loader import load_directory
from .text_splitter import split_documents
from .vector_store import add_documents
from .chatbot import RAGChatbot


def ingest():
    print(f"\nScanning documents in: {DATA_DIR}")
    documents = load_directory(DATA_DIR)
    if not documents:
        print("\nNo supported documents found. Add PDF, DOCX, TXT, XLSX or XLS files under data/.")
        return
    chunks = split_documents(documents)
    count = add_documents(chunks)
    print(f"\nIngestion complete: {len(documents)} document sections -> {count} chunks.")
    print("Embeddings have been stored in chroma_db/.")


def chat():
    bot = RAGChatbot()
    print("\nDocument RAG Chatbot")
    print("Ask questions about your uploaded files.")
    print("Commands: /exit to quit, /clear to clear conversation history.\n")
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        if question.lower() in {"/exit", "exit", "quit"}:
            print("Goodbye!")
            break
        if question.lower() == "/clear":
            bot.clear_history()
            print("Conversation history cleared.\n")
            continue
        result = bot.ask(question)
        print(f"\nAssistant: {result['answer']}")
        if result["sources"]:
            print("\nSources:")
            for source in result["sources"]:
                suffix = f" ({source['location']})" if source["location"] else ""
                print(f" - {source['file']}{suffix}")
        print()


def main():
    parser = argparse.ArgumentParser(description="LangChain conversational RAG chatbot")
    parser.add_argument("command", choices=["ingest", "chat", "run"],
                        help="'ingest' indexes documents, 'chat' starts QA, 'run' does both.")
    args = parser.parse_args()
    if args.command in {"ingest", "run"}:
        ingest()
    if args.command in {"chat", "run"}:
        chat()


if __name__ == "__main__":
    main()

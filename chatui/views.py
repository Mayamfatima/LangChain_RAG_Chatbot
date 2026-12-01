import json
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from langchain_core.messages import HumanMessage, AIMessage

from src.config import DATA_DIR
from src.document_loader import load_directory
from src.text_splitter import split_documents
from src.vector_store import add_documents
from src.chatbot import RAGChatbot

ALLOWED_EXTENSIONS = {
    ".pdf": "pdf",
    ".docx": "docx",
    ".txt": "txt",
    ".xlsx": "excel",
    ".xls": "excel",
}
MAX_UPLOAD_SIZE = 15 * 1024 * 1024


def _get_history(request):
    history = []
    for item in request.session.get("rag_history", []):
        if item.get("type") == "human":
            history.append(HumanMessage(content=item["content"]))
        elif item.get("type") == "ai":
            history.append(AIMessage(content=item["content"]))
    return history


def _save_history(request, history):
    request.session["rag_history"] = [
        {"type": "human" if isinstance(msg, HumanMessage) else "ai",
         "content": msg.content}
        for msg in history[-20:]
    ]
    request.session.modified = True


def chat_page(request):
    uploaded_files = []
    for folder in ALLOWED_EXTENSIONS.values():
        directory = DATA_DIR / folder
        if directory.exists():
            uploaded_files.extend(
                p.name for p in directory.iterdir() if p.is_file()
                and p.suffix.lower() in ALLOWED_EXTENSIONS
            )
    return render(request, "chatui/chat.html", {
        "uploaded_files": sorted(set(uploaded_files)),
        "history": request.session.get("display_history", []),
    })


@require_POST
def send_message(request):
    question = request.POST.get("message", "").strip()
    if not question:
        return JsonResponse({"error": "Please enter a question."}, status=400)

    try:
        bot = RAGChatbot()
        bot.history = _get_history(request)
        result = bot.ask(question)
        _save_history(request, bot.history)
        display = request.session.get("display_history", [])
        display.extend([
            {"role": "user", "content": question},
            {"role": "assistant", "content": result["answer"],
             "sources": result["sources"]},
        ])
        request.session["display_history"] = display[-40:]
        return JsonResponse({
            "answer": result["answer"],
            "sources": result["sources"],
        })
    except Exception as exc:
        return JsonResponse({
            "error": f"Chatbot error: {exc}"
        }, status=500)


@require_POST
def upload_documents(request):
    uploaded = request.FILES.getlist("documents")
    if not uploaded:
        messages.error(request, "Choose at least one document to upload.")
        return redirect("chat")

    saved = 0
    errors = []
    for file in uploaded:
        ext = Path(file.name).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            errors.append(f"{file.name}: unsupported format")
            continue
        if file.size > MAX_UPLOAD_SIZE:
            errors.append(f"{file.name}: exceeds 15 MB limit")
            continue
        folder = DATA_DIR / ALLOWED_EXTENSIONS[ext]
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / Path(file.name).name
        # Avoid overwriting an existing file with the same name.
        if target.exists():
            target = folder / f"{target.stem}_{saved + 1}{target.suffix}"
        with target.open("wb+") as destination:
            for chunk in file.chunks():
                destination.write(chunk)
        saved += 1

    if saved:
        messages.success(request, f"Uploaded {saved} document(s). Now click 'Index documents' to add them to the knowledge base.")
    for error in errors:
        messages.error(request, error)
    return redirect("chat")


@require_POST
def ingest_documents(request):
    try:
        documents = load_directory(DATA_DIR)
        if not documents:
            messages.warning(request, "No readable documents found. Upload PDF, DOCX, TXT or Excel files first.")
            return redirect("chat")
        chunks = split_documents(documents)
        count = add_documents(chunks)
        messages.success(request, f"Indexing complete: {len(documents)} document section(s) converted into {count} chunks.")
    except Exception as exc:
        messages.error(request, f"Indexing failed: {exc}")
    return redirect("chat")


@require_POST
def clear_chat(request):
    request.session["rag_history"] = []
    request.session["display_history"] = []
    request.session.modified = True
    return redirect("chat")

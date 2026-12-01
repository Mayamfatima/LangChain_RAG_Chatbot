# Task 3 — LangChain Conversational RAG Chatbot (Django UI)

A complete Django web application for document-grounded conversational question answering. It supports PDF, DOCX, TXT and Excel uploads, text chunking, OpenAI embeddings, persistent ChromaDB storage, similarity retrieval, query rewriting for follow-up questions, and source-aware answers.

## Stack

- Python 3.10+
- Django web UI
- LangChain orchestration
- OpenAI chat and embedding models
- ChromaDB persistent vector database
- pypdf, python-docx and pandas document loaders

## Project Layout

```text
Task3_LangChain_RAG/
├── data/
│   ├── pdf/
│   ├── docx/
│   ├── txt/
│   └── excel/
├── src/                 # RAG pipeline and document loaders
├── webapp/              # Django project configuration
├── chatui/              # Upload, indexing and chat views
├── templates/chatui/    # Django HTML template
├── static/css/          # Responsive UI styling
├── screenshots/         # Application output screenshots
│   ├── document-upload.png
│   └── chatbot-qa.png
├── chroma_db/            # Persistent ChromaDB data
├── manage.py
├── requirements.txt
├── .env.example
└── README.md
```

## Setup on Windows PowerShell

Run these commands from the project root:

### 1. Create a Virtual Environment

```powershell
py -3.11 -m venv .venv
```

### 2. Activate the Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Upgrade pip

```powershell
python -m pip install --upgrade pip
```

### 4. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and set your OpenAI API key:

```env
OPENAI_API_KEY=your_real_api_key
```

**Important:** Keep `.env` private and never commit it to GitHub.

## Start the Django Application

Run database migrations:

```powershell
python manage.py migrate
```

Start the development server:

```powershell
python manage.py runserver
```

Open the application in your browser:

```text
http://127.0.0.1:8000/
```

## Using the Application

1. Choose one or more PDF, DOCX, TXT, XLSX or XLS files.
2. The selected files are uploaded into the matching `data/` subfolder.
3. Click **Index documents**. The app loads the files, splits their contents, creates embeddings and stores the chunks in ChromaDB.
4. Ask a question in the chat box.
5. Ask a follow-up such as "What about sick leave?" to test conversation-aware query rewriting.
6. Use **Clear chat** to clear the current browser session's conversation.

The application displays source filenames and page/sheet metadata when available.

## Application Screenshots

The following screenshots demonstrate the working Django-based conversational RAG chatbot application.

### 1. Document Upload Interface

The document upload interface allows users to upload documents in supported formats, including PDF, DOCX, TXT and Excel.

![Document Upload Interface](screenshots/document-upload.png)

### 2. Chatbot Question and Answer Interface

After indexing the uploaded documents, users can interact with the chatbot by asking questions and receiving AI-generated responses based on the retrieved document content.

![Chatbot Question and Answer Interface](screenshots/chatbot-qa.png)

## RAG Workflow

```text
Browser upload
    |
Django upload view
    |
PDF / DOCX / TXT / Excel loaders
    |
LangChain Document objects
    |
RecursiveCharacterTextSplitter
    |
OpenAI Embeddings
    |
Persistent ChromaDB
    |
Question + session conversation history
    |
Standalone-query rewriting
    |
Chroma similarity search (top-k)
    |
Retrieved context + chat history
    |
Grounded QA prompt
    |
Chat model
    |
Answer + source references
    |
Django JSON response -> browser chat UI
```

## Notes and Limitations

- Scanned PDFs that contain only images need OCR; the current PDF loader extracts selectable text.
- The upload view limits each file to 15 MB. Adjust `MAX_UPLOAD_SIZE` in `chatui/views.py` if needed.
- The chat history is stored per browser session in Django's session database.
- ChromaDB persists locally in `chroma_db/`.
- Re-indexing files repeatedly can create duplicate chunks. For a clean rebuild, stop the server, remove the contents of `chroma_db/`, and index the corpus again.
- The included Django settings are for local development. Before deployment, set `DEBUG=False`, use a strong secret key from environment variables, configure `ALLOWED_HOSTS`, HTTPS, secure cookies and an appropriate production database.
- The current app is a simple local development interface, not a multi-user production deployment.

## Troubleshooting

**API Key Error**

Check that `.env` is in the project root and contains a valid OpenAI API key with available API quota.

**No Answers**

Upload files and click **Index documents** before chatting.

**No Text from PDF**

The PDF may be scanned or image-only and require OCR.

**Static CSS Not Loading**

Ensure `static/css/style.css` exists and restart `runserver`.

**Import Error**

Activate the virtual environment and run:

```powershell
pip install -r requirements.txt
```

## Future Improvements

- Add OCR support for scanned PDFs.
- Improve semantic retrieval accuracy.
- Implement user authentication.
- Add document deletion and management.
- Support additional document formats.
- Improve conversation management.
- Add response evaluation and performance monitoring.

## Conclusion

This project demonstrates the practical implementation of Retrieval-Augmented Generation by combining Django, LangChain, OpenAI models and ChromaDB.

It provides an interactive document-based question-answering system that retrieves relevant information from uploaded files and generates context-aware responses.

The project showcases practical applications of Generative AI, Natural Language Processing, vector databases and modern web development.

## Author

Developed as an academic project.

## License

This project is intended for educational and learning purposes.
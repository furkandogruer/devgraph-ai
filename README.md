# DevGraph AI

DevGraph AI is a tool that lets you explore a codebase using natural language.

Instead of manually searching through files, you can ask questions like:

- “Where is authentication implemented?”
- “How does the login flow work?”
- “Which files depend on X?”

The system scans a repository, breaks the code into chunks, stores semantic representations, and returns relevant code along with explanations.

---

## 🧠 How it works (high level)

1. Scan a repository for TypeScript files  
2. Read and split files into chunks  
3. Convert chunks into embeddings  
4. Store them in a vector database (Qdrant)  
5. When a question is asked:
   - retrieve the most relevant chunks  
   - generate an answer based on those chunks  

---

## 🗂 Project structure

```
DevGraphAI/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── main.py          # Entry point
│   │   ├── api/             # API routes
│   │   └── services/        # Core logic (scanner, chunking, embeddings, etc.)
│   └── requirements.txt
├── frontend/                # Next.js frontend
├── .gitignore
└── README.md
```

---

## 🚀 Running the backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API docs:
```
http://127.0.0.1:8000/docs
```

---

## 🔍 Example: scan a repo

```bash
curl "http://127.0.0.1:8000/api/scan/repository?repo_path=/absolute/path/to/repo"
```

---

## ❓ Ask a question

```bash
curl -X POST "http://127.0.0.1:8000/api/query/answer" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Where is the App component defined?",
    "collection_name": "devgraph_chunks"
  }'
```

---

## ⚙️ Tech stack

- Backend: FastAPI (Python)  
- Frontend: Next.js + TypeScript + Tailwind  
- Embeddings: Gemini / local models  
- Vector DB: Qdrant  

---

## 📌 Notes

- Works with local repositories (GitHub support coming next)  
- Backend is structured with clear separation (API vs services)  
- Built step-by-step to understand how RAG systems work  

---

## 🧭 Roadmap

- [x] Repository scanning  
- [x] Chunking  
- [x] Embeddings + vector storage  
- [x] Semantic retrieval  
- [x] Answer generation (RAG)  
- [ ] GitHub repo support  
- [ ] Better UI / UX  
- [ ] Smarter code understanding (AST, tree-sitter)  

---

## 💡 Why I built this

I wanted to understand how tools like GitHub Copilot or code search systems work under the hood, especially:

- how code can be represented as embeddings  
- how retrieval works in practice  
- how to build a simple RAG system end-to-end  

This project is the result of building that step by step.

# DevGraph AI

An AI-powered developer tool that analyzes a code repository and answers natural language questions about the codebase.

## Project structure

```
DevGraphAI/
├── backend/                 # Python FastAPI application
│   ├── app/
│   │   ├── main.py          # FastAPI app entry point and route registration
│   │   ├── api/             # API endpoints (one module per resource or feature)
│   │   │   └── scan.py      # Repository scan endpoint
│   │   └── services/        # Business logic (kept separate from HTTP layer)
│   │       └── scanner.py   # Logic to discover TypeScript files in a folder
│   └── requirements.txt
├── frontend/                # Next.js app (Phase 5)
├── .gitignore
└── README.md
```

### Why this structure?

- **`backend/app/`** – All backend code lives under `app/` so we can run it as a package and keep imports clear.
- **`api/`** – HTTP routes only: parse request, call a service, return response. No file system or business logic here.
- **`services/`** – Reusable logic (e.g. “find all .ts/.tsx files”). Easy to test and reuse from other parts of the app later (e.g. background indexing).
- **`main.py`** – Creates the FastAPI app and includes the API routers. Single place to see what’s mounted.

We add more modules (e.g. `models/`, `config/`) when we need them in later phases.

## Development phases

1. **Phase 1** – Basic repository scanner (current): endpoint that lists all `.ts` and `.tsx` files.
2. Phase 2 – Code content indexing (read files, chunk, metadata).
3. Phase 3 – Embeddings and Qdrant.
4. Phase 4 – RAG pipeline (retrieve + LLM).
5. Phase 5 – Next.js frontend.

## Running the backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- API docs: http://127.0.0.1:8000/docs  
- Phase 1 endpoint: `GET /api/scan/repository?repo_path=/absolute/path/to/your/repo`  
  Returns `{ "repo_path": "...", "count": N, "files": ["src/a.ts", ...] }`

### Quick test

With the server running, try the sample repo under `backend/test_repo/`:

```bash
curl "http://127.0.0.1:8000/api/scan/repository?repo_path=$(pwd)/backend/test_repo"
```

You should get `count: 2` and `files: ["src/App.tsx", "src/helper.ts"]`.

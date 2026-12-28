# assault

- `backend/`: FastAPI + RAG service
- `frontend/`: Next.js app

## Running locally

```bash
docker compose up -d                              # Postgres, from the repo root
cd backend && uv run fastapi dev main.py          # API on :8000, reads backend/.env
cd frontend && npm install && npm run dev         # UI on :3000
```

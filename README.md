# Healthcare Chatbot Backend

Backend-only service for an AI-powered healthcare/lab-test chatbot. Built for a diagnostic lab
mobile app: search tests, view packages, get natural-language symptom-based test suggestions,
check prices, and get general health education. **This service never diagnoses, never prescribes
medication, and never invents prices** — all catalog facts come from MongoDB.

## 1. Architecture

```
Mobile App --REST--> FastAPI --> Chat Service
                                     |
                    +----------------+----------------+
                    |                |                 |
              Safety Service   Intent Router     Session Service
                                     |
                    +----------------+----------------+
                    |                                  |
          Deterministic path                    Complex path
     (price/search/category/prep/            (Recommendation Engine
      report-time -> MongoDB directly)          + RAG + LLM Provider)
                    |                                  |
                    +----------------+-----------------+
                                     |
                            Response Builder
                                     |
                            Final Safety Check
                                     |
                              JSON Response
```

Two request paths, chosen by a fast rule-based intent classifier (no LLM call for simple
requests):
- **Deterministic path** — price lookups, searches, category browsing, preparation/report-time
  questions. Answered directly from MongoDB.
- **Complex path** — free-text symptom questions and general health questions. Uses the
  recommendation engine (scoring, not hardcoded), RAG (ChromaDB + sentence-transformers) for
  educational context, and an LLM only to phrase the final sentence — never to invent facts.

## 2. Folder Structure

```
healthcare_chatbot_backend/
├── app/
│   ├── main.py                 FastAPI app, lifespan, CORS, exception handlers
│   ├── core/                   config, logging, constants, security helpers
│   ├── api/
│   │   ├── router.py           aggregates all route modules
│   │   └── routes/              health, chat, tests, packages, categories, recommendations, sessions
│   ├── models/                 internal Pydantic models (DB document shapes)
│   ├── schemas/                request/response schemas (API contracts)
│   ├── services/                business logic: chat, recommendation, test, package, session, safety
│   ├── ai/                      llm.py, prompts.py, intent.py, router.py, rag.py, embeddings.py
│   ├── repositories/             MongoDB queries only, one file per collection group
│   ├── db/                      mongodb.py (connection), indexes.py
│   └── utils/                    text.py, validators.py
├── data/                        demo seed JSON: tests, packages, categories, health_knowledge
├── knowledge_base/               markdown files powering the RAG knowledge base
├── scripts/                      seed_database.py, build_knowledge_base.py
├── tests/                        pytest suite
├── requirements.txt
├── .env.example
├── run.py
└── README.md
```

## 3. Technologies

FastAPI, Uvicorn, Pydantic v2, Motor (async MongoDB), sentence-transformers + ChromaDB (RAG),
huggingface-hub (LLM), pytest + pytest-asyncio + httpx (testing).

## 4. Installation (Windows / PowerShell / VS Code)

```powershell
cd healthcare_chatbot_backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and set at least `MONGODB_URI`. `HF_TOKEN` is optional — without it the app
automatically falls back to a safe `MockProvider` so everything still runs end-to-end.

## 5. MongoDB Setup

Any of these work:
- Local MongoDB: install MongoDB Community Server, default URI `mongodb://localhost:27017` works
  out of the box.
- MongoDB Atlas (free tier): create a cluster, get the connection string, put it in
  `MONGODB_URI` in `.env`.

## 6. Seed the Database

```powershell
python scripts/seed_database.py
```

Inserts 35+ demo tests, 8 demo packages, and 50 categories. Safe to re-run — it upserts rather
than duplicating. **All prices are clearly marked demo data (`is_demo_data: true`) and are not
real-world prices.**

## 7. Build the RAG Knowledge Base (optional but recommended)

```powershell
python scripts/build_knowledge_base.py
```

Embeds the markdown files under `knowledge_base/` into a local ChromaDB store
(`./vector_store/`). Without this step, RAG context will simply be empty and the chatbot still
works using the recommendation engine and catalog data alone.

## 8. Run the Backend

```powershell
uvicorn app.main:app --reload
```
or
```powershell
python run.py
```

Then open **http://127.0.0.1:8000/docs** for Swagger UI.

## 9. API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Liveness check |
| GET | `/health/db` | MongoDB connectivity check |
| POST | `/api/v1/chat` | Main chatbot endpoint |
| GET | `/api/v1/tests` | List tests |
| GET | `/api/v1/tests/search?q=` | Search tests |
| GET | `/api/v1/tests/{id}` | Get test by id |
| GET | `/api/v1/tests/category/{category}` | Tests by category |
| GET | `/api/v1/tests/{id}/preparation` | Preparation info |
| GET | `/api/v1/packages` | List packages |
| GET | `/api/v1/packages/search?q=` | Search packages |
| GET | `/api/v1/packages/{id}` | Get package by id |
| GET | `/api/v1/packages/compare?ids=id1,id2` | Compare packages |
| GET | `/api/v1/categories` | List categories |
| GET | `/api/v1/categories/{name}/tests` | Tests in a category |
| POST | `/api/v1/recommendations` | Standalone recommendation engine |
| POST | `/api/v1/sessions` | Create a session |
| GET | `/api/v1/sessions/{id}` | Get session |
| DELETE | `/api/v1/sessions/{id}` | Delete session |
| GET | `/api/v1/sessions/{id}/messages` | Session message history |
| POST | `/api/v1/feedback` | Submit feedback |

## 10. Example Requests

```json
POST /api/v1/chat
{
  "message": "I have fever and body pain. Which test should I take?"
}
```

```json
POST /api/v1/chat
{
  "message": "Dengue test kitne ka hai?"
}
```

```json
POST /api/v1/chat
{
  "message": "Show full body packages under 3000"
}
```

## 11. Example Response

```json
{
  "success": true,
  "session_id": "sess_abc123",
  "message": "Based on what you've described, these tests may be relevant: ...",
  "language": "en",
  "intent": "test_recommendation",
  "recommendations": [
    {"id": "test001", "type": "test", "name": "Max Fever Panel", "price": 1950, "tests_count": 9,
     "category": "Fever Test", "reason": "Commonly considered for fever test related concerns."}
  ],
  "packages": [],
  "suggested_questions": ["Show tests under ₹1000", "What preparation is required?"],
  "safety_note": "This information is for general awareness only ...",
  "is_emergency": false,
  "metadata": {"intent_detection_time": 0.001, "database_time": 0.01, "total_time": 0.02}
}
```

## 12. Testing

```powershell
pytest -v
```

Covers: health checks, greeting, price lookup (English/Hinglish/Hindi), emergency detection,
empty-message rejection, session persistence, recommendation engine, package endpoints, and
safety-output sanitization. Tests run against a real MongoDB connection (uses whatever
`MONGODB_URI`/`DATABASE_NAME` is set in `.env` — consider using a separate test database).

## 13. Troubleshooting

- **"Database not initialized" error** — MongoDB isn't reachable; check `MONGODB_URI` and that
  MongoDB is running.
- **Empty RAG context / generic answers** — run `python scripts/build_knowledge_base.py`.
- **LLM errors / slow responses** — the app falls back to `MockProvider` automatically if
  `HF_TOKEN` is missing or the HuggingFace call fails/times out; deterministic-path answers
  (price, search, prep, report time) never depend on the LLM at all.
- **Duplicate seed data** — seeding is idempotent (upsert by `id`/`package_id`/`name`); re-running
  is safe.

## 14. Deployment Notes

- Set `ENVIRONMENT=production` and `DEBUG=false` in `.env`.
- Restrict `CORS_ORIGINS` to your actual mobile app's domain(s) instead of `*`.
- Use a managed MongoDB (Atlas) with authentication and TLS.
- Put a reverse proxy (Nginx) or a platform load balancer in front of Uvicorn/Gunicorn workers.
- Never commit `.env` — `.gitignore` already excludes it.

## 15. Safety Design Summary

- Prices/names always come from MongoDB — the LLM is only used to phrase natural sentences
  around facts it's given, never to generate the facts themselves.
- A keyword-based `safety_service` intercepts emergency symptoms before any test recommendation
  is generated.
- LLM output passes through a final sanitization step that rewrites diagnostic-certainty and
  medication-instruction phrasing.
- All seed data is explicitly marked as demo data (`is_demo_data: true`) and is not to be treated
  as real pricing.

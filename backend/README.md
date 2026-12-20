# Ham-Dard API (FastAPI)

Backend for Ham-Dard, the bilingual (Roman Urdu / English) emotional-support companion.
Structure follows report section 4.3.

```
app/
  main.py                 app factory, startup wiring
  config.py               all settings (env vars / .env)
  models.py               request/response schemas, Emotion / Tone enums
  security.py             JWT (24h), scrypt passwords, keyed email hashes
  deps.py                 current user / admin dependencies
  db/                     Repository interface + MongoDB and in-memory versions
  routers/
    auth_router.py        POST /auth/anonymous, /auth/register, /auth/login
    chat_router.py        POST /chat, POST /chat/sessions/{id}/end
    mood_router.py        POST/GET /mood, DELETE /mood/{id}, GET /mood/trend, GET /mood/insights/weekly
    admin_router.py       GET /admin/stats, GET /admin/system   (admin JWT)
  services/
    preprocessing.py      cleaning, Roman Urdu spelling normalisation, language detection
    emotion_service.py    XLM-R emotion + crisis model (ONNX), keyword lexicon fallback
    crisis_handler.py     two-stage crisis detection + safety message
    rag_service.py        hybrid FAISS + keyword retrieval (keyword only without the embedder)
    prompts.py            CBT / cultural / tone system prompt
    llm_gateway.py        Gemini (free) -> Groq (free) -> offline reply
  data/                   crisis keywords, helplines
knowledge_base/
  source/                 the notes, written in Python (edit here) + build.py
  chunks/                 generated *.jsonl the API reads (110 notes)
  .index/                 FAISS cache, rebuilt automatically (git-ignored)
models/                   trained/exported ONNX models (git-ignored): hamdard-xlmr/, embedder/
scripts/                  eval_rag.py, issue_admin_token.py
tests/                    pytest suite
```

All routes are under `/api/v1`. Interactive docs: http://localhost:8000/docs

## Run locally

```bash
cd backend
python3.11 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
cp .env.example .env        # then fill in keys
.venv/bin/uvicorn app.main:app --reload
```

With `DB_BACKEND=memory` no database is needed (data is lost on restart).
With no LLM keys the chat returns a fixed offline message; everything else works.

Get free keys: Gemini at https://aistudio.google.com/apikey, Groq at https://console.groq.com/keys.

## Tests

```bash
.venv/bin/python -m pytest -q
```

## MongoDB Atlas

Create a free M0 cluster (region `ap-south-1` Mumbai), add a database user, allow your IP,
then set in `.env`:

```
DB_BACKEND=mongo
MONGODB_URI=mongodb+srv://...
```

Indexes are created on startup.

## Knowledge base (RAG)

110 notes in 8 topics (coping skills, thinking patterns, feelings, life in Pakistan, relationships,
faith and culture, getting help, wellbeing), in English with Roman Urdu. Each note has example user
messages that help Roman Urdu questions find it. **Written by the team from standard CBT/DBT/ACT
techniques; pending review by a mental-health professional.**

Edit `knowledge_base/source/part_a.py` / `part_b.py`, then regenerate (this also checks ids, tags and
that no phone numbers other than the verified helplines appear):

```bash
.venv/bin/python -m knowledge_base.source.build
```

Retrieval is hybrid: FAISS search with multilingual-e5-small embeddings (int8 ONNX in `models/embedder/`,
made by `ml/export_embedder.py`) merged with keyword search. The FAISS index rebuilds itself on start
when the notes change. Needs `pip install -r requirements-ml.txt` (faiss-cpu); without FAISS or the
embedder it uses keyword search alone. Measure it with:

```bash
.venv/bin/python -m scripts.eval_rag
```

| Retrieval (40 held-out questions, 20 Roman Urdu + 20 English) | correct note in top 3 | MRR |
|---|---|---|
| Keyword only | 68% | 0.57 |
| Embeddings only (e5-small) | 62% | 0.55 |
| **Hybrid (used)** | **72%** | **0.67** |
| Hybrid with full-size fp32 embedder (470 MB instead of 118 MB) | 78% | 0.69 |

Embedding models compared on the same test (hybrid, one vector per example): MiniLM-L12 70%,
mpnet-base 78%, e5-base 72%, **e5-small 78%** (PyTorch fp32). e5-small was chosen as the most
accurate at the smallest size.

## Admin token

```bash
.venv/bin/python -m scripts.issue_admin_token --name <your-name> --hours 168
```

## Privacy guarantees (NFR-02, report 4.4)

- Users are identified by a device-generated UUID v4; no name, phone or email is required.
- Optional accounts store only an HMAC hash of the email and a scrypt password hash.
- Chat messages and replies are never written to the database. History is held by the app
  and sent with each request. Sessions store only tone, timestamps, crisis flag and emotion counts.
- Crisis events store session id, trigger type, probability and timestamp; no text.

## What is still a placeholder

| Piece | Now | Replace with |
|---|---|---|
| Emotion + crisis classifier | Keyword lexicon, no crisis probability | Fine-tuned XLM-R (ONNX); implement `EmotionClassifier` in `emotion_service.py` |
| Spelling normalisation | ~60-word starter dictionary | 5,244-word dictionary via `load_variation_dictionary()` |
| Knowledge base | 22 team-written seed chunks | Full curated CBT knowledge base (clinically reviewed) |
| Helpline numbers | From the report | Re-verify before every release |

## Emotion / crisis model

The trained XLM-R model lives in `models/hamdard-xlmr/` (git-ignored). Create it with `ml/export_onnx.py`
(see `ml/README.md`). Without it the API uses the keyword baseline. Settings: `EMOTION_MODEL_DIR`,
`CRISIS_CLASSIFIER_ONLY_THRESHOLD` (0.98), `CRISIS_CLASSIFIER_MIN_WORDS` (10),
`CRISIS_CHECK_IN_THRESHOLD` (0.90, gentle check-in without the crisis card), `CRISIS_CLASSIFIER_LANGUAGES` (`["english"]`),
`CRISIS_KEYWORD_NEEDS_CONFIRMATION` (false). With the model, the API needs about 1 GB of RAM.

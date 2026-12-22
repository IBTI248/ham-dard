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
    feedback_router.py    POST /feedback   (anonymous, crisis-checked, 5 a day)
    admin_router.py       GET /admin/stats, /admin/system, /admin/feedback; PATCH/DELETE /admin/feedback/{id}   (admin JWT)
  services/
    preprocessing.py      cleaning, Roman Urdu spelling normalisation, language detection
    emotion_service.py    XLM-R emotion + crisis model (ONNX), keyword lexicon fallback
    crisis_handler.py     two-stage crisis detection + safety message
    rag_service.py        hybrid FAISS + keyword retrieval (keyword only without the embedder)
    prompts.py            CBT / cultural / tone system prompt
    llm_gateway.py        Gemini (free) -> Groq (free) -> offline reply
  data/                   crisis keywords, helplines, spelling dictionary (+ hand-written danger-word spellings)
  admin_ui/               admin dashboard page served at /admin (HTML, CSS, JS, no libraries)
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

## Spelling dictionary

Roman Urdu has no standard spelling, so the crisis check reads every message twice: once with the basic
spelling list the model was trained with, and once with the large dictionary. Either can raise the alarm, so
the dictionary can add hits but never hide one.

- `app/data/spelling_variants.json`: 10,632 spellings of 4,765 words, filtered from RUWV-NSR
  (Soomro et al. 2024, [Mendeley Data](https://data.mendeley.com/datasets/v5jfhsvtmd), CC BY 4.0; changes: filtered
  and re-pointed to this app's spellings). Rebuild it with `ml/build_spelling_dictionary.py`.
- `app/data/safety_spellings.json`: hand-written spellings of danger words. "maarna" (to hit) is never treated as
  "marna" (to die).

Measured on 2026-12-22, phrase check only: on 20 new misspelled danger phrases written by the developers, 6 were
caught before and 18 after (the 2 misses were then fixed, so these phrases are no longer an unseen test). On about
75,000 Roman Urdu dataset messages it flagged 14 more (75 -> 89), and none more on 12,000 English non-crisis
messages. This is not a crisis recall figure: that needs labelled Roman Urdu data. The note search does not use the
dictionary, because it did not help there (keyword hit@3 27/40 -> 26/40).

## Admin panel

A dashboard of totals for whoever runs the server: users, chat sessions, crisis alerts and
what triggered them, gentle check-ins, moods over time, where mood check-ins came from, which AI
answered (main, backup or offline), reply times, system health, and a **feedback inbox**
(mark as read or done, delete; urgent messages are pinned to the top).

1. Start the backend, then open `http://127.0.0.1:8000/admin` (or `/admin` on your tunnel address).
2. Create a token and paste it into the page:

```bash
.venv/bin/python -m scripts.issue_admin_token --name <your-name> --hours 168
```

The token is kept only in that browser tab and is cleared by **Sign out** or by closing the tab.
Treat it like a password. Anyone who has it can see the totals until it expires.

The panel shows **counts only**. No message text, names, emails or user IDs are stored or shown.
Daily totals (`daily_stats`) are counters per day: replies, check-ins, which AI answered,
slow replies and total reply time.

## Privacy guarantees (NFR-02, report 4.4)

- Users are identified by a device-generated UUID v4; no name, phone or email is required.
- Optional accounts store only an HMAC hash of the email and a scrypt password hash.
- Chat messages and replies are never written to the database. History is held by the app
  and sent with each request. Sessions store only tone, timestamps, crisis flag and emotion counts.
- Crisis events store session id, trigger type, probability and timestamp; no text.
- Feedback is the one place where text the user wrote is stored: they write it on purpose for the admin, it is
  saved without any user id, and MongoDB deletes it automatically after 90 days. It goes through the crisis
  check; if it reads like someone in danger the app shows the helplines and the admin sees it as urgent.
- The admin panel reads totals only (plus the feedback inbox); daily admin counters hold numbers per day and nothing about any user.

## What is still a placeholder

| Piece | Now | Replace with |
|---|---|---|
| Knowledge base and crisis phrases | 110 team-written notes, hand-written patterns | Reviewed by a mental health professional |
| Helpline numbers | From the report | Re-verify before every release |

## Emotion / crisis model

The trained XLM-R model lives in `models/hamdard-xlmr/` (git-ignored). Create it with `ml/export_onnx.py`
(see `ml/README.md`). Without it the API uses the keyword baseline. Settings: `EMOTION_MODEL_DIR`,
`CRISIS_CLASSIFIER_ONLY_THRESHOLD` (0.98), `CRISIS_CLASSIFIER_MIN_WORDS` (10),
`CRISIS_CHECK_IN_THRESHOLD` (0.90, gentle check-in without the crisis card), `CRISIS_CLASSIFIER_LANGUAGES` (`["english"]`),
`CRISIS_KEYWORD_NEEDS_CONFIRMATION` (false). With the model, the API needs about 1 GB of RAM.

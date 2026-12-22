# Ham-Dard

A bilingual (Roman Urdu and English) mental health companion app for university and college students.
Final year project, BS Computer Science, PAF-IAST, Pakistan.

> **Ham-Dard is an AI, not a doctor or therapist.** It is a student research project and a first step
> towards support, not a replacement for professional care. If you are in danger in Pakistan, call
> Umang (0311-7786264) or Rescue (1122).

## What it does

- **Chat** in Roman Urdu or English, in three tones (Dost, Murshid, Humdum)
- **Crisis detection** that shows Pakistani helplines, and checks in gently when it is unsure
- **Mood journal** with a 30-day chart and a weekly insight
- **Coping tools** that work offline: box breathing, 5-4-3-2-1 grounding, gratitude
- **Calming games**: pop your worries in bubbles, and breathe with fireflies
- **Privacy**: guest login, no chat messages stored on the server, quick exit button
- **Feedback** from Settings: anonymous, works offline, and shows helplines if a message sounds like someone in danger
- **Admin panel** (web, at `/admin`): totals such as crisis alerts, moods over time and AI health, plus a feedback inbox

## How it is built

| Folder | What is in it |
|---|---|
| [`mobile/`](mobile) | Android-first app: Expo, React Native, TypeScript |
| [`backend/`](backend) | FastAPI server, MongoDB, crisis handler, hybrid RAG (FAISS + keywords), Gemini |
| [`ml/`](ml) | Data preparation, XLM-RoBERTa fine-tuning and ONNX export |

One XLM-RoBERTa model is fine-tuned with three heads:

| Task | Macro-F1 on clean test data | Test language |
|---|---|---|
| Sentiment (3 classes) | 0.681 | Roman Urdu |
| Emotion (5 classes) | 0.940 | Roman Urdu |
| Crisis (yes / no) | 0.974 (recall 0.967) | **English only** |

No public Roman Urdu crisis dataset was found, so Roman Urdu crisis messages are caught mainly by a
separate set of phrase and spelling patterns.

## Run it

1. **Backend:** follow [`backend/README.md`](backend/README.md). It runs without a database or API keys
   for a first try (chat then gives a fixed offline reply).
2. **App:** follow [`mobile/README.md`](mobile/README.md).

Copy `backend/.env.example` to `backend/.env` and add your own keys. Never commit `.env`.

## Not included

- **Trained models**, because of their size. Train them with the scripts in `ml/`. Without them the
  backend falls back to keyword rules.
- **Datasets**, which belong to their authors (the backend includes a filtered spelling list from RUWV-NSR,
  Soomro et al. 2024, CC BY 4.0). [`ml/DATASETS.md`](ml/DATASETS.md) lists where to get them.

## Known limits

- The crisis phrases and coping notes have not yet been reviewed by a mental health professional.
- Indirect hints of danger can be missed, and some harmless messages can still be flagged.
- The app has not been tested in a study with real users.

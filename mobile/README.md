# Ham-Dard mobile app (Expo SDK 58, React Native)

Android-first app for Ham-Dard. Talks to the FastAPI backend in `../backend`.

**Needs Node 22.13+** (Expo SDK 58). With Homebrew's `node@24`, put it on the PATH first:

```bash
cd mobile
export PATH=/opt/homebrew/opt/node@24/bin:$PATH
npm install
npx expo start          # press "a" for Android emulator, "w" for web, or scan the QR with Expo Go
```

Start the backend first (from `../backend`), listening on all interfaces so a phone can reach it:

```bash
.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
```

In development the app finds the backend automatically on the same computer as the Expo
dev server (port 8000). For a deployed backend set `EXPO_PUBLIC_API_URL=https://...`.

## Screens (`src/app/`)

| Route | Screen | Report |
|---|---|---|
| `onboarding` | Language, AI disclosure, privacy, crisis line, start as guest | Screen 1, FR-01 |
| `(tabs)/index` | Home: greeting, today's mood, 30-day chart, quick tiles | Screen 2, FR-15 |
| `(tabs)/chat` | Chat bubbles, tone selector, crisis helpline card | Screen 3, FR-05..09, UC-03 |
| `(tabs)/journal` | 8-emotion picker, intensity 1–5, chart, entries | Screen 4, FR-14 |
| `(tabs)/coping` | Offline toolkit + helplines | NFR-06 |
| `breathing`, `grounding`, `gratitude` | Box breathing, 5-4-3-2-1, gratitude (device only) | NFR-06 |
| `let-go`, `firefly` | Calming games: pop worry bubbles, hold-to-breathe fireflies | Games |
| `feedback` | Send feedback to the admin (problem, suggestion, other; optional stars). Queued offline; helplines if it sounds like danger | Settings |
| `insights` | Weekly insight card, share | FR-16, UC-07 |
| `(tabs)/settings` | Language, tone, text size, theme, optional account, quick exit, wipe data | NFR-04/05, FR-03/04 |

## Privacy

- Guest ID: UUID v4 made on the device, kept in SecureStore (Keychain / Keystore).
- Chat history lives only in memory and is gone when the app closes.
- Gratitude entries never leave the device.
- The ✕ in every header is the quick exit (Android: closes the app).

## Checks

```bash
npx tsc --noEmit
npx eslint src
npx expo-doctor
```

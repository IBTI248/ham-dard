// HTTP client for the Ham-Dard backend.
// Guest auth (FR-01/02): a UUID v4 is generated on first launch, stored on the
// device, and exchanged for a 24h token. On 401 the token is refreshed once.

import Constants from 'expo-constants';
import * as Crypto from 'expo-crypto';
import { Platform } from 'react-native';

import { KEYS, secure } from './storage';
import type {
  ChatResponse,
  ChatTurn,
  Emotion,
  FeedbackDraft,
  FeedbackResponse,
  MoodEntry,
  MoodSource,
  Tone,
  TokenResponse,
  TrendDay,
  WeeklyInsight,
} from './types';

function resolveBaseUrl(): string {
  const fromEnv = process.env.EXPO_PUBLIC_API_URL;
  if (fromEnv) return fromEnv.replace(/\/$/, '');
  // In development, talk to the backend on the same machine as the Expo dev server.
  const host = Constants.expoConfig?.hostUri?.split(':')[0];
  if (host) return `http://${host}:8000`;
  if (Platform.OS === 'android') return 'http://10.0.2.2:8000'; // Android emulator -> host machine
  return 'http://localhost:8000';
}

export const API_BASE_URL = resolveBaseUrl();
const API = `${API_BASE_URL}/api/v1`;
// ngrok's free plan can show a warning page instead of the API; this header skips it.
const EXTRA_HEADERS: Record<string, string> = API_BASE_URL.includes('ngrok') ? { 'ngrok-skip-browser-warning': '1' } : {};

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

// The server answers within 16 s at worst. Without a limit a dead connection leaves the user waiting
// for a minute or more, also when they need the helplines.
const TIMEOUT_MS = 25_000;

async function timedFetch(url: string, init: RequestInit): Promise<Response> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  try {
    return await fetch(url, { ...init, signal: controller.signal });
  } finally {
    clearTimeout(timer);
  }
}

let cachedToken: string | null = null;
let tokenPromise: Promise<string> | null = null;

export async function getOrCreateUserId(): Promise<string> {
  let id = await secure.get(KEYS.userId);
  if (!id) {
    id = Crypto.randomUUID().toLowerCase();
    await secure.set(KEYS.userId, id);
  }
  return id;
}

async function fetchNewToken(): Promise<string> {
  const user_id = await getOrCreateUserId();
  const res = await timedFetch(`${API}/auth/anonymous`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...EXTRA_HEADERS },
    body: JSON.stringify({ user_id, device_type: Platform.OS === 'web' ? 'web' : Platform.OS }),
  });
  if (!res.ok) throw new ApiError(res.status, await errorText(res));
  const data = (await res.json()) as TokenResponse;
  await saveToken(data);
  return data.access_token;
}

async function saveToken(data: TokenResponse) {
  cachedToken = data.access_token;
  await secure.set(KEYS.token, data.access_token);
  // Refresh a little early.
  await secure.set(KEYS.tokenExpiry, String(Date.now() + (data.expires_in - 300) * 1000));
}

async function getToken(forceRefresh = false): Promise<string> {
  if (!forceRefresh) {
    if (cachedToken) return cachedToken;
    const [stored, expiry] = await Promise.all([secure.get(KEYS.token), secure.get(KEYS.tokenExpiry)]);
    if (stored && expiry && Number(expiry) > Date.now()) {
      cachedToken = stored;
      return stored;
    }
  }
  // Share one in-flight request between concurrent callers.
  tokenPromise ??= fetchNewToken().finally(() => {
    tokenPromise = null;
  });
  return tokenPromise;
}

async function errorText(res: Response): Promise<string> {
  try {
    const body = await res.json();
    return typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail ?? body);
  } catch {
    return res.statusText || `HTTP ${res.status}`;
  }
}

async function request<T>(path: string, init: RequestInit = {}, retry = true): Promise<T> {
  const token = await getToken();
  const res = await timedFetch(`${API}${path}`, {
    ...init,
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}`, ...EXTRA_HEADERS, ...(init.headers ?? {}) },
  });
  if (res.status === 401 && retry) {
    cachedToken = null;
    await getToken(true);
    return request<T>(path, init, false);
  }
  if (!res.ok) throw new ApiError(res.status, await errorText(res));
  if (res.status === 204) return undefined as T;
  return (await res.json()) as T;
}

export const api = {
  /** Make sure this device has a guest identity and a valid token. */
  ensureSession: () => getToken(),

  logMood: (emotion: Emotion, intensity: number, source: MoodSource = 'journal') =>
    request<MoodEntry>('/mood', { method: 'POST', body: JSON.stringify({ emotion, intensity, source }) }),
  listMoods: (days = 30) => request<MoodEntry[]>(`/mood?days=${days}`),
  deleteMood: (entryId: string) => request<void>(`/mood/${entryId}`, { method: 'DELETE' }),
  trend: (days = 30) => request<TrendDay[]>(`/mood/trend?days=${days}`),
  weeklyInsight: () => request<WeeklyInsight>('/mood/insights/weekly'),

  chat: (message: string, tone: Tone, history: ChatTurn[], sessionId?: string | null) =>
    request<ChatResponse>('/chat', {
      method: 'POST',
      body: JSON.stringify({ message, tone, history: history.slice(-20), session_id: sessionId ?? undefined }),
    }),
  endChat: (sessionId: string) =>
    request<{ session_id: string; mood_logged: Emotion | null }>(`/chat/sessions/${sessionId}/end`, { method: 'POST' }),

  sendFeedback: (draft: FeedbackDraft) =>
    request<FeedbackResponse>('/feedback', { method: 'POST', body: JSON.stringify(draft) }),

  register: async (email: string, password: string) => {
    const data = await request<TokenResponse>('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    await saveToken(data);
    return data;
  },
  /** Sign in on a new device: adopts the account's user id so data syncs. */
  login: async (email: string, password: string) => {
    const res = await timedFetch(`${API}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });
    if (!res.ok) throw new ApiError(res.status, await errorText(res));
    const data = (await res.json()) as TokenResponse;
    await secure.set(KEYS.userId, data.user_id);
    await saveToken(data);
    return data;
  },
};

/** Forget this device's guest identity (Settings > delete local data). */
export async function resetIdentity() {
  cachedToken = null;
  await Promise.all([secure.remove(KEYS.userId), secure.remove(KEYS.token), secure.remove(KEYS.tokenExpiry)]);
}

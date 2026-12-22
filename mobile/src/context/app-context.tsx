import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';

import { Colors, type ThemeColors } from '@/constants/theme';
import { api, resetIdentity } from '@/lib/api';
import { flushFeedbackQueue } from '@/lib/feedback';
import { EMOTION_LABELS, STRINGS, TONE_INFO, type UiLanguage } from '@/lib/i18n';
import { KEYS, prefs } from '@/lib/storage';
import type { ChatTurn, Tone } from '@/lib/types';

export type Settings = {
  onboarded: boolean;
  language: UiLanguage;
  tone: Tone;
  fontScale: number; // NFR-04
  registered: boolean;
};

const DEFAULT_SETTINGS: Settings = {
  onboarded: false,
  language: 'ur',
  tone: 'dost',
  fontScale: 1,
  registered: false,
};

export type ChatMessage = ChatTurn & { id: string; crisis?: boolean };

type AppState = {
  ready: boolean;
  settings: Settings;
  updateSettings: (patch: Partial<Settings>) => void;
  colors: ThemeColors;
  t: (typeof STRINGS)['en'];
  emotionLabel: (typeof EMOTION_LABELS)['en'];
  toneInfo: (typeof TONE_INFO)['en'];
  // Chat lives only in memory (report 4.4): it is gone when the app closes.
  chat: { messages: ChatMessage[]; sessionId: string | null };
  setChat: (updater: (prev: AppState['chat']) => AppState['chat']) => void;
  endChat: () => Promise<void>;
  /** Bumped whenever mood data changes so screens can refetch. */
  moodVersion: number;
  bumpMood: () => void;
  wipeDevice: () => Promise<void>;
};

const Ctx = createContext<AppState | null>(null);

export function AppProvider({ children }: { children: ReactNode }) {
  const [ready, setReady] = useState(false);
  const [settings, setSettings] = useState<Settings>(DEFAULT_SETTINGS);
  const [chat, setChatState] = useState<AppState['chat']>({ messages: [], sessionId: null });
  const [moodVersion, setMoodVersion] = useState(0);

  useEffect(() => {
    prefs.get<Settings>(KEYS.settings, DEFAULT_SETTINGS).then((s) => {
      setSettings({ ...DEFAULT_SETTINGS, ...s });
      setReady(true);
    });
    // Feedback written while offline is sent the next time the app opens.
    flushFeedbackQueue().catch(() => {});
  }, []);

  const updateSettings = useCallback((patch: Partial<Settings>) => {
    setSettings((prev) => {
      const next = { ...prev, ...patch };
      prefs.set(KEYS.settings, next);
      return next;
    });
  }, []);

  const setChat = useCallback((updater: (prev: AppState['chat']) => AppState['chat']) => setChatState(updater), []);

  const endChat = useCallback(async () => {
    const sid = chat.sessionId;
    setChatState({ messages: [], sessionId: null });
    if (sid) {
      try {
        const res = await api.endChat(sid);
        if (res.mood_logged) setMoodVersion((v) => v + 1);
      } catch {
        // Ending is best-effort; the session simply stays open server-side.
      }
    }
  }, [chat.sessionId]);

  const wipeDevice = useCallback(async () => {
    setChatState({ messages: [], sessionId: null });
    await resetIdentity();
    await prefs.clear();
    setSettings(DEFAULT_SETTINGS);
  }, []);

  const value = useMemo<AppState>(
    () => ({
      ready,
      settings,
      updateSettings,
      colors: Colors,
      t: STRINGS[settings.language],
      emotionLabel: EMOTION_LABELS[settings.language],
      toneInfo: TONE_INFO[settings.language],
      chat,
      setChat,
      endChat,
      moodVersion,
      bumpMood: () => setMoodVersion((v) => v + 1),
      wipeDevice,
    }),
    [ready, settings, updateSettings, chat, setChat, endChat, moodVersion, wipeDevice],
  );

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useApp() {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error('useApp must be used inside AppProvider');
  return ctx;
}

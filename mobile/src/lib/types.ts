// Shapes returned by the Ham-Dard FastAPI backend (backend/app/models.py).

export const EMOTIONS = ['happy', 'okay', 'sad', 'anxious', 'angry', 'stressed', 'lonely', 'hopeless'] as const;
export type Emotion = (typeof EMOTIONS)[number];

export type Tone = 'dost' | 'murshid' | 'humdum';
export type MoodSource = 'journal' | 'chat' | 'game';
export type ChatLanguage = 'roman_urdu' | 'english' | 'mixed';

export type TokenResponse = {
  access_token: string;
  token_type: string;
  expires_in: number;
  user_id: string;
  is_registered: boolean;
};

export type MoodEntry = {
  entry_id: string;
  emotion: Emotion;
  intensity: number;
  source: MoodSource;
  timestamp: string;
};

export type TrendDay = {
  date: string;
  count: number;
  avg_intensity: number | null;
  dominant_emotion: Emotion | null;
};

export type WeeklyInsight = {
  week_start: string;
  week_end: string;
  check_in_count: number;
  days_checked_in: number;
  dominant_emotions: Emotion[];
  emotion_counts: Partial<Record<Emotion, number>>;
  average_intensity: number | null;
  sources: Partial<Record<MoodSource, number>>;
  message: string;
};

export type Helpline = { name: string; phone: string; description: string; url?: string | null };

export type ChatTurn = { role: 'user' | 'assistant'; content: string };

export type ChatResponse = {
  session_id: string;
  reply: string;
  language: ChatLanguage;
  emotion: Emotion;
  crisis: { detected: boolean; message: string | null; helplines: Helpline[] };
  sources: string[];
};

export type FeedbackKind = 'bug' | 'suggestion' | 'other';

export type FeedbackDraft = {
  kind: FeedbackKind;
  message: string;
  rating?: number | null;
  app_version?: string;
  platform?: 'android' | 'ios' | 'web';
};

export type FeedbackResponse = { received: boolean; urgent: boolean; helplines: Helpline[] };

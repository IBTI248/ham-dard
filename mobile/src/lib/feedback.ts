// Feedback to the admin, with an offline queue: if the phone can't reach the server, the feedback is
// kept on the device and sent the next time the app opens. Nothing here is linked to the user.

import Constants from 'expo-constants';
import { Platform } from 'react-native';

import { api, ApiError } from './api';
import { KEYS, prefs } from './storage';
import type { FeedbackDraft, FeedbackKind, FeedbackResponse } from './types';

const MAX_QUEUED = 10;

export type SubmitResult =
  | { status: 'sent'; response: FeedbackResponse }
  | { status: 'queued' }
  | { status: 'limit' }
  | { status: 'error'; message: string };

export function makeDraft(kind: FeedbackKind, message: string, rating: number | null): FeedbackDraft {
  const platform = Platform.OS === 'android' || Platform.OS === 'ios' || Platform.OS === 'web' ? Platform.OS : undefined;
  return {
    kind,
    message: message.trim().slice(0, 1000),
    rating: rating ?? null,
    app_version: Constants.expoConfig?.version?.slice(0, 20),
    platform,
  };
}

/** Network failures and server errors are worth retrying; a rejected message (4xx) is not. */
const isTemporary = (e: unknown) => !(e instanceof ApiError) || e.status >= 500;

async function enqueue(draft: FeedbackDraft) {
  const queue = await prefs.get<FeedbackDraft[]>(KEYS.feedbackQueue, []);
  await prefs.set(KEYS.feedbackQueue, [...queue, draft].slice(-MAX_QUEUED));
}

export async function submitFeedback(draft: FeedbackDraft): Promise<SubmitResult> {
  try {
    return { status: 'sent', response: await api.sendFeedback(draft) };
  } catch (e) {
    if (e instanceof ApiError && e.status === 429) return { status: 'limit' };
    if (isTemporary(e)) {
      await enqueue(draft);
      return { status: 'queued' };
    }
    return { status: 'error', message: e instanceof Error ? e.message : String(e) };
  }
}

let flushing: Promise<void> | null = null;

/** Send any feedback saved while offline. Safe to call often; runs one at a time. */
export function flushFeedbackQueue(): Promise<void> {
  flushing ??= (async () => {
    const queue = await prefs.get<FeedbackDraft[]>(KEYS.feedbackQueue, []);
    if (!queue.length) return;
    const keep: FeedbackDraft[] = [];
    for (let i = 0; i < queue.length; i++) {
      try {
        await api.sendFeedback(queue[i]);
      } catch (e) {
        if (isTemporary(e) || (e instanceof ApiError && e.status === 429)) {
          // Still offline, or today's limit is reached: keep this one and the rest for next time.
          keep.push(...queue.slice(i));
          break;
        }
        // Any other refusal (invalid message) is final: drop it.
      }
    }
    // Feedback queued while this was running is added after what is kept.
    const latest = await prefs.get<FeedbackDraft[]>(KEYS.feedbackQueue, []);
    await prefs.set(KEYS.feedbackQueue, [...keep, ...latest.slice(queue.length)].slice(-MAX_QUEUED));
  })().finally(() => {
    flushing = null;
  });
  return flushing;
}

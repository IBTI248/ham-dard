// Device storage.
// - secure: anonymous user id + token (Keychain / Android Keystore via SecureStore; localStorage on web)
// - prefs: non-sensitive settings and offline toolkit data (AsyncStorage)

import AsyncStorage from '@react-native-async-storage/async-storage';
import * as SecureStore from 'expo-secure-store';
import { Platform } from 'react-native';

const isWeb = Platform.OS === 'web';

export const secure = {
  async get(key: string): Promise<string | null> {
    if (isWeb) {
      try {
        return globalThis.localStorage?.getItem(key) ?? null;
      } catch {
        return null;
      }
    }
    return SecureStore.getItemAsync(key);
  },
  async set(key: string, value: string): Promise<void> {
    if (isWeb) {
      try {
        globalThis.localStorage?.setItem(key, value);
      } catch {}
      return;
    }
    await SecureStore.setItemAsync(key, value);
  },
  async remove(key: string): Promise<void> {
    if (isWeb) {
      try {
        globalThis.localStorage?.removeItem(key);
      } catch {}
      return;
    }
    await SecureStore.deleteItemAsync(key);
  },
};

export const prefs = {
  async get<T>(key: string, fallback: T): Promise<T> {
    try {
      const raw = await AsyncStorage.getItem(key);
      return raw == null ? fallback : (JSON.parse(raw) as T);
    } catch {
      return fallback;
    }
  },
  async set<T>(key: string, value: T): Promise<void> {
    try {
      await AsyncStorage.setItem(key, JSON.stringify(value));
    } catch {}
  },
  async clear(): Promise<void> {
    try {
      await AsyncStorage.clear();
    } catch {}
  },
};

export const KEYS = {
  userId: 'hamdard.user_id',
  token: 'hamdard.token',
  tokenExpiry: 'hamdard.token_expiry',
  settings: 'hamdard.settings',
  gratitude: 'hamdard.gratitude',
  feedbackQueue: 'hamdard.feedback_queue',
} as const;

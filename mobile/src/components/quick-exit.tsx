// FR-04: quick exit. One tap clears the in-memory chat and leaves the app.
// Android: exits to the home screen. Web: replaces the page with a neutral site.
// iOS does not allow apps to close themselves, so it returns to Home with chat cleared.

import Ionicons from '@expo/vector-icons/Ionicons';
import { router } from 'expo-router';
import { BackHandler, Platform, Pressable } from 'react-native';

import { useApp } from '@/context/app-context';

export function useQuickExit() {
  const { setChat } = useApp();
  return () => {
    setChat(() => ({ messages: [], sessionId: null }));
    if (Platform.OS === 'android') {
      BackHandler.exitApp();
    } else if (Platform.OS === 'web') {
      globalThis.location?.replace('https://www.google.com');
    } else {
      router.replace('/');
    }
  };
}

export function QuickExitButton() {
  const { t, colors } = useApp();
  const exit = useQuickExit();
  return (
    <Pressable
      onPress={exit}
      accessibilityRole="button"
      accessibilityLabel={t.quickExit}
      hitSlop={12}
      style={{ paddingHorizontal: 12, paddingVertical: 6 }}>
      <Ionicons name="close-circle-outline" size={26} color={colors.muted} />
    </Pressable>
  );
}

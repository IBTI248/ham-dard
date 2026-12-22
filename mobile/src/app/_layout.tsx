import { DarkTheme, Stack, ThemeProvider } from 'expo-router';
import * as SplashScreen from 'expo-splash-screen';
import { StatusBar } from 'expo-status-bar';
import { useCallback, useEffect, useState } from 'react';
import { View } from 'react-native';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { AnimatedSplash } from '@/components/animated-splash';
import { onRootLayout } from '@/components/keyboard-safe-view';
import { AppProvider, useApp } from '@/context/app-context';
import { api } from '@/lib/api';

SplashScreen.preventAutoHideAsync();

function RootStack() {
  const { ready, settings, colors } = useApp();
  const [splashDone, setSplashDone] = useState(false);
  const finishSplash = useCallback(() => setSplashDone(true), []);

  useEffect(() => {
    if (ready) SplashScreen.hideAsync();
  }, [ready]);

  useEffect(() => {
    // Get a guest token in the background; screens work offline without it.
    if (ready && settings.onboarded) api.ensureSession().catch(() => {});
  }, [ready, settings.onboarded]);

  if (!ready) return null;

  const navTheme = {
    ...DarkTheme,
    colors: { ...DarkTheme.colors, primary: colors.primary, background: colors.background, card: colors.card, text: colors.text, border: colors.border },
  };

  return (
    <ThemeProvider value={navTheme}>
      <StatusBar style="light" />
      <Stack screenOptions={{ headerShown: false, contentStyle: { backgroundColor: colors.background } }}>
        <Stack.Protected guard={!settings.onboarded}>
          <Stack.Screen name="onboarding" options={{ headerShown: false }} />
        </Stack.Protected>
        <Stack.Protected guard={settings.onboarded}>
          <Stack.Screen name="(tabs)" options={{ headerShown: false }} />
          <Stack.Screen name="insights" />
          <Stack.Screen name="breathing" />
          <Stack.Screen name="grounding" />
          <Stack.Screen name="gratitude" />
          <Stack.Screen name="let-go" />
          <Stack.Screen name="firefly" />
          <Stack.Screen name="feedback" />
        </Stack.Protected>
      </Stack>
      {/* Animated launch screen on top of the app; removed once it has faded out. */}
      {splashDone ? null : <AnimatedSplash onDone={finishSplash} />}
    </ThemeProvider>
  );
}

export default function RootLayout() {
  return (
    // The root view's height is needed to place the keyboard correctly (see KeyboardSafeView).
    <View style={{ flex: 1 }} onLayout={onRootLayout}>
      <SafeAreaProvider>
        <AppProvider>
          <RootStack />
        </AppProvider>
      </SafeAreaProvider>
    </View>
  );
}

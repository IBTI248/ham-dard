// In-app confirm dialog that matches the dark theme (replaces the white system Alert / browser confirm).
//
// const { confirm, dialog } = useConfirm();
// if (await confirm({ title, message, confirmLabel, cancelLabel })) { ... }
// ...render {dialog} anywhere in the screen.

import Ionicons from '@expo/vector-icons/Ionicons';
import type { ComponentProps } from 'react';
import { useCallback, useRef, useState } from 'react';
import { Modal, Pressable, StyleSheet, View } from 'react-native';
import Animated, { Easing, FadeIn, Keyframe } from 'react-native-reanimated';

import { Radius, Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';

import { AppText, Button } from './ui';

type Options = {
  title: string;
  message?: string;
  confirmLabel: string;
  cancelLabel: string;
  destructive?: boolean;
  icon?: ComponentProps<typeof Ionicons>['name'];
};

// Quick, small pop: fades in while growing from 96% to full size.
const CARD_IN = new Keyframe({
  0: { opacity: 0, transform: [{ scale: 0.96 }] },
  100: { opacity: 1, transform: [{ scale: 1 }], easing: Easing.out(Easing.cubic) },
}).duration(160);

export function useConfirm() {
  const { colors } = useApp();
  const [opts, setOpts] = useState<Options | null>(null);
  const resolver = useRef<((ok: boolean) => void) | null>(null);

  const confirm = useCallback(
    (o: Options) =>
      new Promise<boolean>((resolve) => {
        resolver.current = resolve;
        setOpts(o);
      }),
    [],
  );

  const close = (ok: boolean) => {
    resolver.current?.(ok);
    resolver.current = null;
    setOpts(null);
  };

  const destructive = opts?.destructive ?? true;
  const accent = destructive ? colors.danger : colors.primary;

  const dialog = (
    <Modal visible={!!opts} transparent animationType="none" statusBarTranslucent onRequestClose={() => close(false)}>
      {opts ? (
        <Animated.View
          entering={FadeIn.duration(140)}
          style={{ flex: 1, justifyContent: 'center', padding: Spacing.xl, backgroundColor: 'rgba(4, 7, 11, 0.72)' }}>
          {/* Tapping outside the card cancels (a separate layer, so buttons aren't nested). */}
          <Pressable style={StyleSheet.absoluteFill} onPress={() => close(false)} accessibilityLabel={opts.cancelLabel} />
          <Animated.View entering={CARD_IN}>
              <View
                accessibilityViewIsModal
                accessibilityRole="alert"
                style={{
                  backgroundColor: colors.cardAlt,
                  borderColor: colors.border,
                  borderWidth: 1,
                  borderRadius: Radius.xl,
                  padding: Spacing.xl,
                  gap: Spacing.md,
                  alignItems: 'center',
                  boxShadow: '0 12px 40px rgba(0, 0, 0, 0.5)',
                }}>
                <View
                  style={{
                    width: 56,
                    height: 56,
                    borderRadius: 28,
                    alignItems: 'center',
                    justifyContent: 'center',
                    backgroundColor: accent + '1F',
                    borderWidth: 1,
                    borderColor: accent + '55',
                  }}>
                  <Ionicons name={opts.icon ?? (destructive ? 'trash-outline' : 'help-outline')} size={26} color={accent} />
                </View>
                <AppText variant="heading" style={{ textAlign: 'center' }}>
                  {opts.title}
                </AppText>
                {opts.message ? (
                  <AppText muted style={{ textAlign: 'center' }}>
                    {opts.message}
                  </AppText>
                ) : null}
                <View style={{ flexDirection: 'row', gap: Spacing.md, alignSelf: 'stretch', marginTop: Spacing.sm }}>
                  <Button title={opts.cancelLabel} variant="secondary" onPress={() => close(false)} style={{ flex: 1 }} />
                  <Button
                    title={opts.confirmLabel}
                    variant={destructive ? 'danger' : 'primary'}
                    onPress={() => close(true)}
                    style={{ flex: 1 }}
                  />
                </View>
              </View>
          </Animated.View>
        </Animated.View>
      ) : null}
    </Modal>
  );

  return { confirm, dialog };
}

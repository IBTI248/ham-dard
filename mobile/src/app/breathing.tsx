// Box breathing 4-4-4-4. Offline.

import { useEffect, useState } from 'react';
import { Animated, Easing, View } from 'react-native';

import { AppText, Card, GradientButton, Screen } from '@/components/ui';
import { Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';

const PHASE_SECONDS = 4;
type Phase = 'in' | 'hold1' | 'out' | 'hold2';
const ORDER: Phase[] = ['in', 'hold1', 'out', 'hold2'];

export default function Breathing() {
  const { t, colors } = useApp();
  const [running, setRunning] = useState(false);
  // Everything is derived from elapsed seconds, so ticks have no side effects.
  const [elapsed, setElapsed] = useState(0);
  const phase = ORDER[Math.floor(elapsed / PHASE_SECONDS) % ORDER.length];
  const count = PHASE_SECONDS - (elapsed % PHASE_SECONDS);
  const rounds = Math.floor(elapsed / (PHASE_SECONDS * ORDER.length));
  const [scale] = useState(() => new Animated.Value(0.6));

  useEffect(() => {
    if (!running) return;
    const id = setInterval(() => setElapsed((e) => e + 1), 1000);
    return () => clearInterval(id);
  }, [running]);

  useEffect(() => {
    if (!running) {
      Animated.timing(scale, { toValue: 0.6, duration: 400, useNativeDriver: true }).start();
      return;
    }
    const target = phase === 'in' ? 1 : phase === 'out' ? 0.6 : undefined;
    if (target !== undefined) {
      Animated.timing(scale, {
        toValue: target,
        duration: PHASE_SECONDS * 1000,
        easing: Easing.inOut(Easing.quad),
        useNativeDriver: true,
      }).start();
    }
  }, [phase, running, scale]);

  const label = { in: t.breatheIn, hold1: t.hold, out: t.breatheOut, hold2: t.hold }[phase];

  const toggle = () => {
    if (!running) setElapsed(0);
    setRunning(!running);
  };

  return (
    <Screen back title={t.boxBreathing} subtitle={t.boxBreathingDesc}>
      <Card style={{ alignItems: 'center', gap: Spacing.xl, paddingVertical: Spacing.xxl }}>
      <View style={{ width: 220, height: 220, alignItems: 'center', justifyContent: 'center' }}>
        <Animated.View
          style={{
            position: 'absolute',
            width: 220,
            height: 220,
            borderRadius: 40,
            backgroundColor: colors.secondary + '26',
            transform: [{ scale }],
          }}
        />
        <View
          style={{
            width: 220,
            height: 220,
            borderRadius: 40,
            borderWidth: 1.5,
            borderColor: colors.primary,
            alignItems: 'center',
            justifyContent: 'center',
          }}
          accessibilityLiveRegion="polite"
          accessibilityLabel={running ? `${label} ${count}` : t.start}>
          <AppText variant="heading">{running ? label : t.boxBreathing}</AppText>
          {running ? <AppText style={{ fontSize: 48, lineHeight: 56, fontWeight: '700' }}>{count}</AppText> : null}
        </View>
      </View>
      <AppText muted>
        {t.rounds}: {rounds}
      </AppText>
      </Card>
      <GradientButton title={running ? t.stop : t.start} icon={running ? 'pause' : 'play'} onPress={toggle} />
    </Screen>
  );
}

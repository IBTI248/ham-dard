// 5-4-3-2-1 grounding. Offline.

import { router } from 'expo-router';
import { useState } from 'react';
import { View } from 'react-native';
import Animated, { FadeInDown, ZoomIn } from 'react-native-reanimated';

import { AppText, Button, Card, GradientButton, Screen } from '@/components/ui';
import { Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';

export default function Grounding() {
  const { t, colors } = useApp();
  const [step, setStep] = useState(0);
  const steps = t.groundingSteps;
  const last = step === steps.length - 1;

  return (
    <Screen back title={t.grounding} subtitle={t.groundingDesc}>
      <View style={{ flexDirection: 'row', gap: Spacing.sm }}>
        {steps.map((_, i) => (
          <View key={i} style={{ flex: 1, height: 6, borderRadius: 3, backgroundColor: i <= step ? colors.primary : colors.border }} />
        ))}
      </View>
      <Card style={{ alignItems: 'center', paddingVertical: Spacing.xxl, gap: Spacing.lg }}>
        {/* Re-keyed on each step so the number pops and the prompt slides in. */}
        <Animated.View key={`n${step}`} entering={ZoomIn.springify().damping(12)}>
          <AppText style={{ fontSize: 64, lineHeight: 72, fontWeight: '700' }} color={colors.primary}>
            {5 - step}
          </AppText>
        </Animated.View>
        <Animated.View key={`s${step}`} entering={FadeInDown.delay(80).springify().damping(18)}>
          <AppText variant="heading" style={{ textAlign: 'center' }} accessibilityLiveRegion="polite">
            {steps[step]}
          </AppText>
        </Animated.View>
      </Card>
      <View style={{ flexDirection: 'row', gap: Spacing.md }}>
        {step > 0 ? <Button title={t.back} variant="secondary" onPress={() => setStep(step - 1)} style={{ flex: 1 }} /> : null}
        <GradientButton title={last ? t.done : t.next} onPress={() => (last ? router.back() : setStep(step + 1))} style={{ flex: 2 }} />
      </View>
    </Screen>
  );
}

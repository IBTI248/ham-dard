// Game 2, "Firefly Breathing": hold to breathe in (fireflies gather), let go to breathe out (they drift
// away). Each full breath lights more of the brain. Nothing can be lost and nothing is timed. Offline.

import { Image } from 'expo-image';
import { useEffect, useRef, useState } from 'react';
import { Pressable, View } from 'react-native';
import Animated, {
  Easing,
  ReduceMotion,
  useAnimatedStyle,
  useReducedMotion,
  useSharedValue,
  withRepeat,
  withTiming,
  type SharedValue,
} from 'react-native-reanimated';

import { BrainIllustration } from '@/components/brain';
import { MoodCheck } from '@/components/mood-check';
import { Float } from '@/components/motion';
import { AppText, Button, Screen } from '@/components/ui';
import { Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';

const BRAIN = require('../../assets/images/brain.png');
const BRAIN_W = 180;
const BRAIN_H = BRAIN_W * (702 / 816);

const BREATHS = 8;
const IN_MS = 4000;
const OUT_MS = 6000; // a longer out-breath is the calming part
const MIN_IN_MS = 1800; // shorter holds aren't counted, just gently corrected
const MIN_OUT_MS = 3000;
const FLIES = 26;

type Step = 'ready' | 'in' | 'full' | 'out' | 'short';

// The fireflies are the breathing guide, so this one movement also runs with "Reduce motion" on.
const breathe = (ms: number) => ({ duration: ms, easing: Easing.inOut(Easing.sin), reduceMotion: ReduceMotion.Never });

function Fly({ index, w, h, gather, clock }: { index: number; w: number; h: number; gather: SharedValue<number>; clock: SharedValue<number> }) {
  const [c] = useState(() => {
    // Evenly spread around the brain, with a little randomness.
    const angle = ((index + Math.random() * 0.8) / FLIES) * Math.PI * 2;
    const far = 0.55 + Math.random() * 0.45;
    const near = 70 + Math.random() * 45;
    return {
      cos: Math.cos(angle),
      sin: Math.sin(angle),
      far,
      near,
      size: 3.5 + Math.random() * 3.5,
      phase: Math.random() * Math.PI * 2,
      turns: 2 + Math.floor(Math.random() * 3), // whole turns, so the loop has no jump
    };
  });
  const anim = useAnimatedStyle(() => {
    const g = gather.get();
    const a = clock.get() * Math.PI * 2 * c.turns + c.phase;
    const wander = 14 * (1 - g) + 4;
    const x = c.cos * (c.far * w * 0.46 * (1 - g) + c.near * g) + Math.sin(a) * wander;
    const y = c.sin * (c.far * h * 0.46 * (1 - g) + c.near * g) + Math.cos(a) * wander;
    return {
      opacity: 0.35 + 0.25 * Math.sin(a * 2) * (1 - g) + 0.6 * g,
      transform: [{ translateX: x }, { translateY: y }, { scale: 0.9 + g * 0.4 }],
    };
  });
  return (
    <Animated.View
      style={[
        {
          position: 'absolute',
          left: w / 2 - c.size / 2,
          top: h / 2 - c.size / 2,
          width: c.size,
          height: c.size,
          borderRadius: c.size,
          backgroundColor: '#B4D6F7',
          boxShadow: `0 0 ${c.size * 3}px ${c.size}px #91C5F588`,
        },
        anim,
      ]}
    />
  );
}

/** Dim brain that fills with light from the bottom as breaths are completed. */
function LitBrain({ share }: { share: number }) {
  const lit = useSharedValue(share);
  useEffect(() => {
    lit.set(withTiming(share, { duration: 1400, easing: Easing.inOut(Easing.quad) }));
  }, [lit, share]);
  const anim = useAnimatedStyle(() => ({ height: BRAIN_H * lit.get() }));
  const size = { width: BRAIN_W, height: BRAIN_H };
  return (
    <View style={size}>
      <Image source={BRAIN} style={[size, { opacity: 0.2 }]} contentFit="contain" />
      <Animated.View style={[{ position: 'absolute', bottom: 0, left: 0, width: BRAIN_W, overflow: 'hidden' }, anim]}>
        <Image source={BRAIN} style={[size, { position: 'absolute', bottom: 0 }]} contentFit="contain" />
      </Animated.View>
    </View>
  );
}

export default function Firefly() {
  const { t, colors, settings } = useApp();
  const reduce = useReducedMotion();
  const [step, setStep] = useState<Step>('ready');
  const [breaths, setBreaths] = useState(0);
  const [finished, setFinished] = useState(false);
  const [field, setField] = useState({ w: 0, h: 0 });
  const since = useRef(0); // when the current in- or out-breath began
  const timer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const gather = useSharedValue(0);
  const clock = useSharedValue(0);

  useEffect(() => {
    if (reduce) return;
    clock.set(withRepeat(withTiming(1, { duration: 24000, easing: Easing.linear }), -1));
  }, [clock, reduce]);
  useEffect(() => () => clearTimeout(timer.current), []);

  const later = (ms: number, fn: () => void) => {
    clearTimeout(timer.current);
    timer.current = setTimeout(fn, ms);
  };

  /** Counts a breath. Returns true when it was the last one. */
  const countBreath = () => {
    const next = breaths + 1;
    setBreaths(next);
    if (next < BREATHS) return false;
    setStep('ready');
    // Leave a moment to see the whole brain lit.
    later(2600, () => setFinished(true));
    return true;
  };

  const breatheIn = () => {
    if (breaths >= BREATHS) return;
    // Starting the next breath a little early is fine, once most of the air is out.
    if (step === 'out' && Date.now() - since.current >= MIN_OUT_MS && countBreath()) return;
    since.current = Date.now();
    setStep('in');
    gather.set(withTiming(1, breathe(IN_MS)));
    later(IN_MS, () => setStep('full'));
  };

  const breatheOut = () => {
    if (step !== 'in' && step !== 'full') return;
    const enough = Date.now() - since.current >= MIN_IN_MS;
    since.current = Date.now();
    gather.set(withTiming(0, breathe(enough ? OUT_MS : 1500)));
    setStep(enough ? 'out' : 'short');
    if (!enough) {
      clearTimeout(timer.current);
      return;
    }
    later(OUT_MS, () => {
      if (!countBreath()) setStep('ready');
    });
  };

  const orb = useAnimatedStyle(() => ({
    opacity: 0.12 + gather.get() * 0.5,
    transform: [{ scale: 0.55 + gather.get() * 0.45 }],
  }));

  const again = () => {
    clearTimeout(timer.current);
    gather.set(0);
    setBreaths(0);
    setStep('ready');
    setFinished(false);
  };

  if (finished) {
    return (
      <Screen key="after" back title={t.firefly} subtitle={breaths >= BREATHS ? t.fireflyDone : t.fireflyEarly} compactHero>
        <View style={{ alignItems: 'center' }}>
          <Float>
            <BrainIllustration size={150} />
          </Float>
        </View>
        <MoodCheck onPlayAgain={again} />
      </Screen>
    );
  }

  const complete = breaths >= BREATHS;
  const label = complete
    ? t.fireflyGlow
    : { ready: t.fireflyHold, in: t.breatheIn, full: t.fireflyRelease, out: t.breatheOut, short: t.fireflyLonger }[step];

  return (
    <Screen key="play" back scroll={false} title={t.firefly} compactHero>
      <Pressable
        onPressIn={breatheIn}
        onPressOut={breatheOut}
        accessibilityRole="button"
        accessibilityLabel={t.fireflyHold}
        // Stops the long hold from selecting text or opening a menu in a browser.
        style={{ flex: 1, userSelect: 'none' }}
        onLayout={(e) => setField({ w: e.nativeEvent.layout.width, h: e.nativeEvent.layout.height })}>
        <View pointerEvents="none" style={{ flex: 1, alignItems: 'center', justifyContent: 'center' }}>
          <Animated.View
            style={[
              {
                position: 'absolute',
                width: 230,
                height: 230,
                borderRadius: 115,
                backgroundColor: colors.primary + '44',
                boxShadow: `0 0 60px 20px ${colors.primary}66`,
              },
              orb,
            ]}
          />
          <LitBrain share={breaths / BREATHS} />
          {field.w ? Array.from({ length: FLIES }, (_, i) => <Fly key={i} index={i} w={field.w} h={field.h} gather={gather} clock={clock} />) : null}
        </View>
      </Pressable>
      <View style={{ paddingHorizontal: Spacing.xl, paddingBottom: Spacing.xxl, gap: Spacing.md, alignItems: 'center' }}>
        {/* Room for two lines, so the brain stays still when the instruction changes. */}
        <View style={{ minHeight: 60 * settings.fontScale, justifyContent: 'center' }}>
          <AppText variant="title" color={colors.primary} style={{ textAlign: 'center' }} accessibilityLiveRegion="polite">
            {label}
          </AppText>
        </View>
        <View style={{ flexDirection: 'row', gap: Spacing.sm }} accessible accessibilityLabel={`${t.fireflyBreaths}: ${breaths} / ${BREATHS}`}>
          {Array.from({ length: BREATHS }, (_, i) => (
            <View
              key={i}
              style={{
                width: 9,
                height: 9,
                borderRadius: 5,
                backgroundColor: i < breaths ? colors.primary : colors.tile,
                borderWidth: 1,
                borderColor: i < breaths ? colors.primary : colors.border,
              }}
            />
          ))}
        </View>
        <AppText variant="small" muted style={{ textAlign: 'center' }}>
          {t.fireflySafety}
        </AppText>
        {/* Keeps its space from the start so the play area doesn't jump. */}
        <Button
          title={t.fireflyFinish}
          variant="ghost"
          onPress={() => {
            clearTimeout(timer.current);
            setFinished(true);
          }}
          disabled={!breaths || complete}
          style={{ alignSelf: 'stretch' }}
        />
      </View>
    </Screen>
  );
}

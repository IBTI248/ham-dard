import { useEffect, useRef } from 'react';
import { View } from 'react-native';
import Animated, {
  Easing,
  useAnimatedStyle,
  useReducedMotion,
  useSharedValue,
  withDelay,
  withRepeat,
  withSequence,
  withSpring,
  withTiming,
  type SharedValue,
} from 'react-native-reanimated';

import { EMOTION_META, Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';
import { EMOTIONS, type Emotion, type TrendDay } from '@/lib/types';

import { PressableScale, SPRING } from './motion';
import { AppText, EmotionIcon, IconTile } from './ui';

const q = (ms: number) => ({ duration: ms, easing: Easing.inOut(Easing.quad) });

/** Each feeling reacts in its own way when picked. */
function react(e: Emotion, v: { y: SharedValue<number>; x: SharedValue<number>; r: SharedValue<number>; sx: SharedValue<number>; sy: SharedValue<number> }) {
  switch (e) {
    case 'happy': // little jump for joy
      v.y.set(withSequence(withTiming(-12, q(160)), withSpring(0, { damping: 6, stiffness: 260 })));
      v.sx.set(withSequence(withTiming(1.15, q(160)), withSpring(1, SPRING)));
      v.sy.set(withSequence(withTiming(1.15, q(160)), withSpring(1, SPRING)));
      break;
    case 'okay': // calm nod
      v.r.set(withSequence(withTiming(10, q(150)), withTiming(-8, q(200)), withSpring(0, SPRING)));
      break;
    case 'sad': // droops down, slowly comes back
      v.y.set(withSequence(withTiming(5, q(300)), withDelay(250, withTiming(0, q(500)))));
      v.sx.set(withSequence(withTiming(0.92, q(300)), withDelay(250, withTiming(1, q(500)))));
      v.sy.set(withSequence(withTiming(0.92, q(300)), withDelay(250, withTiming(1, q(500)))));
      break;
    case 'anxious': // quick tremble
      v.x.set(withSequence(...[2, -2, 2, -2, 1.5, -1.5, 1, 0].map((d) => withTiming(d, { duration: 45 }))));
      break;
    case 'angry': // shakes its head
      v.r.set(withSequence(...[-14, 14, -12, 12, -6, 0].map((d) => withTiming(d, { duration: 60 }))));
      v.sx.set(withSequence(withTiming(1.12, q(120)), withDelay(200, withSpring(1, SPRING))));
      v.sy.set(withSequence(withTiming(1.12, q(120)), withDelay(200, withSpring(1, SPRING))));
      break;
    case 'stressed': // squished, then pops back
      v.sx.set(withSequence(withTiming(1.18, q(140)), withSpring(1, { damping: 5, stiffness: 240 })));
      v.sy.set(withSequence(withTiming(0.8, q(140)), withSpring(1, { damping: 5, stiffness: 240 })));
      break;
    case 'lonely': // slow sway
      v.r.set(withSequence(withTiming(-10, q(350)), withTiming(8, q(450)), withTiming(0, q(350))));
      v.x.set(withSequence(withTiming(-3, q(350)), withTiming(2, q(450)), withTiming(0, q(350))));
      break;
    case 'hopeless': // sinks a little
      v.y.set(withSequence(withTiming(6, q(450)), withDelay(200, withTiming(0, q(600)))));
      v.r.set(withSequence(withTiming(-6, q(450)), withDelay(200, withTiming(0, q(600)))));
      break;
  }
}

/** Mood face that bobs gently on its own and reacts when picked. */
export function MoodFace({ emotion, index = 0, selected, size = 30 }: { emotion: Emotion; index?: number; selected?: boolean; size?: number }) {
  const { colors } = useApp();
  const reduce = useReducedMotion();
  const idle = useSharedValue(0);
  const y = useSharedValue(0);
  const x = useSharedValue(0);
  const r = useSharedValue(0);
  const sx = useSharedValue(1);
  const sy = useSharedValue(1);
  const first = useRef(true);

  useEffect(() => {
    if (reduce) return;
    // Offset each face so the row ripples instead of moving in lockstep.
    idle.set(withDelay(index * 220, withRepeat(withTiming(1, { duration: 1800, easing: Easing.inOut(Easing.sin) }), -1, true)));
  }, [idle, index, reduce]);

  useEffect(() => {
    if (first.current) {
      first.current = false;
      return;
    }
    if (selected && !reduce) react(emotion, { y, x, r, sx, sy });
  }, [selected, emotion, reduce, y, x, r, sx, sy]);

  const anim = useAnimatedStyle(() => ({
    transform: [
      { translateY: y.get() - idle.get() * 2.5 },
      { translateX: x.get() },
      { rotate: `${r.get() + (idle.get() - 0.5) * 6}deg` },
      { scaleX: sx.get() },
      { scaleY: sy.get() },
    ],
  }));
  return (
    <Animated.View style={anim}>
      <EmotionIcon emotion={emotion} size={size} color={selected ? colors.primary : colors.text} />
    </Animated.View>
  );
}

/** Eight-category emotion picker (FR-14): line-face tiles, 4 per row. */
export function EmotionPicker({ value, onChange }: { value: Emotion | null; onChange: (e: Emotion) => void }) {
  const { colors, emotionLabel } = useApp();
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', rowGap: Spacing.lg }}>
      {EMOTIONS.map((e, i) => {
        const selected = value === e;
        return (
          <PressableScale
            key={e}
            onPress={() => onChange(e)}
            accessibilityRole="radio"
            accessibilityState={{ checked: selected }}
            accessibilityLabel={emotionLabel[e]}
            scaleTo={0.88}
            style={{ width: '25%', alignItems: 'center', gap: Spacing.sm }}>
            <IconTile selected={selected}>
              <MoodFace emotion={e} index={i} selected={selected} />
            </IconTile>
            <AppText variant="small" color={selected ? colors.primary : colors.muted}>
              {emotionLabel[e]}
            </AppText>
          </PressableScale>
        );
      })}
    </View>
  );
}

/** Intensity 1–5. */
export function IntensityPicker({ value, onChange, color }: { value: number; onChange: (n: number) => void; color: string }) {
  const { colors } = useApp();
  return (
    <View style={{ flexDirection: 'row', gap: Spacing.sm }}>
      {[1, 2, 3, 4, 5].map((n) => {
        const selected = n === value;
        return (
          <PressableScale
            key={n}
            onPress={() => onChange(n)}
            accessibilityRole="radio"
            accessibilityState={{ checked: selected }}
            accessibilityLabel={`${n} / 5`}
            style={{
              flex: 1,
              height: 46,
              borderRadius: 14,
              alignItems: 'center',
              justifyContent: 'center',
              backgroundColor: n <= value ? color + '26' : colors.tile,
              borderWidth: 1,
              borderColor: n <= value ? color : colors.border,
            }}>
            <AppText variant="label" color={n <= value ? colors.text : colors.muted}>
              {n}
            </AppText>
          </PressableScale>
        );
      })}
    </View>
  );
}

function Bar({ index, height, color }: { index: number; height: number; color: string }) {
  const h = useSharedValue(3);
  const reduce = useReducedMotion();
  useEffect(() => {
    h.set(reduce ? height : withDelay(index * 18, withTiming(height, { duration: 600, easing: Easing.out(Easing.cubic) })));
  }, [h, height, index, reduce]);
  const anim = useAnimatedStyle(() => ({ height: h.get() }));
  return <Animated.View style={[{ flex: 1, borderRadius: 3, backgroundColor: color }, anim]} />;
}

/** 30-day bar chart (FR-15): bar height = average intensity, colour = dominant emotion. */
export function MoodChart({ days, height = 110 }: { days: TrendDay[]; height?: number }) {
  const { colors, emotionLabel } = useApp();
  const used = new Set(days.map((d) => d.dominant_emotion).filter(Boolean) as Emotion[]);
  return (
    <View style={{ gap: Spacing.sm }}>
      <View
        style={{ flexDirection: 'row', alignItems: 'flex-end', height, gap: 2 }}
        accessibilityLabel={days
          .filter((d) => d.count)
          .map((d) => `${d.date}: ${d.dominant_emotion ? emotionLabel[d.dominant_emotion] : ''}`)
          .join(', ')}>
        {days.map((d, i) => (
          <Bar
            key={d.date}
            index={i}
            height={d.avg_intensity ? (d.avg_intensity / 5) * height : 3}
            color={d.dominant_emotion ? EMOTION_META[d.dominant_emotion].color : colors.border}
          />
        ))}
      </View>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: Spacing.md }}>
        {[...used].map((e) => (
          <View key={e} style={{ flexDirection: 'row', alignItems: 'center', gap: 4 }}>
            <View style={{ width: 10, height: 10, borderRadius: 5, backgroundColor: EMOTION_META[e].color }} />
            <AppText variant="small" muted>
              {emotionLabel[e]}
            </AppText>
          </View>
        ))}
      </View>
    </View>
  );
}

// Brain illustration (light-blue line art on a transparent background, assets/images/brain.png)
// with a soft glow behind it, and the faint curved lines used behind every screen.

import { Image } from 'expo-image';
import { useEffect, useState } from 'react';
import { StyleSheet, View, useWindowDimensions } from 'react-native';
import Animated, {
  Easing,
  useAnimatedStyle,
  useReducedMotion,
  useSharedValue,
  withDelay,
  withRepeat,
  withSequence,
  withTiming,
} from 'react-native-reanimated';
import Svg, { Circle, Defs, Path, RadialGradient, Stop } from 'react-native-svg';

import { Colors } from '@/constants/theme';

const BRAIN = require('../../assets/images/brain.png');
const RATIO = 702 / 816; // height / width of the image

/** Hero illustration: the brain over a faint light-blue halo. */
export function BrainIllustration({ size = 190 }: { size?: number }) {
  const h = size * RATIO;
  return (
    <View aria-hidden pointerEvents="none" style={{ width: size, height: h, alignItems: 'center', justifyContent: 'center' }}>
      <Svg width={size * 1.2} height={size * 1.2} viewBox="0 0 100 100" style={{ position: 'absolute' }}>
        <Defs>
          <RadialGradient id="halo" cx="50%" cy="50%" r="50%">
            <Stop offset="0" stopColor={Colors.primary} stopOpacity={0.16} />
            <Stop offset="1" stopColor={Colors.primary} stopOpacity={0} />
          </RadialGradient>
        </Defs>
        <Circle cx={50} cy={50} r={50} fill="url(#halo)" />
      </Svg>
      <Image source={BRAIN} style={{ width: size, height: h, opacity: 0.92 }} contentFit="contain" />
    </View>
  );
}

/** Small brand mark. */
export function BrainMark({ size = 64 }: { size?: number }) {
  return <Image aria-hidden source={BRAIN} style={{ width: size, height: size * RATIO }} contentFit="contain" />;
}

/** Faint sweeping curves behind every screen, like the mockup. They drift very slowly. */
export function BackgroundCurves() {
  const { width, height } = useWindowDimensions();
  const drift = useSharedValue(0);
  const reduce = useReducedMotion();
  useEffect(() => {
    if (reduce) return;
    drift.set(withRepeat(withTiming(1, { duration: 9000, easing: Easing.inOut(Easing.sin) }), -1, true));
  }, [drift, reduce]);
  const anim = useAnimatedStyle(() => ({
    transform: [{ translateX: (drift.get() - 0.5) * 24 }, { translateY: (drift.get() - 0.5) * 12 }],
  }));
  const w = width;
  const h = Math.max(height, 700);
  return (
    <>
    <Animated.View aria-hidden pointerEvents="none" style={[StyleSheet.absoluteFill, anim]}>
      <Svg width={w} height={h}>
        <Path
          d={`M${w * 0.25} ${h * 0.22} C${w * 0.55} ${h * 0.12} ${w * 0.75} ${h * 0.1} ${w * 0.95} 0`}
          stroke={Colors.secondary}
          strokeOpacity={0.22}
          strokeWidth={1}
          fill="none"
        />
        <Path
          d={`M${w * 0.5} ${h * 0.45} C${w * 0.7} ${h * 0.36} ${w * 0.85} ${h * 0.35} ${w} ${h * 0.34}`}
          stroke={Colors.secondary}
          strokeOpacity={0.18}
          strokeWidth={1}
          fill="none"
        />
        <Path
          d={`M0 ${h * 0.92} C${w * 0.3} ${h * 0.84} ${w * 0.6} ${h * 0.8} ${w} ${h * 0.76}`}
          stroke={Colors.secondary}
          strokeOpacity={0.14}
          strokeWidth={1}
          fill="none"
        />
      </Svg>
    </Animated.View>
    {reduce ? null : <Fireflies width={w} height={h} />}
    </>
  );
}

const FIREFLY_COUNT = 7;

function Firefly({ width, height }: { width: number; height: number }) {
  // Random home spot, path and timing, picked once so it doesn't jump on re-render.
  const [cfg] = useState(() => {
    const rnd = (a: number, b: number) => a + Math.random() * (b - a);
    return {
      left: rnd(0.05, 0.95),
      top: rnd(0.08, 0.9),
      size: rnd(2.5, 4.5),
      path: [0, 1, 2].map(() => ({ x: rnd(-40, 40), y: rnd(-50, 30), ms: rnd(5000, 9000) })),
      glowMs: rnd(1800, 3400),
      delay: rnd(0, 3000),
    };
  });
  const x = useSharedValue(0);
  const y = useSharedValue(0);
  const glow = useSharedValue(0);
  useEffect(() => {
    const ease = Easing.inOut(Easing.sin);
    x.set(withRepeat(withSequence(...cfg.path.map((p) => withTiming(p.x, { duration: p.ms, easing: ease })), withTiming(0, { duration: 7000, easing: ease })), -1));
    y.set(withRepeat(withSequence(...cfg.path.map((p) => withTiming(p.y, { duration: p.ms, easing: ease })), withTiming(0, { duration: 7000, easing: ease })), -1));
    glow.set(withDelay(cfg.delay, withRepeat(withTiming(1, { duration: cfg.glowMs, easing: ease }), -1, true)));
  }, [x, y, glow, cfg]);
  const anim = useAnimatedStyle(() => ({
    opacity: 0.08 + glow.get() * 0.62,
    transform: [{ translateX: x.get() }, { translateY: y.get() }, { scale: 0.8 + glow.get() * 0.3 }],
  }));
  return (
    <Animated.View
      style={[
        {
          position: 'absolute',
          left: cfg.left * width,
          top: cfg.top * height,
          width: cfg.size,
          height: cfg.size,
          borderRadius: cfg.size,
          backgroundColor: Colors.gradientEnd,
          boxShadow: `0 0 ${cfg.size * 3}px ${cfg.size}px ${Colors.primary}88`,
        },
        anim,
      ]}
    />
  );
}

/** A few soft light-blue fireflies drifting and twinkling behind the content. */
export function Fireflies({ width, height }: { width: number; height: number }) {
  return (
    <View aria-hidden pointerEvents="none" style={StyleSheet.absoluteFill}>
      {Array.from({ length: FIREFLY_COUNT }, (_, i) => (
        <Firefly key={i} width={width} height={height} />
      ))}
    </View>
  );
}

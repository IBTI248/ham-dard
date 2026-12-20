// Shared motion: calm, springy, and switched off when the phone's "Reduce motion" setting is on.

import { useFocusEffect } from 'expo-router';
import { Children, isValidElement, useCallback, useEffect, type ReactNode } from 'react';
import { LinearGradient } from 'expo-linear-gradient';
import { Pressable, StyleSheet, View, type PressableProps, type StyleProp, type ViewStyle } from 'react-native';
import Animated, {
  Easing,
  interpolate,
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

export const SPRING = { damping: 15, stiffness: 220, mass: 0.6 };
const AnimatedPressable = Animated.createAnimatedComponent(Pressable);

/** Pressable that gently shrinks while held and springs back on release. */
export function PressableScale({
  style,
  scaleTo = 0.95,
  onPressIn,
  onPressOut,
  ...rest
}: Omit<PressableProps, 'style'> & { style?: StyleProp<ViewStyle>; scaleTo?: number }) {
  const scale = useSharedValue(1);
  const anim = useAnimatedStyle(() => ({ transform: [{ scale: scale.get() }] }));
  return (
    <AnimatedPressable
      {...rest}
      onPressIn={(e) => {
        scale.set(withSpring(scaleTo, SPRING));
        onPressIn?.(e);
      }}
      onPressOut={(e) => {
        scale.set(withSpring(1, SPRING));
        onPressOut?.(e);
      }}
      style={[style, anim]}
    />
  );
}

function StaggerItem({ index, progress, children }: { index: number; progress: SharedValue<number>; children: ReactNode }) {
  // Each item fades and rises over its own slice of the shared 0 -> 1 timeline.
  const start = Math.min(index * 0.09, 0.55);
  const anim = useAnimatedStyle(() => {
    const p = interpolate(progress.get(), [start, start + 0.45], [0, 1], 'clamp');
    return { opacity: p, transform: [{ translateY: (1 - p) * 18 }, { scale: 0.98 + p * 0.02 }] };
  });
  return <Animated.View style={anim}>{children}</Animated.View>;
}

/** Fades and lifts each child in, one after another, every time the screen comes into focus. */
export function Stagger({ children, offset = 0 }: { children: ReactNode; offset?: number }) {
  const progress = useSharedValue(0);
  const reduce = useReducedMotion();
  useFocusEffect(
    useCallback(() => {
      if (reduce) {
        progress.set(1);
        return;
      }
      progress.set(0);
      // Start on the next frame, after the first (heavy) render, so the fade isn't skipped.
      const id = requestAnimationFrame(() =>
        progress.set(withTiming(1, { duration: 900, easing: Easing.out(Easing.cubic) })),
      );
      return () => cancelAnimationFrame(id);
    }, [progress, reduce]),
  );
  return (
    <>
      {Children.toArray(children).map((child, i) => (
        <StaggerItem key={isValidElement(child) && child.key != null ? child.key : i} index={i + offset} progress={progress}>
          {child}
        </StaggerItem>
      ))}
    </>
  );
}

/** Slow up-and-down bob, for illustrations and empty states. */
export function Float({ children, distance = 6, duration = 2600, style }: { children: ReactNode; distance?: number; duration?: number; style?: StyleProp<ViewStyle> }) {
  const y = useSharedValue(0);
  const reduce = useReducedMotion();
  useEffect(() => {
    if (reduce) return;
    y.set(withRepeat(withTiming(1, { duration, easing: Easing.inOut(Easing.sin) }), -1, true));
  }, [y, reduce, duration]);
  const anim = useAnimatedStyle(() => ({ transform: [{ translateY: -y.get() * distance }] }));
  return <Animated.View style={[style, anim]}>{children}</Animated.View>;
}

/** Soft glow that slowly breathes in and out (opacity + scale). */
export function Pulse({ children, style, min = 0.55, duration = 3200 }: { children?: ReactNode; style?: StyleProp<ViewStyle>; min?: number; duration?: number }) {
  const p = useSharedValue(0);
  const reduce = useReducedMotion();
  useEffect(() => {
    if (reduce) return;
    p.set(withRepeat(withTiming(1, { duration, easing: Easing.inOut(Easing.sin) }), -1, true));
  }, [p, reduce, duration]);
  const anim = useAnimatedStyle(() => ({
    opacity: min + (1 - min) * p.get(),
    transform: [{ scale: 0.96 + p.get() * 0.06 }],
  }));
  return <Animated.View style={[style, anim]}>{children}</Animated.View>;
}

function Dot({ index, color }: { index: number; color: string }) {
  const y = useSharedValue(0);
  useEffect(() => {
    y.set(
      withDelay(
        index * 140,
        withRepeat(
          withSequence(
            withTiming(1, { duration: 320, easing: Easing.out(Easing.quad) }),
            withTiming(0, { duration: 320, easing: Easing.in(Easing.quad) }),
            withTiming(0, { duration: 280 }),
          ),
          -1,
        ),
      ),
    );
  }, [y, index]);
  const anim = useAnimatedStyle(() => ({ opacity: 0.4 + y.get() * 0.6, transform: [{ translateY: -y.get() * 5 }] }));
  return <Animated.View style={[{ width: 8, height: 8, borderRadius: 4, backgroundColor: color }, anim]} />;
}

/** Three bouncing dots: "the bot is typing". */
export function TypingDots({ color }: { color: string }) {
  return (
    <View style={{ flexDirection: 'row', gap: 5, paddingVertical: 6 }}>
      {[0, 1, 2].map((i) => (
        <Dot key={i} index={i} color={color} />
      ))}
    </View>
  );
}

/** Soft halo that slowly breathes around a pill button (sits behind it). */
export function ButtonGlow({ color, radius = 999 }: { color: string; radius?: number }) {
  const p = useSharedValue(0);
  const reduce = useReducedMotion();
  useEffect(() => {
    if (reduce) return;
    p.set(withRepeat(withTiming(1, { duration: 2800, easing: Easing.inOut(Easing.sin) }), -1, true));
  }, [p, reduce]);
  const anim = useAnimatedStyle(() => ({ opacity: 0.35 + p.get() * 0.45 }));
  return (
    <Animated.View
      pointerEvents="none"
      style={[
        StyleSheet.absoluteFill,
        { borderRadius: radius, backgroundColor: color, boxShadow: `0 0 18px 1px ${color}` },
        anim,
      ]}
    />
  );
}

/** A faint band of light that sweeps across its parent every few seconds (parent needs overflow hidden). */
export function Shimmer({ width, every = 4200 }: { width: number; every?: number }) {
  const x = useSharedValue(0);
  const reduce = useReducedMotion();
  useEffect(() => {
    if (reduce || !width) return;
    x.set(
      withRepeat(
        withSequence(withDelay(every - 1100, withTiming(1, { duration: 1100, easing: Easing.inOut(Easing.quad) })), withTiming(0, { duration: 0 })),
        -1,
      ),
    );
  }, [x, reduce, width, every]);
  const band = 70;
  const anim = useAnimatedStyle(() => ({
    transform: [{ translateX: -band + x.get() * (width + band * 2) }, { skewX: '-20deg' }],
  }));
  if (!width) return null;
  return (
    <Animated.View pointerEvents="none" style={[{ position: 'absolute', top: 0, bottom: 0, left: 0, width: band }, anim]}>
      <LinearGradient
        colors={['rgba(255,255,255,0)', 'rgba(255,255,255,0.38)', 'rgba(255,255,255,0)']}
        start={{ x: 0, y: 0.5 }}
        end={{ x: 1, y: 0.5 }}
        style={StyleSheet.absoluteFill}
      />
    </Animated.View>
  );
}

/** Very faint light-blue edge that slowly brightens and fades on a card. Each card starts at its own point. */
export function CardGlow({ color, radius }: { color: string; radius: number }) {
  const p = useSharedValue(0);
  const reduce = useReducedMotion();
  useEffect(() => {
    if (reduce) return;
    // Random phase so the cards on a screen don't all pulse together.
    const delay = Math.floor(Math.random() * 3000);
    p.set(withDelay(delay, withRepeat(withTiming(1, { duration: 4200, easing: Easing.inOut(Easing.sin) }), -1, true)));
  }, [p, reduce]);
  const anim = useAnimatedStyle(() => ({ opacity: p.get() * 0.45 }));
  return (
    <Animated.View
      pointerEvents="none"
      style={[
        { position: 'absolute', top: -1, left: -1, right: -1, bottom: -1, borderRadius: radius, borderWidth: 1, borderColor: color },
        anim,
      ]}
    />
  );
}

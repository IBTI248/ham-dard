// Animated launch screen, shown once on cold start right after the native splash hides.
// It starts identical to the native splash (logo centred on #0B0F14), so the hand-off is invisible,
// then the logo glows and rises, the name and motto fade in, and the whole thing fades into the app.

import { Image } from 'expo-image';
import { useEffect, useState } from 'react';
import { StyleSheet, Text, View, useWindowDimensions } from 'react-native';
import Animated, {
  Easing,
  useAnimatedStyle,
  useReducedMotion,
  useSharedValue,
  withDelay,
  withRepeat,
  withTiming,
} from 'react-native-reanimated';
import Svg, { Circle, Defs, LinearGradient as SvgGradient, Path, RadialGradient, Stop } from 'react-native-svg';

import { Colors } from '@/constants/theme';
import { useApp } from '@/context/app-context';

import { Fireflies } from './brain';

const LOGO = require('../../assets/images/logo.png');
const LOGO_SIZE = 220; // must match imageWidth of expo-splash-screen in app.json
const RISE = 96; // how far the logo moves up to make room for the text
const SHOW_MS = 2100;
const FADE_MS = 450;

/** Soft waves in the app's own blues: muted-blue fills that fade out, thin light-blue edge lines. */
function Waves({ width, height }: { width: number; height: number }) {
  const w = width;
  const h = height;
  const topEdge = `M${w * 0.62} 0 C${w * 0.46} ${h * 0.09} ${w * 0.3} ${h * 0.13} ${w * 0.14} ${h * 0.16} C${w * 0.07} ${h * 0.175} ${w * 0.02} ${h * 0.2} 0 ${h * 0.23}`;
  const topEdge2 = `M${w * 0.42} 0 C${w * 0.32} ${h * 0.05} ${w * 0.18} ${h * 0.08} 0 ${h * 0.12}`;
  const bottomEdge = `M0 ${h * 0.85} C${w * 0.26} ${h * 0.79} ${w * 0.56} ${h * 0.91} ${w} ${h * 0.8}`;
  const bottomEdge2 = `M0 ${h * 0.92} C${w * 0.32} ${h * 0.86} ${w * 0.64} ${h * 0.97} ${w} ${h * 0.88}`;
  return (
    <Svg width={w} height={h} style={StyleSheet.absoluteFill}>
      <Defs>
        <SvgGradient id="fillTop" x1="0" y1="0" x2="0.9" y2="1">
          <Stop offset="0" stopColor={Colors.secondary} stopOpacity={0.3} />
          <Stop offset="1" stopColor={Colors.secondary} stopOpacity={0} />
        </SvgGradient>
        <SvgGradient id="fillBottom" x1="0" y1="1" x2="0" y2="0">
          <Stop offset="0" stopColor={Colors.secondary} stopOpacity={0.32} />
          <Stop offset="1" stopColor={Colors.secondary} stopOpacity={0} />
        </SvgGradient>
        {/* Lines brighten in the middle and fade out at both ends, like the curves behind every screen. */}
        <SvgGradient id="lineFade" x1="0" y1="0" x2="1" y2="0">
          <Stop offset="0" stopColor={Colors.primary} stopOpacity={0} />
          <Stop offset="0.5" stopColor={Colors.primary} stopOpacity={0.45} />
          <Stop offset="1" stopColor={Colors.primary} stopOpacity={0} />
        </SvgGradient>
      </Defs>
      {/* Top-left */}
      <Path d={`${topEdge} V0 Z`} fill="url(#fillTop)" />
      <Path d={`${topEdge2} V0 Z`} fill="url(#fillTop)" opacity={0.6} />
      <Path d={topEdge} stroke="url(#lineFade)" strokeWidth={1.2} fill="none" />
      <Path d={topEdge2} stroke="url(#lineFade)" strokeWidth={1} fill="none" opacity={0.7} />
      {/* Bottom */}
      <Path d={`${bottomEdge} V${h} H0 Z`} fill="url(#fillBottom)" />
      <Path d={`${bottomEdge2} V${h} H0 Z`} fill="url(#fillBottom)" opacity={0.7} />
      <Path d={bottomEdge} stroke="url(#lineFade)" strokeWidth={1.2} fill="none" />
      <Path d={bottomEdge2} stroke="url(#lineFade)" strokeWidth={1} fill="none" opacity={0.7} />
    </Svg>
  );
}

/** Light-blue loading ring with a glow: layered strokes for the glow, plus a soft halo that breathes. */
function Spinner() {
  const reduce = useReducedMotion();
  const r = useSharedValue(0);
  const pulse = useSharedValue(0);
  useEffect(() => {
    r.set(withRepeat(withTiming(1, { duration: 1000, easing: Easing.linear }), -1));
    if (!reduce) pulse.set(withRepeat(withTiming(1, { duration: 1200, easing: Easing.inOut(Easing.sin) }), -1, true));
  }, [r, pulse, reduce]);
  const spin = useAnimatedStyle(() => ({ transform: [{ rotate: `${r.get() * 360}deg` }] }));
  const halo = useAnimatedStyle(() => ({ opacity: 0.5 + pulse.get() * 0.5, transform: [{ scale: 0.9 + pulse.get() * 0.15 }] }));
  const R = 13;
  const C = 2 * Math.PI * R;
  const arc = (width: number, opacity: number, color: string) => (
    <Circle
      cx={20}
      cy={20}
      r={R}
      stroke={color}
      strokeOpacity={opacity}
      strokeWidth={width}
      strokeLinecap="round"
      strokeDasharray={`${C * 0.3} ${C}`}
      fill="none"
    />
  );
  return (
    <View style={{ width: 40, height: 40, alignItems: 'center', justifyContent: 'center' }}>
      <Animated.View
        style={[
          {
            position: 'absolute',
            width: 30,
            height: 30,
            borderRadius: 15,
            boxShadow: `0 0 18px 4px ${Colors.primary}40`,
          },
          halo,
        ]}
      />
      <Animated.View style={spin}>
        <Svg width={40} height={40} viewBox="0 0 40 40">
          <Circle cx={20} cy={20} r={R} stroke={Colors.secondary} strokeOpacity={0.22} strokeWidth={2.5} fill="none" />
          {arc(9, 0.12, Colors.primary)}
          {arc(5.5, 0.28, Colors.primary)}
          {arc(2.6, 1, Colors.gradientEnd)}
        </Svg>
      </Animated.View>
    </View>
  );
}

export function AnimatedSplash({ onDone }: { onDone: () => void }) {
  const { t } = useApp();
  // Use the overlay's real size: on Android (edge-to-edge) the window height leaves out the
  // navigation bar, which left an empty dark strip under the bottom waves.
  const win = useWindowDimensions();
  const [size, setSize] = useState({ width: win.width, height: win.height });
  const { width, height } = size;
  const reduce = useReducedMotion();

  const rise = useSharedValue(0); // logo moves up, text appears
  const glow = useSharedValue(0); // halo breathing
  const scene = useSharedValue(0); // waves and fireflies fade in
  const out = useSharedValue(1); // whole overlay fades out at the end

  useEffect(() => {
    const ease = Easing.out(Easing.cubic);
    rise.set(withDelay(150, withTiming(1, { duration: reduce ? 0 : 750, easing: ease })));
    scene.set(withTiming(1, { duration: reduce ? 0 : 900 }));
    if (!reduce) glow.set(withRepeat(withTiming(1, { duration: 1400, easing: Easing.inOut(Easing.sin) }), -1, true));
    out.set(withDelay(SHOW_MS, withTiming(0, { duration: FADE_MS, easing: Easing.in(Easing.quad) })));
    const id = setTimeout(onDone, SHOW_MS + FADE_MS + 50);
    return () => clearTimeout(id);
  }, [rise, scene, glow, out, reduce, onDone]);

  const rootAnim = useAnimatedStyle(() => ({ opacity: out.get() }));
  const sceneAnim = useAnimatedStyle(() => ({ opacity: scene.get() }));
  const logoAnim = useAnimatedStyle(() => ({
    transform: [{ translateY: -RISE * rise.get() }, { scale: 1 - 0.06 * rise.get() + 0.02 * glow.get() }],
  }));
  const haloAnim = useAnimatedStyle(() => ({
    opacity: 0.55 + glow.get() * 0.45,
    transform: [{ translateY: -RISE * rise.get() }, { scale: 0.92 + glow.get() * 0.12 }],
  }));
  const textAnim = useAnimatedStyle(() => {
    const p = Math.max(0, (rise.get() - 0.35) / 0.65);
    return { opacity: p, transform: [{ translateY: 16 * (1 - p) }] };
  });

  return (
    <Animated.View
      style={[StyleSheet.absoluteFill, styles.root, rootAnim]}
      pointerEvents="none"
      onLayout={(e) => {
        const { width: w, height: h } = e.nativeEvent.layout;
        if (w && h && (w !== width || h !== height)) setSize({ width: w, height: h });
      }}>
      <Animated.View style={[StyleSheet.absoluteFill, sceneAnim]}>
        <Waves width={width} height={height} />
        {reduce ? null : <Fireflies width={width} height={height} />}
      </Animated.View>

      {/* Halo + logo, starting exactly where the native splash draws the logo */}
      <View style={styles.center}>
        <Animated.View style={[styles.halo, haloAnim]}>
          <Svg width={420} height={420}>
            <Defs>
              <RadialGradient id="halo" cx="50%" cy="50%" r="50%">
                <Stop offset="0" stopColor={Colors.primary} stopOpacity={0.22} />
                <Stop offset="1" stopColor={Colors.primary} stopOpacity={0} />
              </RadialGradient>
            </Defs>
            <Circle cx={210} cy={210} r={210} fill="url(#halo)" />
          </Svg>
        </Animated.View>
        <Animated.View style={logoAnim}>
          <Image source={LOGO} style={{ width: LOGO_SIZE, height: LOGO_SIZE }} contentFit="contain" />
        </Animated.View>
      </View>

      <Animated.View style={[styles.textBlock, { top: height / 2 + LOGO_SIZE / 2 - RISE + 8 }, textAnim]}>
        <Text style={styles.title}>
          Ham-<Text style={{ color: Colors.primary }}>Dard</Text>
        </Text>
        <Text style={styles.motto}>{t.splashMotto}</Text>
        <Text style={styles.subtitle}>{t.tagline}</Text>
        <View style={{ marginTop: 32 }}>
          <Spinner />
        </View>
      </Animated.View>
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  root: { backgroundColor: Colors.background, zIndex: 100 },
  center: { position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, alignItems: 'center', justifyContent: 'center' },
  halo: { position: 'absolute' },
  textBlock: { position: 'absolute', left: 24, right: 24, alignItems: 'center' },
  title: { color: Colors.text, fontSize: 46, lineHeight: 54, fontWeight: '600', letterSpacing: 0.3 },
  motto: { color: Colors.muted, fontSize: 17, letterSpacing: 1.2, marginTop: 8 },
  subtitle: { color: Colors.muted, fontSize: 15, lineHeight: 21, textAlign: 'center', marginTop: 28, opacity: 0.85 },
});

import Ionicons from '@expo/vector-icons/Ionicons';
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { LinearGradient } from 'expo-linear-gradient';
import { router } from 'expo-router';
import { useEffect, useRef, useState, type ComponentProps, type ReactNode } from 'react';
import {
  ActivityIndicator,
  ScrollView,
  StyleSheet,
  Text,
  View,
  type StyleProp,
  type TextProps,
  type TextStyle,
  type ViewStyle,
} from 'react-native';
import Animated, { useAnimatedStyle, useSharedValue, withSequence, withSpring } from 'react-native-reanimated';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { EMOTION_META, Radius, Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';
import type { Emotion } from '@/lib/types';

import { BackgroundCurves, BrainIllustration } from './brain';
import { KeyboardSafeView } from './keyboard-safe-view';
import { ButtonGlow, CardGlow, Float, PressableScale, SPRING, Shimmer, Stagger } from './motion';
import { useQuickExit } from './quick-exit';

type Variant = 'display' | 'title' | 'heading' | 'body' | 'small' | 'label';

const SIZES: Record<Variant, TextStyle> = {
  display: { fontSize: 40, fontWeight: '600', lineHeight: 46, letterSpacing: -0.5 },
  title: { fontSize: 24, fontWeight: '600', lineHeight: 30 },
  heading: { fontSize: 18, fontWeight: '600', lineHeight: 24 },
  body: { fontSize: 16, lineHeight: 23 },
  small: { fontSize: 13, lineHeight: 18 },
  label: { fontSize: 15, fontWeight: '600', lineHeight: 20 },
};

/** Text that follows the palette and the user's text-size setting. */
export function AppText({
  variant = 'body',
  muted,
  color,
  style,
  ...rest
}: TextProps & { variant?: Variant; muted?: boolean; color?: string }) {
  const { colors, settings } = useApp();
  const base = SIZES[variant];
  const scale = settings.fontScale;
  return (
    <Text
      {...rest}
      style={[
        base,
        { color: color ?? (muted ? colors.muted : colors.text) },
        { fontSize: (base.fontSize ?? 16) * scale, lineHeight: (base.lineHeight ?? 22) * scale },
        style,
      ]}
    />
  );
}

/** Top bar: brand (or back arrow) on the left, round quick-exit button on the right. */
export function AppHeader({ back }: { back?: boolean }) {
  const { colors, t } = useApp();
  const quickExit = useQuickExit();
  return (
    <View style={styles.header}>
      {back ? (
        <PressableScale
          scaleTo={0.88}
          onPress={() => (router.canGoBack() ? router.back() : router.replace('/'))}
          accessibilityRole="button"
          accessibilityLabel={t.back}
          style={[styles.roundBtn, { backgroundColor: colors.card, borderColor: colors.border }]}>
          <Ionicons name="arrow-back" size={20} color={colors.text} />
        </PressableScale>
      ) : (
        <AppText variant="title" color={colors.primary} style={{ fontWeight: '500' }}>
          {t.appName}.
        </AppText>
      )}
      <PressableScale
        scaleTo={0.88}
        onPress={quickExit}
        accessibilityRole="button"
        accessibilityLabel={t.quickExit}
        hitSlop={8}
        style={[styles.roundBtn, { backgroundColor: colors.card, borderColor: colors.border }]}>
        <Ionicons name="close" size={22} color={colors.text} />
      </PressableScale>
    </View>
  );
}

/** Two-tone hero title: last word in light blue, optional subtitle, brain on the right. */
export function Hero({
  title,
  subtitle,
  brainSize = 0,
  compact,
}: {
  title: string;
  subtitle?: string;
  brainSize?: number;
  compact?: boolean;
}) {
  const { colors } = useApp();
  const words = title.trim().split(/\s+/);
  const last = words.pop() ?? '';
  const first = words.join(' ');
  const variant = compact ? 'title' : 'display';
  return (
    <View style={[styles.hero, compact && { minHeight: 0, marginBottom: Spacing.sm }]}>
      {brainSize ? (
        <View style={[styles.heroBrain, { right: -brainSize * 0.12 }]}>
          <Float distance={7} duration={3000}>
            <BrainIllustration size={brainSize} />
          </Float>
        </View>
      ) : null}
      <View style={{ maxWidth: brainSize ? '68%' : '100%', gap: Spacing.xs }}>
        <AppText variant={variant}>
          {first ? `${first}\n` : ''}
          <AppText variant={variant} color={colors.primary}>
            {last}
          </AppText>
        </AppText>
        {subtitle ? <AppText muted style={{ fontSize: 17 }}>{subtitle}</AppText> : null}
      </View>
    </View>
  );
}

type ScreenProps = {
  children: ReactNode;
  scroll?: boolean;
  back?: boolean;
  title?: string;
  subtitle?: string;
  brainSize?: number;
  compactHero?: boolean;
  style?: StyleProp<ViewStyle>;
};

/** Every screen: background curves, header, optional hero, then content. */
export function Screen({ children, scroll = true, back, title, subtitle, brainSize, compactHero, style }: ScreenProps) {
  const { colors } = useApp();
  const insets = useSafeAreaInsets();
  return (
    <View style={[styles.flex, { backgroundColor: colors.background, paddingTop: insets.top }]}>
      <BackgroundCurves />
      {scroll ? (
        // Keeps text fields (gratitude, account) above the keyboard on Android and iOS.
        <KeyboardSafeView>
          <ScrollView
            contentContainerStyle={[styles.screenPad, style]}
            keyboardShouldPersistTaps="handled">
            <AppHeader back={back} />
            {/* Hero and cards drift up one after another each time the screen opens. */}
            <Stagger>
              {title ? <Hero title={title} subtitle={subtitle} brainSize={brainSize} compact={compactHero} /> : null}
              {children}
            </Stagger>
          </ScrollView>
        </KeyboardSafeView>
      ) : (
        <View style={[styles.flex, style]}>
          <View style={{ paddingHorizontal: Spacing.xl }}>
            <AppHeader back={back} />
            {title ? (
              <Stagger>
                <Hero title={title} subtitle={subtitle} brainSize={brainSize} compact={compactHero} />
              </Stagger>
            ) : null}
          </View>
          {children}
        </View>
      )}
    </View>
  );
}

export function Card({ children, style, alt }: { children: ReactNode; style?: StyleProp<ViewStyle>; alt?: boolean }) {
  const { colors } = useApp();
  return (
    <View
      style={[
        styles.card,
        { backgroundColor: alt ? colors.cardAlt : colors.glass, borderColor: colors.border },
        style,
      ]}>
      <CardGlow color={colors.primary} radius={Radius.xl} />
      {children}
    </View>
  );
}

/** Light-blue gradient pill: the one main action on a screen. */
export function GradientButton({
  title,
  onPress,
  icon = 'arrow-forward',
  disabled,
  loading,
  style,
}: {
  title: string;
  onPress: () => void;
  icon?: ComponentProps<typeof Ionicons>['name'] | null;
  disabled?: boolean;
  loading?: boolean;
  style?: StyleProp<ViewStyle>;
}) {
  const { colors } = useApp();
  const [width, setWidth] = useState(0);
  const live = !disabled && !loading;
  return (
    <PressableScale
      accessibilityRole="button"
      accessibilityState={{ disabled: disabled || loading }}
      onPress={onPress}
      disabled={disabled || loading}
      style={[{ opacity: disabled ? 0.45 : 1 }, style]}>
      {live ? <ButtonGlow color={colors.gradientStart} /> : null}
      <LinearGradient
        colors={[colors.gradientStart, colors.gradientEnd]}
        start={{ x: 0, y: 0.5 }}
        end={{ x: 1, y: 0.5 }}
        onLayout={(e) => setWidth(e.nativeEvent.layout.width)}
        style={[styles.gradient, { overflow: 'hidden' }]}>
        {live ? <Shimmer width={width} /> : null}
        {loading ? (
          <ActivityIndicator color={colors.primaryText} />
        ) : (
          <>
            <AppText variant="label" color={colors.primaryText} style={{ fontSize: 17 }}>
              {title}
            </AppText>
            {icon ? <Ionicons name={icon} size={20} color={colors.primaryText} /> : null}
          </>
        )}
      </LinearGradient>
    </PressableScale>
  );
}

export function Button({
  title,
  onPress,
  variant = 'primary',
  disabled,
  loading,
  style,
  accessibilityHint,
}: {
  title: string;
  onPress: () => void;
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger';
  disabled?: boolean;
  loading?: boolean;
  style?: StyleProp<ViewStyle>;
  accessibilityHint?: string;
}) {
  const { colors } = useApp();
  if (variant === 'primary') {
    return <GradientButton title={title} onPress={onPress} disabled={disabled} loading={loading} icon={null} style={style} />;
  }
  const bg = { secondary: colors.tile, ghost: 'transparent', danger: colors.dangerBg }[variant];
  const fg = { secondary: colors.text, ghost: colors.muted, danger: colors.danger }[variant];
  const border = { secondary: colors.border, ghost: colors.border, danger: colors.danger }[variant];
  return (
    <PressableScale
      accessibilityRole="button"
      accessibilityHint={accessibilityHint}
      accessibilityState={{ disabled: disabled || loading }}
      onPress={onPress}
      disabled={disabled || loading}
      style={[
        styles.button,
        { backgroundColor: bg, borderWidth: 1, borderColor: border, opacity: disabled ? 0.45 : 1 },
        style,
      ]}>
      {loading ? <ActivityIndicator color={fg} /> : <AppText variant="label" color={fg}>{title}</AppText>}
    </PressableScale>
  );
}

export function Chip({
  label,
  selected,
  onPress,
  color,
}: {
  label: string;
  selected: boolean;
  onPress: () => void;
  color?: string;
}) {
  const { colors } = useApp();
  const active = color ?? colors.primary;
  return (
    <PressableScale
      accessibilityRole="button"
      accessibilityState={{ selected }}
      onPress={onPress}
      scaleTo={0.92}
      style={[
        styles.chip,
        { borderColor: selected ? active : colors.border, backgroundColor: selected ? active + '1F' : colors.tile },
      ]}>
      <AppText variant="small" color={selected ? colors.primary : colors.muted} style={{ fontWeight: '600' }}>
        {label}
      </AppText>
    </PressableScale>
  );
}

/** Rounded-square icon tile used inside cards (mood faces, tool icons). */
export function IconTile({
  children,
  selected,
  size = 54,
}: {
  children: ReactNode;
  selected?: boolean;
  size?: number;
}) {
  const { colors } = useApp();
  // Pops briefly when it becomes the selected one.
  const scale = useSharedValue(1);
  const first = useRef(true);
  useEffect(() => {
    if (first.current) {
      first.current = false;
      return;
    }
    if (selected) scale.set(withSequence(withSpring(1.14, SPRING), withSpring(1, SPRING)));
  }, [selected, scale]);
  const anim = useAnimatedStyle(() => ({ transform: [{ scale: scale.get() }] }));
  return (
    <Animated.View
      style={[anim, {
        width: size,
        height: size,
        borderRadius: 16,
        alignItems: 'center',
        justifyContent: 'center',
        backgroundColor: selected ? colors.primary + '22' : colors.tile,
        borderWidth: 1,
        borderColor: selected ? colors.primary : colors.border,
      }]}>
      {children}
    </Animated.View>
  );
}

export function EmotionIcon({ emotion, size = 30, color }: { emotion: Emotion; size?: number; color?: string }) {
  const { colors } = useApp();
  return <MaterialCommunityIcons name={EMOTION_META[emotion].icon} size={size} color={color ?? colors.text} />;
}

export function SectionTitle({ children }: { children: ReactNode }) {
  return (
    <AppText variant="heading" style={{ marginTop: Spacing.lg, marginBottom: Spacing.xs }}>
      {children}
    </AppText>
  );
}

export const styles = StyleSheet.create({
  flex: { flex: 1 },
  screenPad: { paddingHorizontal: Spacing.xl, paddingBottom: Spacing.xxl * 2, gap: Spacing.lg },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingTop: Spacing.lg,
    paddingBottom: Spacing.md,
  },
  roundBtn: {
    width: 48,
    height: 48,
    borderRadius: 24,
    borderWidth: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  hero: { minHeight: 170, justifyContent: 'center', marginBottom: Spacing.md },
  heroBrain: { position: 'absolute', top: -Spacing.lg },
  card: { borderRadius: Radius.xl, borderWidth: 1, padding: Spacing.xl, gap: Spacing.md },
  gradient: {
    minHeight: 56,
    borderRadius: Radius.pill,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: Spacing.sm,
    paddingHorizontal: Spacing.xl,
  },
  button: {
    minHeight: 50,
    borderRadius: Radius.pill,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: Spacing.lg,
  },
  chip: {
    borderWidth: 1,
    borderRadius: Radius.pill,
    paddingHorizontal: Spacing.md + 2,
    paddingVertical: Spacing.sm,
  },
  row: { flexDirection: 'row', alignItems: 'center', gap: Spacing.sm },
  wrap: { flexDirection: 'row', flexWrap: 'wrap', gap: Spacing.sm },
});

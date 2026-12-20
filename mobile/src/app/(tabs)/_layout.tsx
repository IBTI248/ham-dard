import Ionicons from '@expo/vector-icons/Ionicons';
import { LinearGradient } from 'expo-linear-gradient';
import { Tabs } from 'expo-router';
import type { BottomTabBarButtonProps } from 'expo-router/tabs';
import { useEffect, type ComponentProps } from 'react';
import { StyleSheet, View, type ColorValue, type StyleProp, type ViewStyle } from 'react-native';
import Animated, {
  Easing,
  useAnimatedStyle,
  useReducedMotion,
  useSharedValue,
  withRepeat,
  withSequence,
  withSpring,
  withTiming,
} from 'react-native-reanimated';

import { PressableScale, SPRING } from '@/components/motion';
import { Colors } from '@/constants/theme';

import { AppText } from '@/components/ui';
import { useApp } from '@/context/app-context';

type IconName = ComponentProps<typeof Ionicons>['name'];

/** Tab icon that hops and grows a little when picked, with a soft breathing glow behind it while active. */
function BouncyIcon({ name, color, focused }: { name: IconName; color: string; focused: boolean }) {
  const reduce = useReducedMotion();
  const scale = useSharedValue(focused ? 1.1 : 1);
  const lift = useSharedValue(0);
  const on = useSharedValue(focused ? 1 : 0);
  const breathe = useSharedValue(0);
  useEffect(() => {
    scale.set(withSpring(focused ? 1.1 : 1, SPRING));
    on.set(withSpring(focused ? 1 : 0, SPRING));
    if (focused) lift.set(withSequence(withSpring(-5, SPRING), withSpring(0, SPRING)));
  }, [focused, scale, lift, on]);
  useEffect(() => {
    if (reduce) return;
    breathe.set(withRepeat(withTiming(1, { duration: 2400, easing: Easing.inOut(Easing.sin) }), -1, true));
  }, [breathe, reduce]);
  const iconAnim = useAnimatedStyle(() => ({ transform: [{ translateY: lift.get() }, { scale: scale.get() }] }));
  const glowAnim = useAnimatedStyle(() => ({
    opacity: on.get() * (0.6 + breathe.get() * 0.4),
    transform: [{ scale: 0.5 + on.get() * (0.5 + breathe.get() * 0.08) }],
  }));
  return (
    <View style={{ width: 46, height: 34, alignItems: 'center', justifyContent: 'center' }}>
      <Animated.View
        pointerEvents="none"
        style={[
          {
            position: 'absolute',
            width: 46,
            height: 34,
            borderRadius: 17,
            backgroundColor: Colors.primary + '1F',
            boxShadow: `0 0 16px 2px ${Colors.primary}40`,
          },
          glowAnim,
        ]}
      />
      <Animated.View style={iconAnim}>
        <Ionicons name={name} color={color} size={24} />
      </Animated.View>
    </View>
  );
}

/** Tab button: gentle shrink on press instead of Android's white ripple flash. */
function TabButton({ children, onPress, onLongPress, style, testID, role, ...rest }: BottomTabBarButtonProps) {
  return (
    <PressableScale
      onPress={onPress}
      onLongPress={onLongPress}
      testID={testID}
      role={role}
      aria-label={rest['aria-label']}
      aria-selected={rest['aria-selected']}
      scaleTo={0.9}
      style={style as StyleProp<ViewStyle>}>
      {children}
    </PressableScale>
  );
}

/** Bar background: dark gradient, a light-blue top edge that slowly glows, and a faint upward halo. */
function TabBarBackground() {
  const reduce = useReducedMotion();
  const p = useSharedValue(0);
  useEffect(() => {
    if (reduce) return;
    p.set(withRepeat(withTiming(1, { duration: 3600, easing: Easing.inOut(Easing.sin) }), -1, true));
  }, [p, reduce]);
  const edge = useAnimatedStyle(() => ({ opacity: 0.45 + p.get() * 0.55 }));
  return (
    <View style={[StyleSheet.absoluteFill, styles.barShape]}>
      <LinearGradient colors={['#1A2431', '#111820']} style={StyleSheet.absoluteFill} />
      {/* Soft light pooled under the top edge */}
      <LinearGradient
        colors={[Colors.primary + '1A', Colors.primary + '00']}
        style={{ position: 'absolute', top: 0, left: 0, right: 0, height: 36 }}
      />
      <Animated.View style={[{ position: 'absolute', top: 0, left: 26, right: 26, height: 1.5 }, edge]}>
        <LinearGradient
          colors={[Colors.primary + '00', Colors.primary + 'CC', Colors.primary + '00']}
          start={{ x: 0, y: 0.5 }}
          end={{ x: 1, y: 0.5 }}
          style={StyleSheet.absoluteFill}
        />
      </Animated.View>
    </View>
  );
}

const styles = StyleSheet.create({
  barShape: {
    borderTopLeftRadius: 26,
    borderTopRightRadius: 26,
    overflow: 'hidden',
    borderTopWidth: 1,
    borderLeftWidth: 1,
    borderRightWidth: 1,
    borderColor: 'rgba(145, 197, 245, 0.14)',
  },
});

/** Light-blue underline that stretches out under the active tab. */
function Underline({ focused, color }: { focused: boolean; color: string }) {
  const w = useSharedValue(focused ? 44 : 0);
  useEffect(() => {
    w.set(withSpring(focused ? 44 : 0, SPRING));
  }, [focused, w]);
  const anim = useAnimatedStyle(() => ({ width: w.get(), opacity: w.get() / 44 }));
  return <Animated.View style={[{ height: 3, borderRadius: 2, backgroundColor: color }, anim]} />;
}

export default function TabLayout() {
  const { t, colors } = useApp();

  // Filled icon when active, line icon otherwise (as in the mockup).
  const icon = (active: IconName, idle: IconName) =>
    function TabIcon({ color, focused }: { color: ColorValue; focused: boolean; size: number }) {
      return <BouncyIcon name={focused ? active : idle} color={color as string} focused={focused} />;
    };

  // Label with a light-blue underline under the active tab.
  const label = (text: string) =>
    function TabLabel({ focused }: { focused: boolean }) {
      return (
        <Animated.View style={{ alignItems: 'center', gap: 6 }}>
          <AppText
            variant="small"
            color={focused ? colors.primary : colors.muted}
            style={{ fontSize: 12, lineHeight: 15, fontWeight: focused ? '600' : '400' }}
            numberOfLines={1}>
            {text}
          </AppText>
          <Underline focused={focused} color={colors.primary} />
        </Animated.View>
      );
    };

  return (
    <Tabs
      screenOptions={{
        headerShown: false,
        tabBarHideOnKeyboard: true, // more room for the chat composer while typing
        tabBarActiveTintColor: colors.primary,
        tabBarInactiveTintColor: colors.muted,
        sceneStyle: { backgroundColor: colors.background },
        tabBarButton: (props) => <TabButton {...props} />,
        tabBarBackground: () => <TabBarBackground />,
        tabBarStyle: {
          backgroundColor: 'transparent',
          borderTopWidth: 0,
          borderTopLeftRadius: 26,
          borderTopRightRadius: 26,
          height: 84,
          paddingTop: 10,
          paddingBottom: 12,
          elevation: 0,
          boxShadow: `0 -8px 28px ${Colors.primary}14`,
        },
      }}>
      <Tabs.Screen name="index" options={{ title: t.tabHome, tabBarLabel: label(t.tabHome), tabBarIcon: icon('home', 'home-outline') }} />
      <Tabs.Screen name="chat" options={{ title: t.tabChat, tabBarLabel: label(t.tabChat), tabBarIcon: icon('chatbubbles', 'chatbubbles-outline') }} />
      <Tabs.Screen name="journal" options={{ title: t.tabJournal, tabBarLabel: label(t.tabJournal), tabBarIcon: icon('book', 'book-outline') }} />
      <Tabs.Screen name="coping" options={{ title: t.tabCoping, tabBarLabel: label(t.tabCoping), tabBarIcon: icon('leaf', 'leaf-outline') }} />
      <Tabs.Screen name="settings" options={{ title: t.tabSettings, tabBarLabel: label(t.tabSettings), tabBarIcon: icon('settings', 'settings-outline') }} />
    </Tabs>
  );
}

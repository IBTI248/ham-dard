import type { Emotion } from '@/lib/types';

// Ham-Dard design palette: one dark theme used on every screen.
// Light blue is reserved for important highlights and buttons.
export const Palette = {
  background: '#0B0F14', // main background (almost black)
  card: '#141B24', // cards (dark charcoal)
  primary: '#91C5F5', // primary accent (calm light blue)
  secondary: '#668DB8', // secondary accent (muted blue)
  text: '#F1F5FA', // main text (soft white)
  muted: '#91A0B5', // secondary text (blue-gray)
} as const;

export const Colors = {
  background: Palette.background,
  card: Palette.card,
  cardAlt: '#18212C', // slightly raised card, same family
  text: Palette.text,
  muted: Palette.muted,
  border: 'rgba(145, 160, 181, 0.18)', // thin, subtle blue-gray
  primary: Palette.primary,
  primaryText: Palette.background, // dark text on light-blue buttons
  secondary: Palette.secondary,
  accent: Palette.secondary,
  // Crisis UI must stand out, but stays muted (no neon).
  danger: '#E8A3A3',
  dangerBg: '#22161A',
  userBubble: '#1E2C3B',
  userBubbleText: Palette.text,
  botBubble: Palette.card,
  // Mockup-style surfaces
  glass: 'rgba(20, 27, 36, 0.82)', // translucent card over the background curves
  tile: '#1A2330', // icon tiles inside cards
  gradientStart: '#7FB8EE',
  gradientEnd: '#B4D6F7',
};

export type ThemeColors = typeof Colors;

// Muted, desaturated tones so the mood chart stays readable without glowing colours.
// icon: MaterialCommunityIcons line face; color: muted tone for charts only.
export const EMOTION_META: Record<Emotion, { emoji: string; icon: EmotionIcon; color: string }> = {
  happy: { emoji: '😊', icon: 'emoticon-happy-outline', color: '#8CC7A6' },
  okay: { emoji: '😐', icon: 'emoticon-neutral-outline', color: '#91C5F5' },
  sad: { emoji: '😢', icon: 'emoticon-sad-outline', color: '#668DB8' },
  anxious: { emoji: '😟', icon: 'emoticon-confused-outline', color: '#C9C27A' },
  angry: { emoji: '😠', icon: 'emoticon-angry-outline', color: '#D98F86' },
  stressed: { emoji: '😫', icon: 'emoticon-sick-outline', color: '#D9B37E' },
  lonely: { emoji: '🥺', icon: 'emoticon-cry-outline', color: '#A699D1' },
  hopeless: { emoji: '😞', icon: 'emoticon-frown-outline', color: '#7D8796' },
};

export type EmotionIcon =
  | 'emoticon-happy-outline'
  | 'emoticon-neutral-outline'
  | 'emoticon-sad-outline'
  | 'emoticon-confused-outline'
  | 'emoticon-angry-outline'
  | 'emoticon-sick-outline'
  | 'emoticon-cry-outline'
  | 'emoticon-frown-outline';

export const Spacing = { xs: 4, sm: 8, md: 12, lg: 16, xl: 24, xxl: 32 };
export const Radius = { sm: 8, md: 14, lg: 20, xl: 26, pill: 999 };

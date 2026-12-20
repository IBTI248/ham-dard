// Screen 2 (report 3.5): home dashboard.

import Ionicons from '@expo/vector-icons/Ionicons';
import { router, type Href } from 'expo-router';
import type { ComponentProps } from 'react';
import { Pressable, View } from 'react-native';

import { PressableScale } from '@/components/motion';
import { MoodChart, MoodFace } from '@/components/mood';
import { AppText, Button, Card, GradientButton, IconTile, Screen, styles } from '@/components/ui';
import { Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';
import { api } from '@/lib/api';
import { EMOTIONS } from '@/lib/types';
import { useFocusLoad } from '@/lib/use-async';

const QUICK_FACES = EMOTIONS.slice(0, 5); // happy, okay, sad, anxious, angry

function Shortcut({ icon, label, href }: { icon: ComponentProps<typeof Ionicons>['name']; label: string; href: Href }) {
  const { colors } = useApp();
  return (
    <PressableScale
      onPress={() => router.push(href)}
      accessibilityRole="button"
      accessibilityLabel={label}
      scaleTo={0.9}
      style={{ flex: 1, alignItems: 'center', gap: Spacing.sm }}>
      <IconTile>
        <Ionicons name={icon} size={24} color={colors.text} />
      </IconTile>
      <AppText variant="small" muted style={{ textAlign: 'center' }} numberOfLines={2}>
        {label}
      </AppText>
    </PressableScale>
  );
}

export default function Home() {
  const { t, colors, emotionLabel, moodVersion, toneInfo, settings } = useApp();
  const { data, error, reload } = useFocusLoad(
    async () => {
      const [trend, today] = await Promise.all([api.trend(30), api.listMoods(1)]);
      return { trend, today };
    },
    moodVersion,
  );

  const hour = new Date().getHours();
  const greeting = hour < 12 ? t.greetingMorning : hour < 17 ? t.greetingAfternoon : t.greetingEvening;
  const latest = data?.today.at(-1);
  const hasTrend = data?.trend.some((d) => d.count > 0);

  return (
    <Screen title={greeting} subtitle={t.howAreYou} brainSize={180}>
      {error ? (
        <Card>
          <AppText>{t.offlineNote}</AppText>
          <Button title={t.retry} variant="secondary" onPress={reload} />
        </Card>
      ) : null}

      {/* How are you feeling: face tiles open the diary with that feeling picked */}
      <Card>
        <AppText variant="heading">{t.pickEmotion}</AppText>
        <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
          {QUICK_FACES.map((e, i) => (
            <PressableScale
              key={e}
              onPress={() => router.push({ pathname: '/journal', params: { emotion: e } })}
              accessibilityRole="button"
              accessibilityLabel={emotionLabel[e]}
              scaleTo={0.88}
              style={{ alignItems: 'center', gap: Spacing.sm }}>
              <IconTile selected={latest?.emotion === e}>
                <MoodFace emotion={e} index={i} selected={latest?.emotion === e} />
              </IconTile>
              <AppText variant="small" muted>
                {emotionLabel[e]}
              </AppText>
            </PressableScale>
          ))}
        </View>
        <View style={[styles.row, { justifyContent: 'space-between' }]}>
          <AppText variant="small" muted style={{ flex: 1 }}>
            {t.todayMood}:{' '}
            {latest ? (
              <AppText variant="small" color={colors.text}>
                {emotionLabel[latest.emotion]} · {latest.intensity}/5 ·{' '}
                {new Date(latest.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              </AppText>
            ) : (
              t.notCheckedIn
            )}
          </AppText>
          <Pressable onPress={() => router.push('/journal')} accessibilityRole="link" hitSlop={8}>
            <AppText variant="small" color={colors.primary}>
              {t.checkInNow}
            </AppText>
          </Pressable>
        </View>
      </Card>

      {/* Chat card */}
      <Card>
        <View style={[styles.row, { gap: Spacing.lg }]}>
          <Ionicons name="chatbubble-ellipses-outline" size={52} color={colors.primary} />
          <View style={{ flex: 1, gap: 2 }}>
            <AppText variant="heading" style={{ fontSize: 19, lineHeight: 25 }}>
              {t.talkNow}
            </AppText>
            <AppText variant="small" muted>
              {toneInfo[settings.tone].name} · {toneInfo[settings.tone].desc}
            </AppText>
          </View>
        </View>
        <GradientButton title={t.start} onPress={() => router.push('/chat')} />
      </Card>

      {/* 30-day mood trend */}
      <Card>
        <View style={[styles.row, { justifyContent: 'space-between' }]}>
          <AppText variant="heading">{t.last30Days}</AppText>
          <Pressable onPress={() => router.push('/insights')} accessibilityRole="link" style={styles.row} hitSlop={8}>
            <AppText variant="small" color={colors.primary}>
              {t.viewInsight}
            </AppText>
            <Ionicons name="chevron-forward" size={14} color={colors.primary} />
          </Pressable>
        </View>
        {data && hasTrend ? <MoodChart days={data.trend} /> : <AppText muted>{t.noMoodData}</AppText>}
      </Card>

      {/* Shortcuts */}
      <Card>
        <AppText variant="heading">{t.quickCalm}</AppText>
        <View style={{ flexDirection: 'row', gap: Spacing.sm }}>
          <Shortcut icon="square-outline" label={t.boxBreathing} href="/breathing" />
          <Shortcut icon="hand-left-outline" label={t.grounding} href="/grounding" />
          <Shortcut icon="sunny-outline" label={t.gratitude} href="/gratitude" />
          <Shortcut icon="book-outline" label={t.journalTitle} href="/journal" />
        </View>
      </Card>
    </Screen>
  );
}

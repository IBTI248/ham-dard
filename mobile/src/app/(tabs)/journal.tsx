// Screen 4 (report 3.5): mood journal. 8-emotion picker, intensity 1–5, recent entries.

import Ionicons from '@expo/vector-icons/Ionicons';
import { useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Pressable, View } from 'react-native';
import Animated, { FadeIn, FadeInDown, FadeOutLeft, LinearTransition } from 'react-native-reanimated';

import { useConfirm } from '@/components/confirm-dialog';
import { EmotionPicker, IntensityPicker, MoodChart } from '@/components/mood';
import { AppText, Button, Card, EmotionIcon, IconTile, Screen, styles } from '@/components/ui';
import { Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';
import { api, ApiError } from '@/lib/api';
import { EMOTIONS, type Emotion, type MoodEntry } from '@/lib/types';
import { useFocusLoad } from '@/lib/use-async';

export default function Journal() {
  const { t, colors, emotionLabel, moodVersion, bumpMood } = useApp();
  const { confirm, dialog } = useConfirm();
  // Opened from a face on the home screen: pre-select that feeling.
  const params = useLocalSearchParams<{ emotion?: string }>();
  const fromParam = (EMOTIONS as readonly string[]).includes(params.emotion ?? '') ? (params.emotion as Emotion) : null;
  const [emotion, setEmotion] = useState<Emotion | null>(fromParam);
  const [lastParam, setLastParam] = useState(params.emotion);
  if (params.emotion !== lastParam) {
    setLastParam(params.emotion);
    setEmotion(fromParam);
  }
  const [intensity, setIntensity] = useState(3);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<{ text: string; error?: boolean } | null>(null);

  const { data, error, reload } = useFocusLoad(
    async () => {
      const [entries, trend] = await Promise.all([api.listMoods(30), api.trend(30)]);
      return { entries: [...entries].reverse(), trend };
    },
    moodVersion,
  );

  const sourceLabel = (e: MoodEntry) =>
    ({ journal: t.sourceJournal, chat: t.sourceChat, game: t.sourceGame })[e.source];

  const save = async () => {
    if (!emotion) return;
    setSaving(true);
    setMessage(null);
    try {
      await api.logMood(emotion, intensity);
      setMessage({ text: t.saved });
      setEmotion(null);
      setIntensity(3);
      bumpMood();
    } catch (e) {
      setMessage({ text: e instanceof ApiError && e.status === 429 ? t.limitReached : t.offlineNote, error: true });
    } finally {
      setSaving(false);
    }
  };

  const remove = async (entry: MoodEntry) => {
    const ok = await confirm({
      title: t.deleteEntryTitle,
      message: `${emotionLabel[entry.emotion]} · ${entry.intensity}/5 · ${new Date(entry.timestamp).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })}\n\n${t.deleteEntryBody}`,
      confirmLabel: t.delete,
      cancelLabel: t.cancel,
    });
    if (!ok) return;
    try {
      await api.deleteMood(entry.entry_id);
      bumpMood();
    } catch {
      setMessage({ text: t.offlineNote, error: true });
    }
  };

  return (
    <>
      {dialog}
    <Screen title={t.journalTitle} brainSize={130}>
      <Card>
        <AppText variant="heading">{t.pickEmotion}</AppText>
        <EmotionPicker value={emotion} onChange={setEmotion} />
        {emotion ? (
          <Animated.View entering={FadeInDown.springify().damping(18)} style={{ gap: Spacing.md, marginTop: Spacing.sm }}>
            <AppText variant="label">{t.intensity}</AppText>
            <IntensityPicker value={intensity} onChange={setIntensity} color={colors.primary} />
            <Button title={t.save} onPress={save} loading={saving} />
          </Animated.View>
        ) : null}
        {message ? (
          <Animated.View key={message.text} entering={FadeIn.duration(300)}>
            <AppText variant="small" color={message.error ? colors.danger : colors.primary}>
              {message.text}
            </AppText>
          </Animated.View>
        ) : null}
      </Card>

      {error ? (
        <Card>
          <AppText>{t.offlineNote}</AppText>
          <Button title={t.retry} variant="secondary" onPress={reload} />
        </Card>
      ) : null}

      {data && data.trend.some((d) => d.count) ? (
        <Card>
          <AppText variant="heading">{t.last30Days}</AppText>
          <MoodChart days={data.trend} />
        </Card>
      ) : null}

      <Card>
        <AppText variant="heading">{t.pastEntries}</AppText>
        {data && data.entries.length === 0 ? <AppText muted>{t.noEntries}</AppText> : null}
        {data?.entries.map((e) => (
          <Animated.View
            key={e.entry_id}
            entering={FadeInDown.springify().damping(18)}
            exiting={FadeOutLeft.duration(220)}
            layout={LinearTransition.springify().damping(18)}
            style={[styles.row, { gap: Spacing.md }]}>
            <IconTile size={46}>
              <EmotionIcon emotion={e.emotion} size={26} />
            </IconTile>
            <View style={{ flex: 1 }}>
              <AppText variant="label">
                {emotionLabel[e.emotion]} · {e.intensity}/5
              </AppText>
              <AppText variant="small" muted>
                {new Date(e.timestamp).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })} · {sourceLabel(e)}
              </AppText>
            </View>
            <Pressable onPress={() => remove(e)} accessibilityRole="button" accessibilityLabel={t.delete} hitSlop={10}>
              <Ionicons name="trash-outline" size={20} color={colors.muted} />
            </Pressable>
          </Animated.View>
        ))}
      </Card>
    </Screen>
    </>
  );
}

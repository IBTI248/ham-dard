// Weekly insight card (FR-16, UC-07). Shareable text contains no personal data.

import { Share, View } from 'react-native';

import { AppText, Button, Card, EmotionIcon, GradientButton, Screen, styles } from '@/components/ui';
import { EMOTION_META, Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';
import { api } from '@/lib/api';
import type { Emotion } from '@/lib/types';
import { useFocusLoad } from '@/lib/use-async';

export default function Insights() {
  const { t, colors, emotionLabel, settings } = useApp();
  const { data, error, reload } = useFocusLoad(() => api.weeklyInsight());
  const ur = settings.language === 'ur';

  if (error) {
    return (
      <Screen back title={t.weeklyInsight}>
        <Card>
          <AppText>{t.offlineNote}</AppText>
          <Button title={t.retry} variant="secondary" onPress={reload} />
        </Card>
      </Screen>
    );
  }
  if (!data) return <Screen back title={t.weeklyInsight}>{null}</Screen>;

  // The server sends "Roman Urdu / English".
  const [msgUr, msgEn] = data.message.split(' / ');
  const message = (ur ? msgUr : msgEn) ?? data.message;

  const counts = Object.entries(data.emotion_counts) as [Emotion, number][];
  const max = Math.max(1, ...counts.map(([, n]) => n));
  const range = `${new Date(`${data.week_start}T00:00`).toLocaleDateString([], { day: 'numeric', month: 'short' })} – ${new Date(`${data.week_end}T00:00`).toLocaleDateString([], { day: 'numeric', month: 'short' })}`;

  const share = () =>
    Share.share({
      message: [
        `Ham-Dard · ${range}`,
        ur ? `${data.check_in_count} check-ins, ${data.days_checked_in} din` : `${data.check_in_count} check-ins on ${data.days_checked_in} days`,
        data.dominant_emotions.map((e) => `${EMOTION_META[e].emoji} ${emotionLabel[e]}`).join('  '),
        message,
      ].join('\n'),
    });

  return (
    <Screen back title={t.weeklyInsight}>
      <Card style={{ gap: Spacing.md }}>
        <AppText variant="small" muted>
          {range}
        </AppText>
        <View style={[styles.row, { gap: Spacing.xl }]}>
          <View>
            <AppText variant="title">{data.check_in_count}</AppText>
            <AppText variant="small" muted>check-ins</AppText>
          </View>
          <View>
            <AppText variant="title">{data.days_checked_in}/7</AppText>
            <AppText variant="small" muted>{ur ? 'din' : 'days'}</AppText>
          </View>
          {data.average_intensity != null ? (
            <View>
              <AppText variant="title">{data.average_intensity}</AppText>
              <AppText variant="small" muted>{t.intensity.replace('?', '')}</AppText>
            </View>
          ) : null}
        </View>
        {data.dominant_emotions.length ? (
          <View style={styles.row}>
            {data.dominant_emotions.map((e) => (
              <View key={e} style={[styles.row, { marginRight: Spacing.md }]}>
                <EmotionIcon emotion={e} size={24} color={colors.primary} />
                <AppText variant="heading">{emotionLabel[e]}</AppText>
              </View>
            ))}
          </View>
        ) : null}
        <AppText>{message}</AppText>
      </Card>

      {counts.length ? (
        <Card>
          {counts
            .sort((a, b) => b[1] - a[1])
            .map(([e, n]) => (
              <View key={e} style={styles.row}>
                <AppText style={{ width: 110 }}>
                  {emotionLabel[e]}
                </AppText>
                <View style={{ flex: 1, height: 10, borderRadius: 5, backgroundColor: colors.border }}>
                  <View style={{ width: `${(n / max) * 100}%`, height: 10, borderRadius: 5, backgroundColor: EMOTION_META[e].color }} />
                </View>
                <AppText variant="small" muted style={{ width: 24, textAlign: 'right' }}>
                  {n}
                </AppText>
              </View>
            ))}
        </Card>
      ) : null}

      <GradientButton title={ur ? 'WhatsApp / share karein' : 'Share'} icon="share-outline" onPress={share} />
    </Screen>
  );
}

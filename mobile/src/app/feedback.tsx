// Send feedback to the admin: a problem in the app, a suggestion or anything else.
// Not read in real time, so the helplines are one tap away, and a message that reads like someone in
// danger shows them at once (checked by the server, or on the phone when offline).

import Ionicons from '@expo/vector-icons/Ionicons';
import { router } from 'expo-router';
import { useEffect, useState } from 'react';
import { Pressable, TextInput, View } from 'react-native';

import { CrisisCard, HelplineRow } from '@/components/crisis-card';
import { AppText, Button, Card, Chip, GradientButton, Screen, styles } from '@/components/ui';
import { Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';
import { mayBeInDanger } from '@/lib/danger';
import { flushFeedbackQueue, makeDraft, submitFeedback } from '@/lib/feedback';
import { OFFLINE_HELPLINES } from '@/lib/i18n';
import type { FeedbackKind, Helpline } from '@/lib/types';

const MAX_LENGTH = 1000;

type Done = { kind: 'sent' | 'queued'; helplines: Helpline[] | null };

export default function FeedbackScreen() {
  const { t, colors, settings } = useApp();
  const [kind, setKind] = useState<FeedbackKind>('bug');
  const [message, setMessage] = useState('');
  const [rating, setRating] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showHelplines, setShowHelplines] = useState(false);
  const [done, setDone] = useState<Done | null>(null);

  // Anything saved while offline goes out now that the user is here.
  useEffect(() => {
    flushFeedbackQueue();
  }, []);

  const kinds: { key: FeedbackKind; label: string }[] = [
    { key: 'bug', label: t.feedbackBug },
    { key: 'suggestion', label: t.feedbackSuggestion },
    { key: 'other', label: t.feedbackOther },
  ];

  const send = async () => {
    const text = message.trim();
    if (!text || busy) return;
    setBusy(true);
    setError(null);
    const result = await submitFeedback(makeDraft(kind, text, rating));
    setBusy(false);
    if (result.status === 'sent') {
      setDone({ kind: 'sent', helplines: result.response.urgent ? result.response.helplines : null });
    } else if (result.status === 'queued') {
      setDone({ kind: 'queued', helplines: mayBeInDanger(text) ? OFFLINE_HELPLINES : null });
    } else if (result.status === 'limit') {
      setError(t.feedbackLimit);
    } else {
      setError(result.message || t.error);
    }
  };

  const reset = () => {
    setMessage('');
    setRating(null);
    setDone(null);
  };

  if (done) {
    return (
      <Screen key="done" back title={t.feedbackTitle} compactHero>
        {done.helplines ? (
          <>
            <CrisisCard helplines={done.helplines} />
            <Button title={t.talkNow} variant="secondary" onPress={() => router.navigate('/chat')} />
          </>
        ) : null}
        <Card>
          <View style={styles.row}>
            <Ionicons
              name={done.kind === 'sent' ? 'checkmark-circle' : 'cloud-offline-outline'}
              size={28}
              color={colors.primary}
            />
            <AppText style={{ flex: 1 }}>{done.kind === 'sent' ? t.feedbackThanks : t.feedbackQueued}</AppText>
          </View>
          <View style={styles.row}>
            <Button title={t.feedbackAnother} variant="secondary" onPress={reset} style={{ flex: 1 }} />
            <Button title={t.feedbackDone} onPress={() => router.back()} style={{ flex: 1 }} />
          </View>
        </Card>
      </Screen>
    );
  }

  return (
    <Screen key="form" back title={t.feedbackTitle} subtitle={t.feedbackSubtitle} compactHero>
      <Card>
        <View style={styles.row}>
          <Ionicons name="information-circle-outline" size={22} color={colors.danger} />
          <AppText variant="small" style={{ flex: 1 }}>
            {t.feedbackNotMonitored}
          </AppText>
        </View>
        {showHelplines ? (
          OFFLINE_HELPLINES.map((h) => <HelplineRow key={h.phone} helpline={h} />)
        ) : (
          <Button title={t.feedbackCallHelpline} variant="ghost" onPress={() => setShowHelplines(true)} />
        )}
      </Card>

      <Card>
        <AppText variant="heading">{t.feedbackKind}</AppText>
        <View style={[styles.row, { flexWrap: 'wrap' }]}>
          {kinds.map((k) => (
            <Chip key={k.key} label={k.label} selected={kind === k.key} onPress={() => setKind(k.key)} />
          ))}
        </View>

        <AppText variant="heading">{t.feedbackMessage}</AppText>
        <TextInput
          value={message}
          onChangeText={(v) => {
            setMessage(v);
            setError(null);
          }}
          placeholder={kind === 'bug' ? t.feedbackPlaceholderBug : t.feedbackPlaceholder}
          placeholderTextColor={colors.muted}
          accessibilityLabel={t.feedbackMessage}
          multiline
          maxLength={MAX_LENGTH}
          textAlignVertical="top"
          style={{
            minHeight: 140,
            borderRadius: 16,
            borderWidth: 1,
            borderColor: colors.border,
            backgroundColor: colors.tile,
            color: colors.text,
            padding: Spacing.lg,
            fontSize: 16 * settings.fontScale,
          }}
        />
        <AppText variant="small" muted style={{ textAlign: 'right' }}>
          {message.length}/{MAX_LENGTH}
        </AppText>

        <AppText variant="label">{t.feedbackRating}</AppText>
        <View style={[styles.row, { gap: Spacing.xs }]} accessibilityRole="radiogroup">
          {[1, 2, 3, 4, 5].map((n) => {
            const on = rating != null && n <= rating;
            return (
              <Pressable
                key={n}
                onPress={() => setRating(rating === n ? null : n)}
                accessibilityRole="radio"
                accessibilityState={{ checked: rating === n }}
                accessibilityLabel={`${n} ${t.feedbackStar}`}
                hitSlop={6}
                style={{ padding: 4 }}>
                <Ionicons name={on ? 'star' : 'star-outline'} size={30} color={on ? '#D9B37E' : colors.muted} />
              </Pressable>
            );
          })}
        </View>

        <AppText variant="small" muted>
          {t.feedbackPrivacy}
        </AppText>
        {error ? (
          <AppText variant="small" color={colors.danger} accessibilityRole="alert">
            {error}
          </AppText>
        ) : null}
        <GradientButton title={t.feedbackSend} icon="send" onPress={send} loading={busy} disabled={!message.trim() || busy} />
      </Card>
    </Screen>
  );
}

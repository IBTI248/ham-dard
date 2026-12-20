// "How do you feel now?" shown after a game. Saved to the mood chart with source "game".

import { router } from 'expo-router';
import { useState } from 'react';
import { View } from 'react-native';

import { Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';
import { api } from '@/lib/api';
import type { Emotion } from '@/lib/types';

import { EmotionPicker, IntensityPicker } from './mood';
import { AppText, Button, Card } from './ui';

export function MoodCheck({ onPlayAgain }: { onPlayAgain: () => void }) {
  const { t, colors, bumpMood } = useApp();
  const [emotion, setEmotion] = useState<Emotion | null>(null);
  const [intensity, setIntensity] = useState(3);
  const [status, setStatus] = useState<'idle' | 'saving' | 'saved' | 'error'>('idle');

  const save = async () => {
    if (!emotion) return;
    setStatus('saving');
    try {
      await api.logMood(emotion, intensity, 'game');
      setStatus('saved');
      bumpMood();
    } catch {
      setStatus('error');
    }
  };

  const stillHard = emotion !== null && emotion !== 'happy' && emotion !== 'okay';
  return (
    <View style={{ gap: Spacing.lg }}>
      <Card>
        {status === 'saved' ? (
          <>
            <AppText variant="heading" color={colors.primary}>
              {t.saved}
            </AppText>
            <AppText>{stillHard ? t.gameStillHard : t.gameSavedBody}</AppText>
            {stillHard ? <Button title={t.talkNow} onPress={() => router.navigate('/chat')} /> : null}
          </>
        ) : (
          <>
            <AppText variant="heading">{t.logMoodAfter}</AppText>
            <EmotionPicker value={emotion} onChange={setEmotion} />
            {emotion ? (
              <View style={{ gap: Spacing.md, marginTop: Spacing.sm }}>
                <AppText variant="label">{t.intensity}</AppText>
                <IntensityPicker value={intensity} onChange={setIntensity} color={colors.primary} />
                <Button title={t.save} onPress={save} loading={status === 'saving'} />
              </View>
            ) : null}
            {status === 'error' ? (
              <AppText variant="small" color={colors.danger}>
                {t.gameSaveError}
              </AppText>
            ) : null}
          </>
        )}
      </Card>
      <Button title={t.playAgain} variant="secondary" onPress={onPlayAgain} />
      <Button title={t.done} variant="ghost" onPress={() => (router.canGoBack() ? router.back() : router.replace('/coping'))} />
    </View>
  );
}

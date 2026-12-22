// Settings: language, tone (UC-06), text size (NFR-04), optional account (FR-03),
// quick exit (FR-04), helplines, feedback to the admin, wipe device data.

import { useState } from 'react';
import Ionicons from '@expo/vector-icons/Ionicons';
import { router } from 'expo-router';
import { Pressable, TextInput, View } from 'react-native';

import { useConfirm } from '@/components/confirm-dialog';
import { HelplineRow } from '@/components/crisis-card';
import { useQuickExit } from '@/components/quick-exit';
import { AppText, Button, Card, Chip, Screen, styles } from '@/components/ui';
import { Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';
import { api, ApiError } from '@/lib/api';
import { OFFLINE_HELPLINES } from '@/lib/i18n';
import type { Tone } from '@/lib/types';

const TONES: Tone[] = ['dost', 'murshid', 'humdum'];
const FONT_SCALES = [
  { label: 'A', value: 1 },
  { label: 'A+', value: 1.15 },
  { label: 'A++', value: 1.3 },
];

function AccountCard() {
  const { t, colors, settings, updateSettings, bumpMood } = useApp();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [busy, setBusy] = useState<'register' | 'login' | null>(null);
  const [message, setMessage] = useState<{ text: string; error?: boolean } | null>(null);

  if (settings.registered) {
    return (
      <Card>
        <AppText variant="heading">{t.account}</AppText>
        <AppText>{t.registered}</AppText>
      </Card>
    );
  }

  const submit = async (mode: 'register' | 'login') => {
    setBusy(mode);
    setMessage(null);
    try {
      if (mode === 'register') await api.register(email.trim(), password);
      else await api.login(email.trim(), password);
      updateSettings({ registered: true });
      bumpMood();
      setPassword('');
    } catch (e) {
      setMessage({ text: e instanceof ApiError ? e.message : t.offlineNote, error: true });
    } finally {
      setBusy(null);
    }
  };

  const input = {
    minHeight: 48,
    borderRadius: 16,
    borderWidth: 1,
    borderColor: colors.border,
    backgroundColor: colors.tile,
    color: colors.text,
    paddingHorizontal: Spacing.lg,
    fontSize: 16 * settings.fontScale,
  };

  return (
    <Card>
      <AppText variant="heading">{t.account}</AppText>
      <AppText variant="small" muted>
        {t.accountExplain}
      </AppText>
      <TextInput
        value={email}
        onChangeText={setEmail}
        placeholder={t.email}
        placeholderTextColor={colors.muted}
        autoCapitalize="none"
        autoComplete="email"
        keyboardType="email-address"
        style={input}
      />
      <TextInput
        value={password}
        onChangeText={setPassword}
        placeholder={t.password}
        placeholderTextColor={colors.muted}
        secureTextEntry
        autoComplete="password"
        style={input}
      />
      {message ? (
        <AppText variant="small" color={message.error ? colors.danger : colors.primary}>
          {message.text}
        </AppText>
      ) : null}
      <View style={styles.row}>
        <Button
          title={t.createAccount}
          onPress={() => submit('register')}
          loading={busy === 'register'}
          disabled={!email || password.length < 8 || !!busy}
          style={{ flex: 1 }}
        />
        <Button
          title={t.signIn}
          variant="secondary"
          onPress={() => submit('login')}
          loading={busy === 'login'}
          disabled={!email || !password || !!busy}
          style={{ flex: 1 }}
        />
      </View>
    </Card>
  );
}

export default function SettingsScreen() {
  const { t, colors, settings, updateSettings, toneInfo, wipeDevice } = useApp();
  const quickExit = useQuickExit();
  const { confirm, dialog } = useConfirm();

  const wipe = async () => {
    const ok = await confirm({ title: t.deleteData, message: t.deleteConfirm, confirmLabel: t.delete, cancelLabel: t.cancel });
    if (ok) wipeDevice();
  };

  return (
    <>
      {dialog}
    <Screen title={t.settingsTitle} brainSize={120}>
      <Card>
        <AppText variant="heading">{t.language}</AppText>
        <View style={styles.row}>
          <Chip label="Roman Urdu" selected={settings.language === 'ur'} onPress={() => updateSettings({ language: 'ur' })} />
          <Chip label="English" selected={settings.language === 'en'} onPress={() => updateSettings({ language: 'en' })} />
        </View>
      </Card>

      <Card>
        <AppText variant="heading">{t.conversationTone}</AppText>
        {TONES.map((tone) => {
          const selected = settings.tone === tone;
          return (
            <Pressable
              key={tone}
              onPress={() => updateSettings({ tone })}
              accessibilityRole="radio"
              accessibilityState={{ checked: selected }}
              style={[
                styles.row,
                {
                  padding: Spacing.md,
                  borderRadius: 18,
                  borderWidth: 1,
                  borderColor: selected ? colors.primary : colors.border,
                  backgroundColor: selected ? colors.primary + '14' : colors.tile,
                },
              ]}>
              <View style={{ flex: 1 }}>
                <AppText variant="label" color={selected ? colors.primary : colors.text}>
                  {toneInfo[tone].name}
                </AppText>
                <AppText variant="small" muted>
                  {toneInfo[tone].desc}
                </AppText>
              </View>
              <Ionicons name={selected ? 'radio-button-on' : 'radio-button-off'} size={22} color={selected ? colors.primary : colors.muted} />
            </Pressable>
          );
        })}
      </Card>

      <Card>
        <AppText variant="heading">{t.fontSize}</AppText>
        <View style={styles.row}>
          {FONT_SCALES.map((f) => (
            <Chip key={f.value} label={f.label} selected={settings.fontScale === f.value} onPress={() => updateSettings({ fontScale: f.value })} />
          ))}
        </View>
      </Card>

      <AccountCard />

      <Card>
        <AppText variant="heading">{t.quickExit}</AppText>
        <AppText variant="small" muted>
          {t.quickExitExplain}
        </AppText>
        <Button title={t.quickExit} variant="secondary" onPress={quickExit} />
      </Card>

      <Card>
        <AppText variant="heading">{t.helplines}</AppText>
        {OFFLINE_HELPLINES.map((h) => (
          <HelplineRow key={h.phone} helpline={h} />
        ))}
      </Card>

      <Card>
        <AppText variant="heading">{t.feedback}</AppText>
        <AppText variant="small" muted>
          {t.feedbackDesc}
        </AppText>
        <Button title={t.feedback} variant="secondary" onPress={() => router.push('/feedback')} />
      </Card>

      <Card>
        <AppText variant="heading">{t.deleteData}</AppText>
        <Button title={t.deleteData} variant="danger" onPress={wipe} />
        <AppText variant="small" muted>
          {t.about}
        </AppText>
      </Card>
    </Screen>
    </>
  );
}

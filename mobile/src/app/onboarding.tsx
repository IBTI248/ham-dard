// Screen 1 (report 3.5): onboarding. Guest is the default path; AI and privacy are stated up front.

import Ionicons from '@expo/vector-icons/Ionicons';
import { router } from 'expo-router';
import { View } from 'react-native';

import { AppText, Button, Card, Chip, GradientButton, IconTile, Screen, styles } from '@/components/ui';
import { Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';

export default function Onboarding() {
  const { t, colors, settings, updateSettings } = useApp();

  const finish = (toSettings = false) => {
    updateSettings({ onboarded: true });
    if (toSettings) setTimeout(() => router.push('/settings'), 0);
  };

  const point = (icon: 'sparkles-outline' | 'lock-closed-outline' | 'call-outline', text: string) => (
    <View style={[styles.row, { gap: Spacing.md }]}>
      <IconTile size={42}>
        <Ionicons name={icon} size={20} color={colors.primary} />
      </IconTile>
      <AppText variant="small" style={{ flex: 1 }}>
        {text}
      </AppText>
    </View>
  );

  return (
    <Screen title={t.onboardTitle} subtitle={t.tagline} brainSize={140}>
      <Card>
        <AppText variant="label" muted>
          {t.chooseLanguage}
        </AppText>
        <View style={styles.row}>
          <Chip label="Roman Urdu" selected={settings.language === 'ur'} onPress={() => updateSettings({ language: 'ur' })} />
          <Chip label="English" selected={settings.language === 'en'} onPress={() => updateSettings({ language: 'en' })} />
        </View>
      </Card>

      <Card>
        <AppText>{t.onboardBody}</AppText>
        <View style={{ gap: Spacing.md, marginTop: Spacing.xs }}>
          {point('sparkles-outline', t.onboardAi)}
          {point('lock-closed-outline', t.onboardPrivacy)}
          {point('call-outline', t.onboardCrisis)}
        </View>
      </Card>

      <GradientButton title={t.startAsGuest} onPress={() => finish()} />
      <Button title={t.haveAccount} variant="ghost" onPress={() => finish(true)} />
    </Screen>
  );
}

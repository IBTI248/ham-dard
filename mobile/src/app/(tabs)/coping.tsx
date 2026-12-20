// Coping toolkit (NFR-06): everything here is bundled in the app and works offline.

import Ionicons from '@expo/vector-icons/Ionicons';
import { router, type Href } from 'expo-router';
import type { ComponentProps } from 'react';
import { View } from 'react-native';

import { HelplineRow } from '@/components/crisis-card';
import { PressableScale } from '@/components/motion';
import { AppText, Card, IconTile, Screen, SectionTitle, styles } from '@/components/ui';
import { Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';
import { OFFLINE_HELPLINES } from '@/lib/i18n';

function Tool({ icon, title, desc, href }: { icon: ComponentProps<typeof Ionicons>['name']; title: string; desc: string; href: Href }) {
  const { colors } = useApp();
  return (
    <PressableScale onPress={() => router.push(href)} accessibilityRole="button" scaleTo={0.97}>
      <Card style={[styles.row, { gap: Spacing.lg, paddingVertical: Spacing.lg }]}>
        <IconTile>
          <Ionicons name={icon} size={24} color={colors.primary} />
        </IconTile>
        <View style={{ flex: 1, gap: 2 }}>
          <AppText variant="heading">{title}</AppText>
          <AppText variant="small" muted>
            {desc}
          </AppText>
        </View>
        <Ionicons name="chevron-forward" size={20} color={colors.muted} />
      </Card>
    </PressableScale>
  );
}

export default function Coping() {
  const { t } = useApp();
  return (
    <Screen title={t.copingTitle} subtitle={t.copingSubtitle} brainSize={130}>
      <Tool icon="square-outline" title={t.boxBreathing} desc={t.boxBreathingDesc} href="/breathing" />
      <Tool icon="hand-left-outline" title={t.grounding} desc={t.groundingDesc} href="/grounding" />
      <Tool icon="sunny-outline" title={t.gratitude} desc={t.gratitudeDesc} href="/gratitude" />

      <SectionTitle>{t.games}</SectionTitle>
      <Tool icon="balloon-outline" title={t.letGo} desc={t.letGoDesc} href="/let-go" />
      <Tool icon="sparkles-outline" title={t.firefly} desc={t.fireflyDesc} href="/firefly" />

      <Card>
        <AppText variant="heading">{t.helplines}</AppText>
        {OFFLINE_HELPLINES.map((h) => (
          <HelplineRow key={h.phone} helpline={h} />
        ))}
      </Card>
    </Screen>
  );
}

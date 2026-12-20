// UC-03: helpline card with one-tap call buttons, shown when a crisis is detected.

import Ionicons from '@expo/vector-icons/Ionicons';
import { Linking, Pressable, View } from 'react-native';

import { Radius, Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';
import type { Helpline } from '@/lib/types';

import { AppText, Button } from './ui';

export function callNumber(phone: string) {
  Linking.openURL(`tel:${phone.replace(/[^0-9+]/g, '')}`).catch(() => {});
}

export function HelplineRow({ helpline }: { helpline: Helpline }) {
  const { colors, t } = useApp();
  return (
    <Pressable
      onPress={() => callNumber(helpline.phone)}
      accessibilityRole="button"
      accessibilityLabel={`${t.call} ${helpline.name} ${helpline.phone}`}
      style={({ pressed }) => ({
        flexDirection: 'row',
        alignItems: 'center',
        gap: Spacing.md,
        padding: Spacing.md,
        borderRadius: 18,
        backgroundColor: colors.tile,
        borderWidth: 1,
        borderColor: colors.border,
        opacity: pressed ? 0.8 : 1,
      })}>
      <Ionicons name="call-outline" size={22} color={colors.danger} />
      <View style={{ flex: 1 }}>
        <AppText variant="label">{helpline.name}</AppText>
        <AppText variant="small" muted>
          {helpline.description}
        </AppText>
      </View>
      <AppText variant="heading" color={colors.danger}>
        {helpline.phone}
      </AppText>
    </Pressable>
  );
}

export function CrisisCard({ helplines, onDismiss }: { helplines: Helpline[]; onDismiss?: () => void }) {
  const { colors, t } = useApp();
  return (
    <View
      accessibilityRole="alert"
      style={{
        backgroundColor: colors.dangerBg,
        borderRadius: Radius.xl,
        padding: Spacing.xl,
        gap: Spacing.sm,
        borderWidth: 1,
        borderColor: colors.danger,
      }}>
      <AppText variant="heading" color={colors.danger}>
        {t.crisisTitle}
      </AppText>
      <AppText>{t.crisisBody}</AppText>
      {helplines.map((h) => (
        <HelplineRow key={h.phone} helpline={h} />
      ))}
      {onDismiss ? <Button title={t.iAmSafe} variant="ghost" onPress={onDismiss} /> : null}
    </View>
  );
}

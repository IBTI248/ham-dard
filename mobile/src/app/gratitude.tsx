// Gratitude prompt (shukr). Stored only on this device. Offline.

import { useEffect, useState } from 'react';
import { TextInput, View } from 'react-native';

import { AppText, Button, Card, Screen, SectionTitle } from '@/components/ui';
import { Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';
import { KEYS, prefs } from '@/lib/storage';

type Entry = { date: string; items: string[] };

const pad = (n: number) => String(n).padStart(2, '0');
// Local calendar date (toISOString would give the UTC date).
const today = () => {
  const d = new Date();
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
};

export default function Gratitude() {
  const { t, colors, settings } = useApp();
  const [items, setItems] = useState(['', '', '']);
  const [history, setHistory] = useState<Entry[]>([]);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    prefs.get<Entry[]>(KEYS.gratitude, []).then((h) => {
      setHistory(h);
      const existing = h.find((e) => e.date === today());
      if (existing) setItems([...existing.items, '', '', ''].slice(0, 3));
    });
  }, []);

  const save = async () => {
    const clean = items.map((s) => s.trim()).filter(Boolean);
    if (!clean.length) return;
    const next = [{ date: today(), items: clean }, ...history.filter((e) => e.date !== today())].slice(0, 60);
    await prefs.set(KEYS.gratitude, next);
    setHistory(next);
    setSaved(true);
  };

  return (
    <Screen back title={t.gratitude} subtitle={t.gratitudeDesc}>
      <Card>
      <AppText variant="heading">{t.gratitudePrompt}</AppText>
      {items.map((value, i) => (
        <TextInput
          key={i}
          value={value}
          onChangeText={(v) => {
            setSaved(false);
            setItems((prev) => prev.map((p, j) => (j === i ? v : p)));
          }}
          placeholder={`${i + 1}. ${t.gratitudePlaceholder}`}
          placeholderTextColor={colors.muted}
          maxLength={200}
          style={{
            minHeight: 48,
            borderRadius: 16,
            borderWidth: 1,
            borderColor: colors.border,
            backgroundColor: colors.tile,
            color: colors.text,
            paddingHorizontal: Spacing.md,
            fontSize: 16 * settings.fontScale,
          }}
        />
      ))}
      <Button title={saved ? t.saved : t.save} onPress={save} disabled={!items.some((s) => s.trim())} />
      <AppText variant="small" muted>
        {t.gratitudeSaved}
      </AppText>
      </Card>

      {history.filter((e) => e.date !== today()).length ? <SectionTitle>{t.gratitudePast}</SectionTitle> : null}
      {history
        .filter((e) => e.date !== today())
        .map((e) => (
          <Card key={e.date}>
            <AppText variant="small" muted>
              {e.date}
            </AppText>
            {e.items.map((it, i) => (
              <View key={i} style={{ flexDirection: 'row', gap: Spacing.sm }}>
                <AppText color={colors.primary}>•</AppText>
                <AppText style={{ flex: 1 }}>{it}</AppText>
              </View>
            ))}
          </Card>
        ))}
    </Screen>
  );
}

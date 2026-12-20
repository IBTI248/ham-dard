// Screen 3 (report 3.5): chat. Bubble UI, tone selector, crisis card.
// History is kept only in memory (AppProvider) and sent with each message.

import Ionicons from '@expo/vector-icons/Ionicons';
import { useEffect, useRef, useState } from 'react';
import { FlatList, Pressable, TextInput, View } from 'react-native';
import Animated, { FadeIn, FadeInDown, FadeInLeft, FadeInRight, useAnimatedStyle, useSharedValue, withSpring } from 'react-native-reanimated';

import { LinearGradient } from 'expo-linear-gradient';

import { CrisisCard } from '@/components/crisis-card';
import { KeyboardSafeView } from '@/components/keyboard-safe-view';
import { PressableScale, SPRING, TypingDots } from '@/components/motion';
import { AppText, Card, Chip, Screen, styles } from '@/components/ui';
import { Radius, Spacing } from '@/constants/theme';
import { useApp, type ChatMessage } from '@/context/app-context';
import { api } from '@/lib/api';
import { mayBeInDanger } from '@/lib/danger';
import { pickGreeting } from '@/lib/greetings';
import { OFFLINE_HELPLINES } from '@/lib/i18n';
import type { Helpline, Tone } from '@/lib/types';

const TONES: Tone[] = ['dost', 'murshid', 'humdum'];

function Bubble({ msg }: { msg: ChatMessage }) {
  const { colors } = useApp();
  const mine = msg.role === 'user';
  // New bubbles spring in from their own side.
  const entering = (mine ? FadeInRight : FadeInLeft).springify().damping(18).stiffness(180);
  return (
    <Animated.View
      entering={entering}
      style={{
        alignSelf: mine ? 'flex-end' : 'flex-start',
        maxWidth: '85%',
        backgroundColor: mine ? colors.userBubble : msg.crisis ? colors.dangerBg : colors.botBubble,
        borderColor: msg.crisis ? colors.danger : colors.border,
        borderWidth: 1,
        borderRadius: Radius.lg,
        borderBottomRightRadius: mine ? 4 : Radius.lg,
        borderBottomLeftRadius: mine ? Radius.lg : 4,
        paddingHorizontal: Spacing.md,
        paddingVertical: Spacing.sm + 2,
      }}>
      <AppText color={mine ? colors.userBubbleText : colors.text}>{msg.content}</AppText>
    </Animated.View>
  );
}

/** Bot "typing" bubble shown while the reply is on its way. */
function TypingBubble() {
  const { colors } = useApp();
  return (
    <Animated.View
      entering={FadeInLeft.springify().damping(18)}
      style={{
        alignSelf: 'flex-start',
        backgroundColor: colors.botBubble,
        borderColor: colors.border,
        borderWidth: 1,
        borderRadius: Radius.lg,
        borderBottomLeftRadius: 4,
        paddingHorizontal: Spacing.lg,
        paddingVertical: Spacing.sm + 2,
      }}>
      <TypingDots color={colors.primary} />
    </Animated.View>
  );
}

/** Round send button: pops up when there's something to send, dips when pressed. */
function SendButton({ ready, onPress, label }: { ready: boolean; onPress: () => void; label: string }) {
  const { colors } = useApp();
  const pop = useSharedValue(ready ? 1 : 0);
  useEffect(() => {
    pop.set(withSpring(ready ? 1 : 0, SPRING));
  }, [ready, pop]);
  const anim = useAnimatedStyle(() => ({
    opacity: 0.45 + pop.get() * 0.55,
    transform: [{ scale: 0.86 + pop.get() * 0.14 }],
  }));
  return (
    <PressableScale onPress={onPress} disabled={!ready} scaleTo={0.85} accessibilityRole="button" accessibilityLabel={label}>
      <Animated.View style={anim}>
        <LinearGradient
          colors={[colors.gradientStart, colors.gradientEnd]}
          start={{ x: 0, y: 0.5 }}
          end={{ x: 1, y: 0.5 }}
          style={{ width: 46, height: 46, borderRadius: 23, alignItems: 'center', justifyContent: 'center' }}>
          <Ionicons name="arrow-up" size={22} color={colors.primaryText} />
        </LinearGradient>
      </Animated.View>
    </PressableScale>
  );
}

export default function Chat() {
  const { t, colors, settings, updateSettings, toneInfo, chat, setChat, endChat, settings: { fontScale } } = useApp();
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [helplines, setHelplines] = useState<Helpline[] | null>(null);
  const listRef = useRef<FlatList<ChatMessage>>(null);
  const hasUser = chat.messages.some((m) => m.role === 'user');
  const awaitingGreeting = !hasUser && chat.messages.length === 0;

  // Each new chat opens with a short, different "how are you" from the bot (after a moment of typing).
  // Re-picked if the language or tone changes before the user has said anything.
  useEffect(() => {
    if (hasUser) return;
    setChat((c) => (c.messages.length ? { ...c, messages: [] } : c));
    const id = setTimeout(() => {
      setChat((c) =>
        c.messages.some((m) => m.role === 'user')
          ? c
          : { ...c, messages: [{ id: `${Date.now()}-g`, role: 'assistant', content: pickGreeting(settings.language, settings.tone) }] },
      );
    }, 700);
    return () => clearTimeout(id);
  }, [hasUser, settings.language, settings.tone, setChat]);

  const send = async () => {
    const text = input.trim();
    if (!text || sending) return;
    const userMsg: ChatMessage = { id: `${Date.now()}-u`, role: 'user', content: text };
    const history = chat.messages.map(({ role, content }) => ({ role, content }));
    setChat((c) => ({ ...c, messages: [...c.messages, userMsg] }));
    setInput('');
    setError(null);
    setSending(true);
    try {
      const res = await api.chat(text, settings.tone, history, chat.sessionId);
      setChat((c) => ({
        sessionId: res.session_id,
        messages: [
          ...c.messages,
          { id: `${Date.now()}-a`, role: 'assistant', content: res.reply, crisis: res.crisis.detected },
        ],
      }));
      if (res.crisis.detected) setHelplines(res.crisis.helplines);
    } catch (e) {
      // Put the text back so the user can retry.
      setChat((c) => ({ ...c, messages: c.messages.filter((m) => m.id !== userMsg.id) }));
      setInput(text);
      setError((e as Error).message === 'Chat session already ended' ? t.error : t.chatError);
      // The server couldn't check this message for danger, so the app does.
      if (mayBeInDanger(text)) setHelplines(OFFLINE_HELPLINES);
    } finally {
      setSending(false);
    }
  };

  const newChat = async () => {
    setHelplines(null);
    setError(null);
    await endChat();
  };

  return (
    <Screen scroll={false}>
      {/* Keeps the composer exactly above the keyboard (Android edge-to-edge + iOS). */}
      <KeyboardSafeView>
        {/* Tone selector (FR-09). Applies from the next message on. */}
        <View style={{ paddingHorizontal: Spacing.xl }}>
          <Card style={{ paddingVertical: Spacing.md, paddingHorizontal: Spacing.lg, gap: Spacing.sm }}>
            <View style={[styles.row, { justifyContent: 'space-between' }]}>
              <AppText variant="small" muted>
                {t.tone}
              </AppText>
              {hasUser ? (
                <Pressable onPress={newChat} accessibilityRole="button" accessibilityLabel={t.newChat} hitSlop={8} style={styles.row}>
                  <Ionicons name="create-outline" size={18} color={colors.primary} />
                  <AppText variant="small" color={colors.primary}>
                    {t.newChat}
                  </AppText>
                </Pressable>
              ) : null}
            </View>
            <View style={styles.row}>
              {TONES.map((tone) => (
                <Chip key={tone} label={toneInfo[tone].name} selected={settings.tone === tone} onPress={() => updateSettings({ tone })} />
              ))}
            </View>
          </Card>
        </View>

        <FlatList
          ref={listRef}
          data={chat.messages}
          keyExtractor={(m) => m.id}
          renderItem={({ item }) => <Bubble msg={item} />}
          contentContainerStyle={{ paddingHorizontal: Spacing.xl, paddingVertical: Spacing.lg, gap: Spacing.sm, flexGrow: 1 }}
          onContentSizeChange={() => listRef.current?.scrollToEnd({ animated: true })}
          // The list gets shorter when the keyboard opens: keep the latest message in view.
          onLayout={() => listRef.current?.scrollToEnd({ animated: false })}
          keyboardShouldPersistTaps="handled"
          ListFooterComponent={
            <View style={{ gap: Spacing.sm, marginTop: Spacing.sm }}>
              {sending || awaitingGreeting ? (
                <View accessibilityLabel={t.thinking} accessibilityLiveRegion="polite">
                  <TypingBubble />
                </View>
              ) : null}
              {helplines ? (
                <Animated.View entering={FadeInDown.springify().damping(16)}>
                  <CrisisCard helplines={helplines} onDismiss={() => setHelplines(null)} />
                </Animated.View>
              ) : null}
              {error ? (
                <Animated.View entering={FadeIn}>
                  <AppText variant="small" color={colors.danger}>
                    {error}
                  </AppText>
                </Animated.View>
              ) : null}
            </View>
          }
        />

        {/* Composer */}
        <View style={{ paddingHorizontal: Spacing.xl, paddingBottom: Spacing.sm, gap: Spacing.xs }}>
          <View
            style={{
              flexDirection: 'row',
              alignItems: 'flex-end',
              gap: Spacing.sm,
              padding: Spacing.sm,
              paddingLeft: Spacing.lg,
              borderRadius: Radius.xl,
              borderWidth: 1,
              borderColor: colors.border,
              backgroundColor: colors.glass,
            }}>
            <TextInput
              value={input}
              onChangeText={setInput}
              placeholder={t.chatPlaceholder}
              placeholderTextColor={colors.muted}
              multiline
              maxLength={2000}
              accessibilityLabel={t.chatPlaceholder}
              style={{
                flex: 1,
                minHeight: 44,
                maxHeight: 120,
                paddingVertical: Spacing.sm + 2,
                color: colors.text,
                fontSize: 16 * fontScale,
              }}
            />
            <SendButton ready={!!input.trim() && !sending} onPress={send} label={t.send} />
          </View>
          <AppText variant="small" muted style={{ textAlign: 'center', fontSize: 11 }}>
            {t.aiDisclaimer}
          </AppText>
        </View>
      </KeyboardSafeView>
    </Screen>
  );
}

// Game 1, "Let It Go": worries float up in bubbles; popping one leaves a kinder thought behind.
// Worries live only in this screen's state. They are never saved or sent anywhere.

import { router } from 'expo-router';
import { useEffect, useState } from 'react';
import { Keyboard, Pressable, TextInput, View } from 'react-native';
import Animated, {
  Easing,
  FadeIn,
  useAnimatedStyle,
  useReducedMotion,
  useSharedValue,
  withDelay,
  withRepeat,
  withSpring,
  withTiming,
  type SharedValue,
} from 'react-native-reanimated';

import { CrisisCard } from '@/components/crisis-card';
import { MoodCheck } from '@/components/mood-check';
import { AppText, Button, Card, Chip, GradientButton, Screen, styles } from '@/components/ui';
import { Spacing } from '@/constants/theme';
import { useApp } from '@/context/app-context';
import { mayBeInDanger } from '@/lib/danger';
import { OFFLINE_HELPLINES } from '@/lib/i18n';
import { kinderThought, TOPICS } from '@/lib/thoughts';

type Worry = { id: string; text: string; kinder: string };
type Phase = 'pick' | 'play' | 'after';

const MAX_WORRIES = 3;
const BUBBLE = 138;
const SKY_HEIGHT = 440;
// Bubble centres, as a share of the sky. Spaced so three bubbles never overlap on a narrow phone.
const SPOTS = [
  { x: 0.25, y: 0.2 },
  { x: 0.75, y: 0.47 },
  { x: 0.25, y: 0.76 },
];
const SPARKS = 14;

function Spark({ index, burst, color }: { index: number; burst: SharedValue<number>; color: string }) {
  const [cfg] = useState(() => ({
    angle: (index / SPARKS) * Math.PI * 2 + Math.random() * 0.4,
    reach: 55 + Math.random() * 60,
    size: 4 + Math.random() * 4,
  }));
  const anim = useAnimatedStyle(() => {
    const p = burst.get();
    return {
      opacity: p === 0 ? 0 : 1 - p,
      transform: [
        { translateX: Math.cos(cfg.angle) * cfg.reach * p },
        { translateY: Math.sin(cfg.angle) * cfg.reach * p - 30 * p * p },
        { scale: 1 - p * 0.5 },
      ],
    };
  });
  return (
    <Animated.View
      style={[
        {
          position: 'absolute',
          left: BUBBLE / 2 - cfg.size / 2,
          top: BUBBLE / 2 - cfg.size / 2,
          width: cfg.size,
          height: cfg.size,
          borderRadius: cfg.size,
          backgroundColor: color,
          boxShadow: `0 0 10px 3px ${color}88`,
        },
        anim,
      ]}
    />
  );
}

function Bubble({ worry, index, width, popped, onPop }: { worry: Worry; index: number; width: number; popped: boolean; onPop: () => void }) {
  const { colors, t } = useApp();
  const reduce = useReducedMotion();
  const rise = useSharedValue(reduce ? 1 : 0);
  const bob = useSharedValue(0);
  const burst = useSharedValue(0);

  useEffect(() => {
    if (reduce) return;
    rise.set(withDelay(index * 350, withTiming(1, { duration: 1800, easing: Easing.out(Easing.cubic) })));
    bob.set(withRepeat(withTiming(1, { duration: 2600 + index * 400, easing: Easing.inOut(Easing.sin) }), -1, true));
  }, [rise, bob, index, reduce]);

  const pop = () => {
    if (popped) return;
    burst.set(withTiming(1, { duration: 1100, easing: Easing.out(Easing.quad) }));
    onPop();
  };

  const place = useAnimatedStyle(() => ({
    opacity: rise.get(),
    transform: [{ translateY: (1 - rise.get()) * 220 + (bob.get() - 0.5) * 12 }, { translateX: (bob.get() - 0.5) * 6 }],
  }));
  const shell = useAnimatedStyle(() => ({
    // Swells slightly and vanishes in the first moments of the burst.
    opacity: Math.max(0, 1 - burst.get() * 5),
    transform: [{ scale: 1 + Math.min(burst.get() * 1.2, 0.25) }],
  }));

  const spot = SPOTS[index];
  return (
    <Animated.View
      style={[{ position: 'absolute', left: spot.x * width - BUBBLE / 2, top: spot.y * SKY_HEIGHT - BUBBLE / 2, width: BUBBLE, height: BUBBLE }, place]}>
      <Animated.View style={shell} pointerEvents={popped ? 'none' : 'auto'} aria-hidden={popped}>
        <Pressable
          onPress={pop}
          disabled={popped}
          accessibilityRole="button"
          accessibilityLabel={`${t.popBubble}: ${worry.text}`}
          style={{
            width: BUBBLE,
            height: BUBBLE,
            borderRadius: BUBBLE / 2,
            alignItems: 'center',
            justifyContent: 'center',
            padding: Spacing.lg,
            backgroundColor: colors.primary + '1C',
            borderWidth: 1.5,
            borderColor: colors.primary + '99',
            boxShadow: `0 0 22px 2px ${colors.primary}44, inset 0 0 24px 2px ${colors.primary}33`,
          }}>
          {/* Highlight that makes the circle read as a bubble. */}
          <View
            style={{
              position: 'absolute', top: 18, left: 30, width: 26, height: 12, borderRadius: 12,
              backgroundColor: '#FFFFFF44', transform: [{ rotate: '-32deg' }],
            }}
          />
          <AppText variant="small" numberOfLines={5} style={{ textAlign: 'center', fontWeight: '600' }}>
            {worry.text}
          </AppText>
        </Pressable>
      </Animated.View>
      {popped ? (
        <>
          {Array.from({ length: SPARKS }, (_, i) => (
            <Spark key={i} index={i} burst={burst} color={colors.gradientEnd} />
          ))}
          <Animated.View
            entering={FadeIn.delay(350).duration(800)}
            accessibilityLiveRegion="polite"
            style={{ position: 'absolute', top: 0, bottom: 0, left: -8, right: -8, alignItems: 'center', justifyContent: 'center' }}>
            <AppText variant="label" color={colors.primary} style={{ textAlign: 'center' }}>
              {worry.kinder}
            </AppText>
          </Animated.View>
        </>
      ) : null}
    </Animated.View>
  );
}

/** Thin bar: how many bubbles are gone. */
function Progress({ total, done }: { total: number; done: number }) {
  const { colors } = useApp();
  const p = useSharedValue(0);
  useEffect(() => {
    p.set(withSpring(done / total));
  }, [p, done, total]);
  const bar = useAnimatedStyle(() => ({ width: `${Math.min(1, Math.max(0, p.get())) * 100}%` }));
  return (
    <View style={{ height: 4, borderRadius: 2, backgroundColor: colors.tile, overflow: 'hidden' }}>
      <Animated.View style={[{ height: 4, borderRadius: 2, backgroundColor: colors.primary }, bar]} />
    </View>
  );
}

export default function LetGo() {
  const { t, colors, settings } = useApp();
  const [phase, setPhase] = useState<Phase>('pick');
  const [worries, setWorries] = useState<Worry[]>([]);
  const [draft, setDraft] = useState('');
  const [danger, setDanger] = useState(false);
  const [popped, setPopped] = useState<string[]>([]);
  const [width, setWidth] = useState(0);
  const full = worries.length >= MAX_WORRIES;

  const toggle = (id: string) => {
    if (worries.some((w) => w.id === id)) {
      setWorries(worries.filter((w) => w.id !== id));
      return;
    }
    const topic = TOPICS.find((x) => x.id === id);
    // A worry still being typed keeps its place, so it is never dropped by "Let them float".
    if (worries.length + (draft.trim() ? 1 : 0) >= MAX_WORRIES || !topic) return;
    setWorries([...worries, { id, text: topic[settings.language].worry, kinder: topic[settings.language].kinder }]);
  };

  /** Adds the typed worry. Returns the new list, or null when the helplines were shown instead. */
  const addDraft = (): Worry[] | null => {
    const text = draft.trim();
    if (!text) return worries;
    if (mayBeInDanger(text)) {
      // This is not a thought to pop: show people who can help.
      Keyboard.dismiss();
      setDraft('');
      setDanger(true);
      return null;
    }
    if (full) return worries;
    const typed = worries.filter((w) => w.id.startsWith('typed')).length;
    const next = [...worries, { id: `typed-${Date.now()}`, text, kinder: kinderThought(text, settings.language, typed) }];
    setWorries(next);
    setDraft('');
    return next;
  };

  const start = () => {
    const list = addDraft();
    if (!list?.length) return;
    Keyboard.dismiss();
    setPopped([]);
    setPhase('play');
  };

  const again = () => {
    setWorries([]);
    setPopped([]);
    setPhase('pick');
  };

  if (danger) {
    return (
      <Screen key="danger" back>
        <CrisisCard helplines={OFFLINE_HELPLINES} onDismiss={() => setDanger(false)} />
        <Button title={t.talkNow} variant="secondary" onPress={() => router.navigate('/chat')} />
      </Screen>
    );
  }

  if (phase === 'after') {
    return (
      <Screen key="after" back title={t.letGo} subtitle={t.letGoAfter} compactHero>
        <MoodCheck onPlayAgain={again} />
      </Screen>
    );
  }

  if (phase === 'play') {
    const allGone = popped.length === worries.length;
    return (
      <Screen key="play" back title={t.letGo} subtitle={allGone ? t.letGoAllGone : t.letGoTap} compactHero>
        <Progress total={worries.length} done={popped.length} />
        <View style={{ height: SKY_HEIGHT }} onLayout={(e) => setWidth(e.nativeEvent.layout.width)}>
          {width
            ? worries.map((w, i) => (
                <Bubble
                  key={w.id}
                  worry={w}
                  index={i}
                  width={width}
                  popped={popped.includes(w.id)}
                  onPop={() => setPopped((p) => [...p, w.id])}
                />
              ))
            : null}
        </View>
        <GradientButton title={t.next} onPress={() => setPhase('after')} disabled={!allGone} />
      </Screen>
    );
  }

  return (
    <Screen key="pick" back title={t.letGo} subtitle={t.letGoDesc} compactHero>
      <Card>
        <AppText variant="heading">{t.letGoPrompt}</AppText>
        <TextInput
          value={draft}
          onChangeText={setDraft}
          onSubmitEditing={addDraft}
          editable={!full}
          placeholder={full ? t.letGoFull : t.letGoPlaceholder}
          placeholderTextColor={colors.muted}
          accessibilityLabel={t.letGoPrompt}
          maxLength={70}
          returnKeyType="done"
          style={{
            minHeight: 50,
            borderRadius: 16,
            borderWidth: 1,
            borderColor: colors.border,
            backgroundColor: colors.tile,
            color: colors.text,
            paddingHorizontal: Spacing.md,
            fontSize: 16 * settings.fontScale,
          }}
        />
        {draft.trim() ? <Button title={t.addWorry} variant="secondary" onPress={addDraft} /> : null}
        <AppText variant="small" muted>
          {t.letGoPickOne}
        </AppText>
        <View style={styles.wrap}>
          {TOPICS.map((x) => (
            <Chip key={x.id} label={x[settings.language].worry} selected={worries.some((w) => w.id === x.id)} onPress={() => toggle(x.id)} />
          ))}
          {worries
            .filter((w) => w.id.startsWith('typed'))
            .map((w) => (
              <Chip key={w.id} label={`${w.text}  ✕`} selected onPress={() => toggle(w.id)} />
            ))}
        </View>
        <AppText variant="small" muted>
          {t.letGoPrivate}
        </AppText>
      </Card>
      <GradientButton title={t.letGoStart} icon="arrow-up" onPress={start} disabled={!worries.length && !draft.trim()} />
    </Screen>
  );
}

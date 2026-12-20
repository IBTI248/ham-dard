// "Let It Go" game content. Everything is bundled, so a worry never leaves the phone.

import type { UiLanguage } from './i18n';

type Pair = { worry: string; kinder: string };
type Topic = { id: string; match?: RegExp } & Record<UiLanguage, Pair>;

/** `match` picks a fitting kinder thought for a worry the user typed. First match wins. */
export const TOPICS: Topic[] = [
  {
    id: 'exam',
    match: /\b(?:exams?|papers?|tests?|quiz|marks|c?gpa|results?|viva|fyp|fail|semester|imtihaa?n)\b/,
    en: { worry: "I'll fail my exam", kinder: "One exam doesn't decide my whole life." },
    ur: { worry: 'Mera exam kharab ho jayega', kinder: 'Ek exam meri poori zindagi ka faisla nahi karta.' },
  },
  {
    id: 'enough',
    match: /\b(?:enough|ka+fi nah?i|useless|worthless|beka+r|naka+m|failure|stupid|ugly|loser)\b/,
    en: { worry: "I'm not good enough", kinder: "I don't have to be perfect to matter." },
    ur: { worry: 'Main kaafi nahi hoon', kinder: 'Meri ahmiyat perfect hone se nahi hai.' },
  },
  {
    id: 'judged',
    match: /\blog (?:kya|kia)\b|\bpeople (?:will )?(?:say|think|judge|laugh)/,
    en: { worry: 'What will people say?', kinder: "People's opinions are not the truth about me." },
    ur: { worry: 'Log kya kahenge?', kinder: 'Logon ki raaye meri pehchaan nahi hai.' },
  },
  {
    id: 'mistake',
    match: /\b(?:mistakes?|my fault|g[h]?alti(?:yan)?|mera qasoo?r)\b/,
    en: { worry: 'I always make mistakes', kinder: 'A mistake is something I did, not who I am.' },
    ur: { worry: 'Mujh se hamesha ghalti hoti hai', kinder: 'Ghalti ek kaam hai, meri pehchaan nahi.' },
  },
  {
    id: 'ahead',
    match: /\b(?:ahead of me|behind everyone|left behind|better than me|aage (?:hain|nikal)|peeche reh)/,
    en: { worry: 'Everyone is ahead of me', kinder: 'Everyone has their own pace. I have mine.' },
    ur: { worry: 'Sab mujh se aage hain', kinder: 'Har kisi ki apni raftaar hoti hai. Meri bhi hai.' },
  },
  {
    id: 'alone',
    match: /\b(?:alone|lonely|nobody|no one|akel[aei]|tanha|koi nah?i)\b/,
    en: { worry: 'Nobody understands me', kinder: 'I feel alone today. That can change.' },
    ur: { worry: 'Mujhe koi nahi samajhta', kinder: 'Aaj akela lag raha hai. Yeh badal sakta hai.' },
  },
  {
    id: 'future',
    match: /\b(?:future|mustaqbil|what if|never get better|job|career|agar)\b/,
    en: { worry: 'What if it never gets better?', kinder: "I can't see the future. I can take one small step today." },
    ur: { worry: 'Agar kuch theek na hua to?', kinder: 'Kal ka pata nahi. Aaj ek chhota qadam kaafi hai.' },
  },
];

// Safe for any worry: they never argue with the thought or tell the user it isn't real.
const ANY: Record<UiLanguage, string[]> = {
  en: [
    'This is a hard thought. It is not all of me.',
    'My feelings matter. I can be gentle with myself.',
    "I don't have to solve this right now.",
  ],
  ur: [
    'Yeh ek mushkil khayal hai. Main is se barh kar hoon.',
    'Mere jazbaat ahem hain. Apne saath narmi theek hai.',
    'Yeh sab abhi hal karna zaroori nahi.',
  ],
};

/** A kinder thought for a typed worry. `n` rotates the general ones so they don't repeat. */
export function kinderThought(worry: string, language: UiLanguage, n: number): string {
  const s = worry.toLowerCase().replace(/[‘’]/g, "'").replace(/\s+/g, ' ');
  const topic = TOPICS.find((t) => t.match?.test(s));
  return topic ? topic[language].kinder : ANY[language][n % ANY[language].length];
}

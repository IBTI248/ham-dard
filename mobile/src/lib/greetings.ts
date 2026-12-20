// Short opening lines the bot starts each new chat with. One is picked at random (never the same
// twice in a row), matched to the app language, the tone and the time of day.
// Kept gender-neutral: no "kaise/kaisi ho", which would assume the user's gender.

import type { Tone } from './types';

type Lang = 'ur' | 'en';

const CASUAL: Record<Lang, string[]> = {
  ur: [
    'Hey! Kya haal hai aaj?',
    'Salam! Aaj din kaisa guzra?',
    'Kya chal raha hai? Sab khair?',
    'Aaj mood kaisa hai?',
    'Abhi kaisa feel ho raha hai?',
    'Hello! Aaj dil mein kya chal raha hai?',
    'Aaj ka din kaisa raha, batao?',
    'Main yahan hoon. Kya scene hai aaj?',
    'Hi! Thora sa batao, haal kaisa hai?',
    'Salam! Sab theek chal raha hai?',
  ],
  en: [
    'Hey! How are you doing today?',
    "Hi there! How's your day going?",
    "What's on your mind today?",
    'How are you feeling right now?',
    "Hey, good to see you. How's everything?",
    'How has today been treating you?',
    "I'm here. How are things?",
    "Hi! What's been going on with you?",
  ],
};

const CALM: Record<Lang, string[]> = {
  ur: [
    'Assalam o Alaikum! Aaj aap ka haal kaisa hai?',
    'Aap ka din kaisa guzra?',
    'Aaj aap ka mood kaisa hai?',
    'Aap ke dil mein aaj kya chal raha hai?',
    'Aaj kaisa mehsoos ho raha hai?',
    'Main sunne ke liye haazir hoon. Kya haal hai?',
    'Batayein, aaj din kaisa raha?',
  ],
  en: [
    'Hello. How are you feeling today?',
    'Welcome. How has your day been?',
    "I'm here to listen. How are you?",
    'How are things with you today?',
    'Take a breath. How are you feeling right now?',
  ],
};

const TIME_OF_DAY: Record<Lang, { morning: string; evening: string; night: string }> = {
  ur: {
    morning: 'Subah bakhair! Neend kaisi rahi?',
    evening: 'Shaam bakhair! Din kaisa guzra?',
    night: 'Raat kaafi ho gayi hai. Sab theek hai?',
  },
  en: {
    morning: 'Good morning! How did you sleep?',
    evening: 'Good evening! How was your day?',
    night: 'Up late tonight? How are you doing?',
  },
};

let last = '';

export function pickGreeting(lang: Lang, tone: Tone, now = new Date()): string {
  const pool = [...(tone === 'murshid' ? CALM : CASUAL)[lang]];
  const hour = now.getHours();
  const tod = TIME_OF_DAY[lang];
  if (hour >= 5 && hour < 11) pool.push(tod.morning);
  else if (hour >= 17 && hour < 22) pool.push(tod.evening);
  else if (hour >= 23 || hour < 4) pool.push(tod.night);
  const options = pool.filter((g) => g !== last);
  last = options[Math.floor(Math.random() * options.length)];
  return last;
}

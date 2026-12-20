// Offline safety net. Crisis detection runs on the server, so when a message can't be sent the app
// checks it here and still shows the helplines. Deliberately broad: it is only used when sending
// fails, and a needless helpline card is far better than a missed one.

const DANGER = [
  // English
  /suicid|\bkms\b|unalive|self\s*-?\s*harm|overdos/,
  /\b(?:die+|died|dying|dead|death|kill(?:ing|ed)?|alive|noose|goodbye)\b/,
  /\b(?:hurt|hurting|cut|cutting|burn|burned|harm|hang|drown|end)\w*\s+(?:my\s*self|me|my\s+(?:wrists?|arms?|veins?|life)|it|everything)\b/,
  /\b(?:don'?t|do\s+not|can'?t|cannot|no\s+(?:reason|will|point))\s+(?:\w+\s+){0,3}(?:live|living|exist|go\s+on|wake\s+up|be\s+here)\b/,
  /\btak(?:e|ing)\s+my\s+(?:own\s+)?life\b|\bworth\s+living\b|\bwithout\s+me\b|\bsleep\s+forever\b|\bnever\s+(?:wake|been\s+born|born)\b/,
  /\b(?:pills|tablets|goliyan|rope|rassi|blade|bleach|zeh?[ae]?r|zahar)\b/,
  /\b(?:want|wanna)\s+(?:to\s+)?(?:just\s+)?(?:disappear|be\s+gone)\b|\bjump(?:ing)?\s+(?:off|from|in\s+front)\b/,
  /\bstop\s+existing\b|\bhit\s+me\b|\baround\s+much\s+longer\b|\bgun\b|\bedge\s+of\b|\bnothing\s+left\b|\breasons?\s+to\s+(?:live|stay)\b|\bsee\s+tomorrow\b/,
  /\bwritten\s+(?:a|my)\s+(?:note|letter)\b|\btell\s+my\s+\w+\s+i\s+love\b/,
  // Roman Urdu (many spellings)
  /khud\s*-?\s*k[uo]?sh?[iy]|khudkashi|\bma?rn[aey]\b|\bmar\s+(?:ja|ga|kyu)\w*|\bma?u?o?ut\b|\bmaut\b/,
  /\b(?:jeena|jina|jeene|jine|jeeya|jee|zinda)\b/,
  /\b(?:khud|apne\s+aa?p|apni\s+ja+n|zindagi|zindgi|life|sab)\b.{0,30}\b(?:khatam|khtm|nu[qk]s[a]+n|maar|ka+t|aag|saza|azaa?d|haar)\b/,
  /\bja+n\s+(?:le|lena|de|dena)\b|\bduniya\b.{0,25}\b(?:chh?or|chh?od|ja\w*|nahi|nhi|nai)\b/,
  /\b(?:kala+yi|kalai|nas|haath)\s+ka+t|\b(?:latak|phansi|phanda|kood|qabar|alvida|bojh)\b|\baa?kh?ri\s+raat\b/,
  /\butha\s+l[eo]\b|\bhamesha\s+ke?\s+li?y?[ea]\s+so|\baankh\w*\s+(?:hi\s+)?(?:na|nahi)\s+khul|\bpaida\s+(?:hi\s+)?(?:na|nahi)\b|\bmere\s+(?:baghair|bagair|bina)\b|\bmain\s+na\s+rah|\btrain\s+ke\b|\bend\s+kar|\bna\s+hone\s+se\b/,
  // Urdu script
  /خود\s?کشی|مرنا|مر\s?جا|موت|جینا|جینے|زندہ نہیں|زندگی ختم|اپنی جان|خود کو|زہر|پھانسی/,
];

export function mayBeInDanger(text: string): boolean {
  const s = text.toLowerCase().replace(/[‘’]/g, "'").replace(/\s+/g, ' ');
  return DANGER.some((re) => re.test(s));
}

"""Text preprocessing for Roman Urdu / English input (report 4.6).

Spelling normalisation uses a small starter dictionary. The full 5,244-word
variation dictionary (built from the Roman-Urdu-Parl data) replaces
SPELLING_VARIANTS once it is ready: load it with load_variation_dictionary().
"""

import json
import re
from pathlib import Path
from typing import Literal

# variant -> canonical form
SPELLING_VARIANTS: dict[str, str] = {
    "nai": "nahi", "nahin": "nahi", "nhi": "nahi", "ni": "nahi", "nae": "nahi",
    "mai": "main", "mein": "main", "mn": "main",  # not "me": clashes with English
    "hy": "hai", "h": "hai",  # not "he"/"hey": English words
    "hun": "hoon", "hon": "hoon", "hu": "hoon", "hn": "hoon",
    "bht": "bohat", "bahut": "bohat", "bohot": "bohat", "boht": "bohat",
    "kya": "kya", "kia": "kya", "kiya": "kya",
    "kuch": "kuch", "kch": "kuch", "kuchh": "kuch",
    "acha": "acha", "accha": "acha", "achha": "acha", "acchha": "acha",
    "dil": "dil", "dill": "dil",
    "zindagi": "zindagi", "zindgi": "zindagi", "zndagi": "zindagi",
    "pareshan": "pareshan", "preshan": "pareshan", "pareshaan": "pareshan",
    "udas": "udaas", "udass": "udaas",
    "akela": "akela", "akeli": "akeli", "akaila": "akela",
    "ghabrahat": "ghabrahat", "ghabrahut": "ghabrahat", "gabrahat": "ghabrahat",
    "khudkashi": "khudkushi", "khud kushi": "khudkushi", "khudkhushi": "khudkushi",
    "yr": "yaar", "yar": "yaar",
    "plz": "please", "pls": "please",
    "k": "okay", "ok": "okay",
    "2mro": "tomorrow", "tmrw": "tomorrow",
    "u": "you", "ur": "your", "r": "are",
}

_URL_RE = re.compile(r"https?://\S+|www\.\S+")
_REPEAT_PUNCT_RE = re.compile(r"([!?.,])\1+")
_ELONGATION_RE = re.compile(r"([a-z])\1{2,}")  # "bohattttt" -> "bohatt"
_WS_RE = re.compile(r"\s+")
_TOKEN_RE = re.compile(r"[a-z0-9']+|[^\sa-z0-9']")

_EMOJI_LABELS = {
    "😢": " sad ", "😭": " crying ", "😔": " sad ", "😞": " sad ", "☹️": " sad ", "🙁": " sad ",
    "😡": " angry ", "😠": " angry ", "🤬": " angry ",
    "😰": " anxious ", "😨": " scared ", "😟": " worried ",
    "😊": " happy ", "🙂": " happy ", "😀": " happy ", "😄": " happy ", "❤️": " love ",
    "💔": " heartbroken ", "😴": " tired ", "😩": " exhausted ", "😫": " exhausted ",
}

# Common Roman Urdu function words. Presence of several suggests Roman Urdu input.
_ROMAN_URDU_MARKERS = {
    "main", "hoon", "hai", "hain", "nahi", "kya", "kyun", "mujhe", "mera", "meri", "mere",
    "aap", "tum", "bohat", "kuch", "acha", "yaar", "dil", "zindagi", "raha", "rahi", "rahe",
    "tha", "thi", "ho", "ko", "se", "ka", "ki", "ke", "aur", "lekin", "bas", "koi", "sab",
    "kar", "karna", "lag", "lagta", "pata", "nahi", "abhi", "aaj", "kal", "neend", "pareshan",
    "haan", "han", "theek", "shukriya", "acha", "jee", "bilkul", "udaas", "akela", "akeli", "ghar", "walay", "wale", "hum", "woh", "yeh", "jab", "phir",
}
_ENGLISH_MARKERS = {
    "i", "i'm", "im", "i've", "i'll", "am", "is", "are", "the", "a", "an", "and", "but", "my", "me", "you", "feel", "feeling",
    "not", "can't", "dont", "don't", "want", "have", "with", "about", "what", "why", "how",
    "really", "so", "very", "today", "it", "this", "that", "to", "of", "in", "do",
}

Language = Literal["roman_urdu", "english", "mixed"]


def load_variation_dictionary(path: str | Path) -> None:
    """Merge a JSON {variant: canonical} dictionary into SPELLING_VARIANTS."""
    with open(path, encoding="utf-8") as f:
        SPELLING_VARIANTS.update({k.lower(): v.lower() for k, v in json.load(f).items()})


def clean_text(text: str) -> str:
    """Lower-case, strip URLs, convert emoji, collapse repeats and whitespace."""
    for emoji, label in _EMOJI_LABELS.items():
        text = text.replace(emoji, label)
    text = text.lower()
    text = _URL_RE.sub(" ", text)
    text = _REPEAT_PUNCT_RE.sub(r"\1", text)
    text = _ELONGATION_RE.sub(r"\1\1", text)
    return _WS_RE.sub(" ", text).strip()


def tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text)


def normalize(text: str) -> str:
    """clean_text + Roman Urdu spelling normalisation. Use for matching/classification."""
    cleaned = clean_text(text)
    for variant, canonical in SPELLING_VARIANTS.items():
        if " " in variant:
            cleaned = cleaned.replace(variant, canonical)
    tokens = [SPELLING_VARIANTS.get(t, t) for t in tokenize(cleaned)]
    return " ".join(tokens)


def detect_language(text: str) -> Language:
    if re.search(r"[\u0600-\u06ff]", text):
        return "roman_urdu"  # Urdu script: the app answers in Roman Urdu, not English
    tokens = [t for t in tokenize(clean_text(text)) if t.isalpha() or "'" in t]
    if not tokens:
        return "english"
    tokens = [SPELLING_VARIANTS.get(t, t) for t in tokens]
    urdu = sum(t in _ROMAN_URDU_MARKERS for t in tokens)
    english = sum(t in _ENGLISH_MARKERS for t in tokens)
    if urdu == 0 and english == 0:
        return "english"
    share = urdu / (urdu + english)
    # Only clearly one-sided text counts as a single language; code-switching is common.
    if share >= 0.8:
        return "roman_urdu"
    if share <= 0.2:
        return "english"
    return "mixed"


def is_language_neutral(text: str) -> bool:
    """True for text with no Roman Urdu or English marker word ("😭", "ok", "Ali")."""
    if re.search(r"[\u0600-\u06ff]", text):
        return False
    tokens = {SPELLING_VARIANTS.get(t, t) for t in tokenize(clean_text(text))}
    return not tokens & (_ROMAN_URDU_MARKERS | _ENGLISH_MARKERS)

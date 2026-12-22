"""Two-stage crisis detection (FR-10..FR-13, report 3.4.3 / lit. review 8.2).

Stage 1: keyword scan over normalised Roman Urdu + English text.
Stage 2: XLM-R crisis probability.

Safety rules:
- The classifier is only trusted for languages it was validated on (`classifier_languages`,
  default English). The crisis head was trained on English data only; on Roman Urdu it flagged
  ordinary sad messages (~0.99) and under-scored real ones, so for Roman Urdu / mixed text
  it only counts together with a danger word (marna, maut, khatam...). Add "roman_urdu" once a Roman Urdu crisis test set shows it works.
- A Stage 1 keyword hit is a crisis. The report's "confirm with classifier > 0.75" rule can be
  switched on with `keyword_needs_confirmation`, but it is off: a model must not veto a keyword
  hit until its recall has been measured on the same language (recall over precision).
- If the classifier is very confident (>= classifier_only_threshold) on a trusted language, a crisis
  is flagged even without a keyword when the message is long enough (>= classifier_min_words) or
  contains a danger word (die, alive, pills... `danger_words`).
- The classifier learned from long Reddit posts (under 1% have 5 words or fewer), so it scores short
  sad messages like "I'm sad" (0.989) or "I need someone to talk to" (0.9999) as a crisis. No
  threshold separates those from real danger. Without a keyword or danger word they get a "check-in" instead:
  a normal reply that gently asks more, with no crisis card (`needs_check_in`).
- Indirect wording ("hamesha ke liye so jaun", "never wake up") is caught by regex patterns
  that tolerate spelling variations.
- Every message is scanned twice: as normalize() leaves it, and again with the large spelling dictionary
  (normalize_spelling). Either one can raise the alarm, so the dictionary can add hits but never hide one.
- On a crisis the reply stays conversational: the LLM answers with a dedicated crisis prompt
  (validate, ask directly about safety, one grounding step, keep talking) and the helplines are
  always shown with it. If no LLM is available, the fixed safety message below is used.
"""

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from app.models import Helpline
from app.services.emotion_service import EmotionClassifier
from app.services.preprocessing import Language, detect_language, normalize, normalize_spelling

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Figures of speech that contain a danger phrase ("I want to die laughing", "dying of boredom").
_IDIOMS = re.compile(
    r"\b(?:die|died|dying|dead)\s+(?:laughing|(?:of|from)\s+(?:laughter|laughing|embarrassment|boredom|hunger|cringe|shame))\b"
    r"|\b(?:is|are|was|'s)\s+killing\s+me\b"
    r"|\bdead\s+(?:tired|serious|battery|end)\b|\balive\s+and\s+well\b"
    r"|\b(?:glad|happy|grateful|thankful|lucky)\s+to\s+be\s+alive\b|\bfeel\s+(?:so\s+)?alive\b"
    r"|\b(?:bhook|garmi|sardi|hansi|sharam|neend|pyaas|bore|boriyat|thakan)\s+se\s+mar(?:ne|\s+\w+)?\b"
)

# "I'm safe", "I would never do it": the user answering our safety question.
_REASSURANCE = re.compile(
    r"\b(?:i'?m|i\s+am)\s+(?:\w+\s+)?safe\b|\bi\s*(?:would|will|'d|'ll)\s+never\s+(?:do|hurt|harm|kill|try)\b|\bmain\s+(?:\w+\s+)?(?:safe|mehfooz)\s+hoon\b"
)
_NOT_SAFE = re.compile(r"\b(?:not|never|nahi|don'?t)\s+(?:\w+\s+)?(?:safe|mehfooz)\b|\bsafe\s+nahi\b")
# A bare "yes" to the question whether they are thinking about ending their life.
_YES = re.compile(r"^(?:haan|han|ha|haa|jee|ji|yes|yeah|yea|yep|yup|maybe|shayad|sometimes|kabhi\s+kabhi)(?:\s+(?:haan|han|jee|ji|yes|yaar|i\s+am|i\s+do|hoon))*\s*[.!]*$")
_ASKED_SAFETY = re.compile(
    r"(?:ending\s+your\s+life|end\s+your\s+life|suicide|kill\s+yourself|zindagi\s+(?:ko\s+)?khatam|khatam\s+(?:hona|karn)|khudkushi|apni\s+jaan|jeena\s+nahi)"
)

_WS_RE = re.compile(r"\s+")

TriggerType = Literal["keyword", "classifier", "keyword+classifier"]


@dataclass
class CrisisAssessment:
    is_crisis: bool
    stage1_hit: bool
    matched_keywords: list[str]
    crisis_prob: float | None
    trigger_type: TriggerType | None
    # The model is worried but there is no danger phrase: reply normally, ask gently, no crisis card.
    needs_check_in: bool = False


SAFETY_MESSAGES: dict[str, str] = {
    "roman_urdu": (
        "Aap ne jo share kiya, us ke liye shukriya — yeh bohat himmat ki baat hai. "
        "Mujhe aap ki fikr hai. Meri guzarish hai ke aap abhi kisi insaan se baat karein jo madad kar sakta hai. "
        "Neeche diye gaye numbers par abhi call karein — yeh muft aur raazdaraana hain. "
        "Agar aap foran khatre mein hain to 1122 ya 115 par call karein ya kisi qareebi insaan ke paas jaayein. "
        "Aap akele nahi hain."
    ),
    "english": (
        "Thank you for telling me — that took courage. I'm worried about you, and I want you to talk to "
        "a person who can help right now. Please call one of the numbers below; they are free and confidential. "
        "If you are in immediate danger, call 1122 or 115, or go to someone near you. You are not alone."
    ),
}


class CrisisHandler:
    def __init__(
        self,
        classifier: EmotionClassifier,
        threshold: float,
        classifier_only_threshold: float,
        classifier_languages: tuple[str, ...] | list[str] = ("english",),
        keyword_needs_confirmation: bool = False,
        classifier_min_words: int = 10,
        check_in_threshold: float = 0.90,
    ):
        self.classifier = classifier
        self.threshold = threshold
        self.classifier_only_threshold = classifier_only_threshold
        self.classifier_languages = set(classifier_languages)
        self.keyword_needs_confirmation = keyword_needs_confirmation
        self.classifier_min_words = classifier_min_words
        self.check_in_threshold = check_in_threshold
        raw = json.loads((DATA_DIR / "crisis_keywords.json").read_text(encoding="utf-8"))
        phrases = {normalize(k) for lang in ("english", "roman_urdu") for k in raw[lang]}
        self.keywords = sorted(p for p in phrases if p)
        self._pattern = re.compile(r"(?<![a-z0-9])(" + "|".join(re.escape(k) for k in self.keywords) + r")(?![a-z0-9])")
        self._danger_word = re.compile(r"\b(" + "|".join(map(re.escape, raw["danger_words"])) + r")\b")
        self._urdu_script: list[str] = raw["urdu_script"]  # matched on the raw text, normalize() is Latin only
        # Indirect wording with spelling variations ("hamesha ke liye so jaun", "never wake up").
        patterns = raw.get("patterns", {})
        self._indirect = [re.compile(p) for lang in ("english", "roman_urdu") for p in patterns.get(lang, [])]
        helplines = json.loads((DATA_DIR / "helplines.json").read_text(encoding="utf-8"))["helplines"]
        self.helplines = [Helpline(**h) for h in helplines]

    @staticmethod
    def _prepare(text: str) -> list[str]:
        """The message as the patterns see it: basic spelling first, then the full spelling dictionary."""
        # iPhone keyboards type curly apostrophes: "don’t want to live" must match "don't want to live".
        text = text.replace("’", "'").replace("‘", "'")
        return [_IDIOMS.sub(" ", version) for version in dict.fromkeys((normalize(text), normalize_spelling(text)))]

    def keyword_scan(self, text: str) -> list[str]:
        hits: set[str] = set()
        for norm in self._prepare(text):
            hits.update(self._pattern.findall(norm))
            hits.update(m.group(0).strip() for p in self._indirect for m in p.finditer(norm))
        hits.update(k for k in self._urdu_script if k in _WS_RE.sub(" ", text))
        return sorted(hits)

    def assess(
        self, text: str, language: Language | None = None, previous_reply: str | None = None
    ) -> CrisisAssessment:
        """`previous_reply`: the bot's last message, so that a bare "haan" to its safety question counts."""
        matches = self.keyword_scan(text)
        versions = self._prepare(text)
        norm = versions[0]
        if not matches and previous_reply and _YES.match(norm) and _ASKED_SAFETY.search(normalize(previous_reply)):
            matches = ["yes to safety question"]
        reassured = bool(_REASSURANCE.search(norm)) and not _NOT_SAFE.search(norm)
        stage1 = bool(matches)
        prob = self.classifier.get_crisis_probability(text)
        trusted = prob is not None and (language or detect_language(text)) in self.classifier_languages

        # Other languages: the model alone over-reacts to sadness, but it may back up a danger word.
        danger_word = prob is not None and any(self._danger_word.search(v) for v in versions)
        trigger: TriggerType | None = None
        if stage1:
            if trusted and prob > self.threshold:
                trigger = "keyword+classifier"
            elif not (trusted and self.keyword_needs_confirmation):
                trigger = "keyword"  # recall first: keywords alone are enough
        elif not reassured and prob is not None and prob >= self.classifier_only_threshold and (
            danger_word or (trusted and len(text.split()) >= self.classifier_min_words)
        ):
            trigger = "classifier"

        check_in = trigger is None and (
            stage1 or (prob is not None and (trusted or danger_word) and prob >= self.check_in_threshold)
        )
        return CrisisAssessment(trigger is not None, stage1, matches, prob, trigger, check_in)

    def safety_message(self, language: Language) -> str:
        return SAFETY_MESSAGES["english" if language == "english" else "roman_urdu"]

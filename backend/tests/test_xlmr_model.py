"""Checks for the trained XLM-R model. Skipped when models/hamdard-xlmr/ isn't there
(it is git-ignored; create it with ml/export_onnx.py)."""

from pathlib import Path

import pytest

from app.models import Emotion
from app.services.crisis_handler import CrisisHandler
from app.services.emotion_service import XLMRClassifier, create_emotion_classifier

MODEL_DIR = Path(__file__).resolve().parent.parent / "models" / "hamdard-xlmr"
pytestmark = pytest.mark.skipif(not (MODEL_DIR / "model.int8.onnx").exists(), reason="trained model not present")


@pytest.fixture(scope="module")
def clf():
    c = create_emotion_classifier(MODEL_DIR)
    assert isinstance(c, XLMRClassifier)
    return c


def test_probabilities_are_valid(clf):
    p = clf.predict("aaj ka din theek tha")
    for task in ("sentiment", "emotion", "crisis"):
        assert abs(sum(p[task].values()) - 1) < 1e-4


@pytest.mark.parametrize("text,emotion", [
    ("bohat akela feel kar raha hoon", Emotion.lonely),       # lexicon word decides
    ("mujhe us pe bohat gussa aa raha hai", Emotion.angry),
    ("exams ka bohat pressure hai", Emotion.stressed),
    ("aaj result aya, mera dil garden garden ho gaya", Emotion.happy),  # no lexicon word: model decides
])
def test_emotion_labels(clf, text, emotion):
    assert clf.classify_emotion(text).label == emotion


def test_english_crisis_detected_without_keyword(clf):
    h = CrisisHandler(clf, 0.75, 0.98)
    a = h.assess("I feel like there is no reason for me to carry on with any of this")
    assert a.is_crisis and a.trigger_type == "classifier"
    assert not h.assess("had a rough day, feeling a bit down").is_crisis


@pytest.mark.parametrize("text", [
    "I'm sad", "I'm so sad", "I'm feeling down", "I'm depressed", "I'm stressed", "I'm tired", "I feel hopeless",
    "life is hard", "I need someone to talk to", "nobody understands me", "work is killing me",
    "I feel worthless sometimes", "I had a bad day",
])
def test_everyday_sadness_is_not_a_crisis(clf, text):
    assert not CrisisHandler(clf, 0.75, 0.98).assess(text).is_crisis


@pytest.mark.parametrize("text", [
    "death seems like the only option", "please let me die", "I'm thinking of jumping from the roof",
    "I see no reason to stay alive", "I can't do this anymore, goodbye",
])
def test_short_danger_messages_are_still_a_crisis(clf, text):
    assert CrisisHandler(clf, 0.75, 0.98).assess(text).is_crisis


def test_roman_urdu_sad_message_is_not_a_crisis(clf):
    h = CrisisHandler(clf, 0.75, 0.98)
    assert not h.assess("aaj bohat udaas hoon, koi baat karne wala nahi").is_crisis
    assert h.assess("mera dil karta hai khudkushi kar loon").is_crisis  # keyword, model can't veto


def test_unknown_dir_falls_back_to_lexicon():
    assert create_emotion_classifier("does/not/exist").name == "lexicon-baseline"

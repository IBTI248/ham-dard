"""Emotion and crisis classification (FR-06).

XLMRClassifier: the fine-tuned multi-task XLM-R model (ml/, report 4.7), exported to int8 ONNX in
models/hamdard-xlmr/. One forward pass gives sentiment, emotion and crisis probabilities.
The model predicts 5 emotions (happy, okay, sad, anxious, angry): those are the ones with
human-labelled Roman Urdu training data. The app uses 8, so the two are combined:
- the message names an emotion explicitly (a lexicon word: akela, gussa, ghabrahat, stressed...)
  -> the lexicon decides, including lonely / hopeless / stressed, which the model doesn't have;
- otherwise -> the model decides (it catches feelings expressed without emotion words).
Why lexicon first: the model was trained on social-media posts (RUEmoCorp) and misreads some short
chat messages with obvious emotion words ("bohat akela feel kar raha hoon" -> happy).

LexiconEmotionClassifier: keyword-only fallback, used when the model files or onnxruntime are
missing. It has no crisis model, so get_crisis_probability() returns None and the crisis handler
falls back to keyword-only detection (recall-first).
"""

import json
import logging
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Protocol

from app.models import Emotion
from app.services.preprocessing import normalize


log = logging.getLogger("hamdard")


@dataclass
class EmotionResult:
    label: Emotion
    scores: dict[str, float]  # probability-like scores that sum to 1


class EmotionClassifier(Protocol):
    name: str

    def classify_emotion(self, text: str) -> EmotionResult: ...

    def get_crisis_probability(self, text: str) -> float | None:
        """Probability (0-1) that the text expresses a crisis, or None if no model is loaded."""
        ...


# Words/phrases are matched against normalize()d text (see preprocessing.SPELLING_VARIANTS).
EMOTION_LEXICON: dict[Emotion, list[str]] = {
    Emotion.sad: [
        "sad", "udaas", "unhappy", "crying", "cry", "ro raha", "ro rahi", "rona", "dukh", "dukhi", "gham",
        "heartbroken", "upset", "down", "dil toota", "dil dukha", "low", "mayoos", "depressed",
    ],
    Emotion.anxious: [
        "anxious", "anxiety", "worried", "worry", "nervous", "panic", "scared", "afraid", "fear", "dar",
        "darr", "ghabrahat", "ghabra", "tension", "fikr", "fikar", "bechaini", "bechain", "overthinking",
    ],
    Emotion.angry: [
        "angry", "anger", "gussa", "ghussa", "furious", "irritated", "annoyed", "chir", "frustrated",
        "hate", "nafrat", "pagal kar", "mad at",
    ],
    Emotion.hopeless: [
        "hopeless", "no hope", "umeed nahi", "koi umeed", "na umeed", "pointless", "no point", "faida nahi",
        "kuch nahi ho sakta", "worthless", "bekaar", "give up", "haar gaya", "haar gayi", "empty", "khaali",
    ],
    Emotion.lonely: [
        "lonely", "alone", "akela", "akeli", "tanha", "tanhai", "no friends", "koi dost nahi", "isolated",
        "nobody cares", "kisi ko parwah nahi", "koi nahi samajhta", "left out",
    ],
    Emotion.stressed: [
        "stress", "stressed", "pressure", "overwhelmed", "exhausted", "tired", "thak", "thaka", "thaki",
        "exam", "exams", "deadline", "burnout", "kaam zyada", "bojh", "neend nahi", "can't sleep",
    ],
    Emotion.okay: ["okay", "fine", "theek", "thik", "alright", "normal", "sahi", "chal raha"],
    Emotion.happy: [
        "happy", "khush", "khushi", "great", "good", "acha lag", "excited", "grateful", "shukr",
        "alhamdulillah", "relieved", "sukoon", "maza", "amazing", "proud",
    ],
}


class LexiconEmotionClassifier:
    name = "lexicon-baseline"

    def __init__(self, lexicon: dict[Emotion, list[str]] | None = None):
        self.lexicon = lexicon or EMOTION_LEXICON

    def hits(self, text: str) -> dict[Emotion, int]:
        """Keyword hits per emotion, with "not happy" / "khush nahi" counted as sad."""
        padded = f" {normalize(text)} "
        hits = {e: sum(padded.count(f" {w} ") for w in words) for e, words in self.lexicon.items()}
        # Negation: "khush nahi" / "not happy" counts as sad, not happy.
        for e in (Emotion.happy, Emotion.okay):
            for w in self.lexicon[e]:
                negated = min(padded.count(f" not {w} ") + padded.count(f" {w} nahi "), hits[e])
                hits[e] -= negated
                hits[Emotion.sad] += negated
        return hits

    def classify_emotion(self, text: str) -> EmotionResult:
        hits = self.hits(text)
        total = sum(hits.values())
        if total == 0:
            scores = {e.value: (1.0 if e == Emotion.okay else 0.0) for e in Emotion}
            return EmotionResult(Emotion.okay, scores)
        scores = {e.value: hits[e] / total for e in Emotion}
        order = list(Emotion)
        label = max(Emotion, key=lambda e: (hits[e], -order.index(e)))
        return EmotionResult(label, scores)

    def get_crisis_probability(self, text: str) -> float | None:
        return None


def _softmax(x):
    import numpy as np

    e = np.exp(x - x.max())
    return e / e.sum()


class XLMRClassifier:
    """Multi-task XLM-R (int8 ONNX). Same normalize() as training (ml/prepare_data.py)."""

    name = "xlmr-multitask-int8"

    def __init__(self, model_dir: str | Path, threads: int = 2):
        import onnxruntime as ort
        from tokenizers import Tokenizer

        model_dir = Path(model_dir)
        self.config = json.loads((model_dir / "config.json").read_text())
        self.tasks: dict[str, list[str]] = self.config["tasks"]
        self.outputs: list[str] = self.config["outputs"]
        self.tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
        self.tokenizer.no_padding()
        self.tokenizer.enable_truncation(max_length=self.config["max_len"])
        options = ort.SessionOptions()
        options.intra_op_num_threads = threads
        self.session = ort.InferenceSession(
            str(model_dir / "model.int8.onnx"), options, providers=["CPUExecutionProvider"])
        self.lexicon = LexiconEmotionClassifier()
        # classify_emotion() and the crisis check both need the same message: run the model once.
        self._run = lru_cache(maxsize=8)(self._forward)

    def _forward(self, normalized: str) -> dict[str, dict[str, float]]:
        import numpy as np

        enc = self.tokenizer.encode(normalized)
        feed = {"input_ids": np.array([enc.ids], dtype=np.int64),
                "attention_mask": np.array([enc.attention_mask], dtype=np.int64)}
        logits = dict(zip(self.outputs, self.session.run(self.outputs, feed)))
        return {task: dict(zip(labels, map(float, _softmax(logits[f"{task}_logits"][0]))))
                for task, labels in self.tasks.items()}

    def predict(self, text: str) -> dict[str, dict[str, float]]:
        """Probabilities for every task: {"sentiment": {...}, "emotion": {...}, "crisis": {...}}."""
        return self._run(normalize(text))

    def classify_emotion(self, text: str) -> EmotionResult:
        probs = self.predict(text)["emotion"]
        scores = {e.value: probs.get(e.value, 0.0) for e in Emotion}
        hits = self.lexicon.hits(text)
        if sum(hits.values()) > 0:
            return EmotionResult(self.lexicon.classify_emotion(text).label, scores)
        return EmotionResult(Emotion(max(probs, key=probs.get)), scores)

    def get_crisis_probability(self, text: str) -> float | None:
        return self.predict(text)["crisis"]["crisis"]


def create_emotion_classifier(model_dir: str | Path | None = None) -> EmotionClassifier:
    """XLM-R when its files and onnxruntime are available, otherwise the keyword baseline."""
    if model_dir and (Path(model_dir) / "model.int8.onnx").exists():
        try:
            return XLMRClassifier(model_dir)
        except Exception:  # missing onnxruntime/tokenizers or a broken file: keep the API up
            log.exception("Could not load the XLM-R model from %s; using the keyword baseline.", model_dir)
    elif model_dir:
        log.warning("No model at %s; using the keyword emotion baseline.", model_dir)
    return LexiconEmotionClassifier()

"""Retrieval-Augmented Generation context (FR-07, report 4.7).

Knowledge base: knowledge_base/chunks/*.jsonl, one note per line:
  {"id", "category", "title", "emotion_tags": [...], "text", "examples": [...], "source"}
`examples` are short user-style messages (Roman Urdu + English) that should find the note. They are
embedded with the note but never shown to the LLM: they bridge Roman Urdu questions to the note.

Primary path: hybrid search. Two rankings are merged with reciprocal rank fusion (RRF):
1. FAISS IndexFlatL2 over L2-normalised multilingual-e5-small embeddings (so L2 ranking equals
   cosine ranking). Each note has several vectors: its title+text and each example message; a note
   scores its best match. Short user messages match short examples far better than whole notes.
2. Keyword (TF-IDF style) overlap, which catches Roman Urdu words the embedder doesn't know well.
On scripts/eval_rag.py this scored hit@3 78% vs 70% keyword-only and 62% embeddings-only
(full comparison of 4 embedding models in the ml/ README). Embeddings run on ONNX
(ml/export_embedder.py), so no PyTorch is needed at runtime. The FAISS index is (re)built on start
whenever the notes change; the files on disk are only a cache.

Fallback path (no embedder or FAISS): keyword retrieval alone.

Messages with fewer than `min_terms` meaningful words, after removing greetings ("hi", "thanks",
"good morning", "acha theek hai"), get no notes. Notes
tagged with the detected emotion are moved up.
"""

import hashlib
import json
import logging
import math
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from app.services.preprocessing import normalize, tokenize

log = logging.getLogger("hamdard")

_STOPWORDS = {
    "the", "a", "an", "and", "or", "to", "of", "in", "is", "are", "i", "you", "it", "for", "on", "my", "me",
    "main", "hai", "hain", "ka", "ki", "ke", "ko", "se", "aur", "ya", "bhi", "to", "yeh", "woh", "mein", "kya",
    "nahi", "hoon", "ho", "tha", "thi", "this", "that", "with", "be", "am", "so", "very", "bohat",
}


@dataclass
class Chunk:
    id: str
    title: str
    text: str
    emotion_tags: list[str] = field(default_factory=list)
    source: str = ""
    category: str = ""
    examples: list[str] = field(default_factory=list)
    score: float = 0.0

    def embedding_text(self) -> str:
        return " ".join([self.title + ".", self.text, *self.examples])


def _files(path: str | Path) -> list[Path]:
    path = Path(path)
    return sorted(path.glob("*.jsonl")) if path.is_dir() else [path]


def load_chunks(path: str | Path) -> list[Chunk]:
    """Load notes from a .jsonl file or a folder of them. Ids must be unique."""
    chunks, seen = [], set()
    for file in _files(path):
        with open(file, encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                if not line.strip():
                    continue
                d = json.loads(line)
                if d["id"] in seen:
                    raise ValueError(f"duplicate knowledge-base id {d['id']} ({file.name}:{n})")
                seen.add(d["id"])
                chunks.append(Chunk(
                    d["id"], d["title"], d["text"], d.get("emotion_tags", []), d.get("source", ""),
                    d.get("category", ""), d.get("examples", []),
                ))
    return chunks


# Greeting / small-talk words: they don't count towards RAGService.min_terms.
_SMALL_TALK = {
    "hello", "hey", "salam", "assalam", "alaikum", "aoa", "good", "morning", "evening", "night", "how",
    "acha", "achha", "theek", "thik", "haal", "kaise", "kaisi", "thanks", "thank", "shukriya", "okay",
    "bye", "khuda", "hafiz", "allah", "jazakallah", "nice", "cool", "great", "sure", "yes", "haan", "nahi",
}


def _terms(text: str) -> list[str]:
    return [t for t in tokenize(normalize(text)) if t.isalpha() and t not in _STOPWORDS and len(t) > 2]


def _boost_emotion(results: list[Chunk], emotion: str | None) -> list[Chunk]:
    if not emotion:
        return results
    return [c for c in results if emotion in c.emotion_tags] + [c for c in results if emotion not in c.emotion_tags]


class KeywordRetriever:
    name = "keyword-fallback"

    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        # Title words are counted twice: a chunk titled "Sleep problems" should win a sleep query.
        self._docs = [Counter(_terms(f"{c.title} {c.title} {c.embedding_text()} {' '.join(c.emotion_tags)}"))
                      for c in chunks]
        df = Counter(t for d in self._docs for t in d)
        n = max(len(chunks), 1)
        self._idf = {t: math.log((n + 1) / (c + 0.5)) for t, c in df.items()}

    def search(self, query: str, k: int, emotion: str | None = None) -> list[Chunk]:
        q = Counter(_terms(query))
        scored = []
        for chunk, doc in zip(self.chunks, self._docs):
            # tf is log-damped: repeated topic words help, but not linearly.
            score = sum(self._idf.get(t, 0.0) * qc * (1 + math.log(doc[t])) for t, qc in q.items() if t in doc)
            if emotion and emotion in chunk.emotion_tags:
                score += 1.0
            scored.append((score, chunk))
        scored.sort(key=lambda x: x[0], reverse=True)
        out = []
        for score, chunk in scored[:k]:
            if score <= 0:
                break
            out.append(Chunk(**{**chunk.__dict__, "score": round(score, 3)}))
        return out


class OnnxEmbedder:
    """Mean-pooled, L2-normalised sentence embeddings from an ONNX encoder (see ml/export_embedder.py)."""

    def __init__(self, model_dir: str | Path, threads: int = 2):
        import onnxruntime as ort
        from tokenizers import Tokenizer

        model_dir = Path(model_dir)
        self.config = json.loads((model_dir / "config.json").read_text())
        self.name = self.config["model"]
        self.query_prefix = self.config.get("query_prefix", "")
        self.passage_prefix = self.config.get("passage_prefix", "")
        self.tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=self.config["max_len"])
        self.tokenizer.enable_padding()
        options = ort.SessionOptions()
        options.intra_op_num_threads = threads
        self.session = ort.InferenceSession(str(model_dir / "model.onnx"), options,
                                            providers=["CPUExecutionProvider"])

    def encode(self, texts: list[str], batch_size: int = 32):
        import numpy as np

        out = []
        for i in range(0, len(texts), batch_size):
            encs = self.tokenizer.encode_batch(texts[i:i + batch_size])
            ids = np.array([e.ids for e in encs], dtype=np.int64)
            mask = np.array([e.attention_mask for e in encs], dtype=np.int64)
            tokens = self.session.run(None, {"input_ids": ids, "attention_mask": mask})[0]
            m = mask[..., None].astype(np.float32)
            v = (tokens * m).sum(1) / np.clip(m.sum(1), 1e-9, None)
            out.append(v / np.linalg.norm(v, axis=1, keepdims=True))
        return np.concatenate(out).astype("float32")

    def encode_query(self, text: str):
        return self.encode([self.query_prefix + text])

    def encode_passages(self, texts: list[str]):
        return self.encode([self.passage_prefix + t for t in texts])


def _passages(chunks: list[Chunk]) -> tuple[list[str], list[int]]:
    """Several texts per note (title+text, then each example), and which note each belongs to."""
    texts, owners = [], []
    for i, c in enumerate(chunks):
        for t in [f"{c.title}. {c.text}", *c.examples]:
            texts.append(t)
            owners.append(i)
    return texts, owners


def _fingerprint(chunks: list[Chunk], model: str) -> str:
    h = hashlib.sha256(model.encode())
    for t in _passages(chunks)[0]:
        h.update(t.encode("utf-8") + b"\0")
    return h.hexdigest()


class FaissRetriever:
    name = "faiss"

    def __init__(self, chunks: list[Chunk], embedder: OnnxEmbedder, index_path: str, meta_path: str):
        import faiss
        import numpy as np

        self.chunks, self.embedder = chunks, embedder
        texts, owners = _passages(chunks)
        self.owners = np.array(owners)
        fingerprint = _fingerprint(chunks, embedder.name)
        index_file, meta_file = Path(index_path), Path(meta_path)
        meta = json.loads(meta_file.read_text()) if meta_file.exists() else {}
        if index_file.exists() and meta.get("fingerprint") == fingerprint:
            self.index = faiss.read_index(str(index_file))
        else:
            log.info("Building FAISS index: %d notes, %d vectors ...", len(chunks), len(texts))
            vectors = embedder.encode_passages(texts)
            self.index = faiss.IndexFlatL2(vectors.shape[1])
            self.index.add(vectors)
            index_file.parent.mkdir(parents=True, exist_ok=True)
            faiss.write_index(self.index, str(index_file))
            meta_file.write_text(json.dumps({"model": embedder.name, "notes": len(chunks), "vectors": len(texts),
                                             "fingerprint": fingerprint}, indent=1))

    def search(self, query: str, k: int, emotion: str | None = None) -> list[Chunk]:
        # Search every vector: the knowledge base is small (hundreds of vectors), so this is exact and fast.
        distances, ids = self.index.search(self.embedder.encode_query(query), self.index.ntotal)
        best: dict[int, float] = {}
        for dist, idx in zip(distances[0], ids[0]):
            if idx >= 0:
                note = int(self.owners[idx])
                best.setdefault(note, 1.0 - float(dist) / 2.0)  # results come best-first; cosine for unit vectors
        ranked = sorted(best.items(), key=lambda x: x[1], reverse=True)[:k]
        return [Chunk(**{**self.chunks[i].__dict__, "score": round(score, 3)}) for i, score in ranked]


class HybridRetriever:
    """Reciprocal rank fusion of embedding search and keyword search."""

    name = "faiss-hybrid"
    RRF_K = 60  # standard RRF constant: dampens the gap between rank 1 and rank 2

    def __init__(self, dense: FaissRetriever, keyword: KeywordRetriever):
        self.dense, self.keyword = dense, keyword

    def search(self, query: str, k: int, emotion: str | None = None) -> list[Chunk]:
        pool = len(self.dense.chunks)  # rank every note in both lists, as in the evaluation
        fused: dict[str, float] = {}
        notes: dict[str, Chunk] = {}
        for ranking in (self.dense.search(query, pool), self.keyword.search(query, pool)):
            for rank, c in enumerate(ranking):
                fused[c.id] = fused.get(c.id, 0.0) + 1.0 / (self.RRF_K + rank + 1)
                notes.setdefault(c.id, c)
        top = sorted(fused, key=fused.get, reverse=True)[:k]
        return [Chunk(**{**notes[i].__dict__, "score": round(fused[i], 4)}) for i in top]


class RAGService:
    def __init__(self, retriever, k: int, min_terms: int = 1):
        self.retriever = retriever
        self.k = k
        self.min_terms = min_terms

    @property
    def backend(self) -> str:
        return self.retriever.name

    def retrieve_context(self, query: str, emotion: str | None = None, k: int | None = None) -> list[Chunk]:
        k = k or self.k
        if len([t for t in _terms(query) if t not in _SMALL_TALK]) < self.min_terms:  # "hi", "thanks", "acha theek hai"
            return []
        if self.retriever.name == "keyword-fallback":
            return self.retriever.search(query, k, emotion)  # it already boosts the emotion
        # Fetch a few extra so notes tagged with the detected emotion can move up within the best matches.
        return _boost_emotion(self.retriever.search(query, k + 2), emotion)[:k]


def create_rag_service(
    kb_path: str, index_path: str, meta_path: str, embedder_dir: str, k: int, min_terms: int = 1,
) -> RAGService:
    chunks = load_chunks(kb_path)
    keyword = KeywordRetriever(chunks)
    if embedder_dir and (Path(embedder_dir) / "model.onnx").exists():
        try:
            dense = FaissRetriever(chunks, OnnxEmbedder(embedder_dir), index_path, meta_path)
            return RAGService(HybridRetriever(dense, keyword), k, min_terms)
        except ImportError:
            log.warning("faiss-cpu / onnxruntime not installed; using keyword retrieval.")
        except Exception:  # broken model file etc.: keep the API up
            log.exception("Could not start FAISS retrieval; using keyword retrieval.")
    return RAGService(keyword, k, min_terms)

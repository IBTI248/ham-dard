"""Hybrid (FAISS + keyword) retrieval with the real embedder. Skipped when models/embedder/ is missing
(git-ignored; create it with ml/export_embedder.py)."""

from pathlib import Path

import pytest

from app.services.rag_service import HybridRetriever, create_rag_service

ROOT = Path(__file__).resolve().parent.parent
EMBEDDER = ROOT / "models" / "embedder"
pytestmark = pytest.mark.skipif(not (EMBEDDER / "model.onnx").exists(), reason="embedder not present")


@pytest.fixture(scope="module")
def rag(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("index")
    return create_rag_service(str(ROOT / "knowledge_base" / "chunks"), str(tmp / "i.bin"), str(tmp / "m.json"),
                              str(EMBEDDER), 3)


def test_uses_hybrid(rag):
    assert isinstance(rag.retriever, HybridRetriever) and rag.backend == "faiss-hybrid"


@pytest.mark.parametrize("query,expected", [
    ("raat ko neend nahi aati", "well-005"),
    ("I got rejected from every medical college", "life-003"),
    ("mera dost kehta hai woh zinda nahi rehna chahta", "rel-008"),
    ("can I stop taking my pills if I feel better", "help-006"),
])
def test_finds_the_right_note(rag, query, expected):
    assert expected in [c.id for c in rag.retrieve_context(query)]


def test_small_talk_gets_nothing(rag):
    assert rag.retrieve_context("hello how are you") == []

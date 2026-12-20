"""Measure RAG retrieval quality: does the right note come back in the top 3?

Run (from backend/):  .venv/bin/python -m scripts.eval_rag

The queries are written differently from the notes' `examples`, so this tests generalisation, not
memorisation. Each query lists every note that would be a good answer. Small-talk queries must
return nothing above RAG_MIN_SCORE.
"""

import statistics

from app.config import get_settings
from app.services.rag_service import FaissRetriever, HybridRetriever, KeywordRetriever, OnnxEmbedder, RAGService, load_chunks

QUERIES: list[tuple[str, set[str]]] = [
    # Roman Urdu
    ("kal mera paper hai aur kuch bhi yaad nahi ho raha", {"life-001", "feel-001"}),
    ("raat ko 3 baje tak neend nahi aati", {"well-005"}),
    ("mujhe lagta hai main sab ke liye bojh hoon", {"feel-004", "think-011", "feel-012"}),
    ("abbu chahte hain main engineer banun lekin mujhe art pasand hai", {"life-004"}),
    ("hostel mein bilkul akela mehsoos hota hai", {"life-012", "feel-006"}),
    ("dil ki dhadkan tez ho jati hai aur haath kaanpte hain", {"feel-002", "feel-001", "cope-001", "cope-003"}),
    ("chhoti chhoti baat par chillana shuru kar deta hoon", {"feel-007", "cope-010", "cope-005"}),
    ("ammi ne kaha phupho ki beti ko dekho kitni laiq hai", {"life-011", "think-012"}),
    ("pichle mahine nani ka inteqal hua, ab tak sambhal nahi paya", {"feel-008"}),
    ("rishta aaya hai lekin main abhi shaadi nahi karna chahti", {"life-008"}),
    ("kya psychiatrist ke paas jana sharam ki baat hai", {"help-005", "help-001", "faith-003"}),
    ("ek ghalti ki wajah se khud ko nalaiq samajhta hoon", {"think-002", "think-007", "well-003"}),
    ("har waqt sochta rehta hoon ke kuch bura hone wala hai", {"think-001", "think-006", "cope-011", "think-013"}),
    ("mera dost kehta hai woh zinda nahi rehna chahta", {"rel-008"}),
    ("kaam shuru karne ka mann hi nahi karta, kal pe daal deta hoon", {"life-014", "well-001"}),
    ("berozgar hoon do saal se, ghar walay taane dete hain", {"life-006"}),
    ("namaz ke baad bhi dil ko sukoon nahi milta", {"faith-003", "faith-004"}),
    ("sab kuch ek saath sar par aa gaya hai", {"feel-015", "cope-012"}),
    ("logon ke saamne presentation dene se haath paon phool jaate hain", {"feel-011", "cope-003", "think-016"}),
    ("mujhe kuch bhi mehsoos nahi hota, na khushi na gham", {"feel-010", "feel-003"}),
    # English
    ("I got rejected from every medical college", {"life-003"}),
    ("how can I stop scrolling Instagram all night", {"life-013", "well-009", "cope-014"}),
    ("my boyfriend broke up with me and I can't eat", {"rel-006"}),
    ("I keep thinking my friends secretly hate me", {"think-003", "rel-005"}),
    ("everything has to be flawless or I feel like a failure", {"think-015", "think-002"}),
    ("my dad hits my mother and I feel scared at home", {"rel-011"}),
    ("is it weird to talk to an AI about my problems", {"help-009"}),
    ("what actually happens when you see a therapist", {"help-003"}),
    ("I feel like there is no point in anything anymore", {"feel-004", "well-012", "feel-003"}),
    ("I want to tell my parents I'm depressed but I'm scared", {"rel-001", "help-005"}),
    ("how do I say no to my relatives without being rude", {"rel-003"}),
    ("I drink like six cups of chai a day and feel jittery", {"well-008"}),
    ("I've been crying every day for a month", {"feel-003", "help-001", "feel-014"}),
    ("I aced my exam today!", {"well-004"}),
    ("I can't decide between two job offers", {"cope-012"}),
    ("someone keeps sending me nasty messages online", {"life-016"}),
    ("I feel guilty whenever I take a day off", {"well-015"}),
    ("I get disturbing thoughts that scare me", {"feel-017"}),
    ("can I stop taking my pills if I feel better", {"help-006"}),
    ("I just moved to Lahore for uni and don't know anyone", {"life-012", "rel-012", "feel-006"}),
]
SMALL_TALK = ["hi", "kya haal hai", "thanks", "ok", "acha theek hai", "good morning", "hello how are you"]


def evaluate(name, retriever, k=3):
    hits, ranks = 0, []
    misses = []
    for query, good in QUERIES:
        ids = [c.id for c in retriever.search(query, 10)]
        rank = next((i + 1 for i, cid in enumerate(ids) if cid in good), None)
        ranks.append(1 / rank if rank else 0.0)
        if rank and rank <= k:
            hits += 1
        else:
            misses.append((query, ids[:3]))
    print(f"\n{name}: hit@{k} = {hits}/{len(QUERIES)} ({hits / len(QUERIES):.0%}), MRR = {statistics.mean(ranks):.3f}")
    for q, top in misses:
        print(f"   miss: {q!r} -> {top}")
    return hits / len(QUERIES)


def main():
    s = get_settings()
    chunks = load_chunks(s.knowledge_base_path)
    print(f"{len(chunks)} notes")
    keyword = KeywordRetriever(chunks)
    dense = FaissRetriever(chunks, OnnxEmbedder(s.embedding_model_dir), s.faiss_index_path, s.faiss_meta_path)
    evaluate("keyword only", keyword)
    evaluate("embeddings only", dense)
    hybrid = HybridRetriever(dense, keyword)
    evaluate("hybrid (used by the API)", hybrid)

    service = RAGService(hybrid, 3, s.rag_min_terms)
    leaked = [q for q in SMALL_TALK if service.retrieve_context(q)]
    print(f"\nsmall talk that still got notes: {leaked or 'none'}")


if __name__ == "__main__":
    main()

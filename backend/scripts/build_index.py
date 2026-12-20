"""Build the FAISS knowledge-base index ahead of time (used by the Docker image so the first chat is fast).

Run (from backend/):  .venv/bin/python -m scripts.build_index
"""

from app.config import get_settings
from app.services.rag_service import create_rag_service


def main() -> None:
    s = get_settings()
    rag = create_rag_service(
        s.knowledge_base_path, s.faiss_index_path, s.faiss_meta_path, s.embedding_model_dir, s.rag_top_k, s.rag_min_terms
    )
    print(f"knowledge-base index ready: {rag.backend}")


if __name__ == "__main__":
    main()

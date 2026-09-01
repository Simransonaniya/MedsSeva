"""
Build the local vector store (ChromaDB) from the markdown files in knowledge_base/.

Usage (Windows PowerShell, from project root, venv activated):
    python scripts/build_knowledge_base.py

Safe to run multiple times (uses upsert).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.ai.rag import rag_service  # noqa: E402

KB_DIR = Path(__file__).resolve().parent.parent / "knowledge_base"


def chunk_text(text: str, max_chars: int = 800) -> list[str]:
    """Very simple paragraph-based chunking, good enough for this small demo KB."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current = ""
    for para in paragraphs:
        if len(current) + len(para) + 2 <= max_chars:
            current = f"{current}\n\n{para}".strip()
        else:
            if current:
                chunks.append(current)
            current = para
    if current:
        chunks.append(current)
    return chunks


def main() -> None:
    md_files = sorted(KB_DIR.rglob("*.md"))
    if not md_files:
        print("No markdown files found under knowledge_base/. Nothing to build.")
        return

    ids: list[str] = []
    texts: list[str] = []
    metadatas: list[dict] = []

    for path in md_files:
        category = path.parent.name
        content = path.read_text(encoding="utf-8")
        chunks = chunk_text(content)
        for i, chunk in enumerate(chunks):
            ids.append(f"{category}_{path.stem}_{i}")
            texts.append(chunk)
            metadatas.append({"category": category, "source": str(path.relative_to(KB_DIR))})

    print(f"Embedding and storing {len(texts)} chunks from {len(md_files)} files...")
    rag_service.add_documents(ids=ids, texts=texts, metadatas=metadatas)
    print("Knowledge base build complete.")


if __name__ == "__main__":
    main()

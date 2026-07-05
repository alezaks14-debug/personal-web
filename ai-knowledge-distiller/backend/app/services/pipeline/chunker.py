"""Step 3: Chunker — split cleaned text into overlapping chunks."""
from app.utils.llm_client import get_chunking_config


def chunk(text: str, chunk_size: int | None = None, chunk_overlap: int | None = None) -> list[str]:
    """Split text into overlapping chunks for downstream processing.

    Uses a simple paragraph-aware splitting strategy:
    1. Split by paragraphs (double newlines)
    2. Merge paragraphs until approaching chunk_size
    3. Optionally overlap with previous chunk
    """
    if not text or not text.strip():
        return []

    config = get_chunking_config()
    chunk_size = chunk_size or config["chunk_size"]
    chunk_overlap = chunk_overlap or config["chunk_overlap"]

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    if not paragraphs:
        return []

    chunks: list[str] = []
    current_chunk: list[str] = []
    current_length = 0

    for para in paragraphs:
        para_len = len(para)

        if current_length + para_len > chunk_size and current_chunk:
            # Flush current chunk
            chunks.append("\n\n".join(current_chunk))
            # Keep overlap: retain last N chars worth of paragraphs
            if chunk_overlap > 0:
                overlap_chars = 0
                overlap_paras = []
                for p in reversed(current_chunk):
                    if overlap_chars + len(p) <= chunk_overlap:
                        overlap_paras.insert(0, p)
                        overlap_chars += len(p) + 2
                    else:
                        break
                current_chunk = overlap_paras
                current_length = overlap_chars
            else:
                current_chunk = []
                current_length = 0

        current_chunk.append(para)
        current_length += para_len + 2  # +2 for the "\n\n" separator

    if current_chunk:
        chunks.append("\n\n".join(current_chunk))

    # Enforce max_chunks limit
    max_chunks = config.get("max_chunks", 500)
    return chunks[:max_chunks]

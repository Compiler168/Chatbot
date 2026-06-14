"""
Intelligent text chunking service for the University of Layyah AI Assistant.
Splits long documents into overlapping chunks that respect sentence/paragraph
boundaries, and preserves metadata (title, URL, category) on each chunk.
"""
import hashlib
import logging
import re

logger = logging.getLogger(__name__)

# Lazy-loaded tokenizer
_tokenizer = None


def _get_tokenizer():
    """Lazy-load tiktoken to avoid import-time cost."""
    global _tokenizer
    if _tokenizer is None:
        try:
            import tiktoken
            _tokenizer = tiktoken.get_encoding("cl100k_base")
        except ImportError:
            logger.warning("tiktoken not installed — falling back to word-based counting")
            _tokenizer = "fallback"
    return _tokenizer


def _count_tokens(text: str) -> int:
    """Count tokens in text."""
    tok = _get_tokenizer()
    if tok == "fallback":
        return len(text.split())
    return len(tok.encode(text, disallowed_special=()))


def _split_into_sentences(text: str) -> list[str]:
    """Split text into sentences, keeping delimiters attached."""
    # Split on sentence-ending punctuation followed by whitespace
    parts = re.split(r'(?<=[.!?])\s+', text)
    return [p.strip() for p in parts if p.strip()]


def chunk_document(
    content: str,
    title: str = "",
    url: str = "",
    category: str = "",
    source_type: str = "html",
    chunk_size: int = 600,
    chunk_overlap: int = 100,
) -> list[dict]:
    """
    Split a document into overlapping chunks with metadata.

    Each chunk dict contains:
      - id: deterministic hash of url + chunk_index
      - content: chunk text
      - title: document title
      - url: source URL
      - category: topic category
      - source_type: 'html' or 'pdf'
      - chunk_index: position in the original document
      - summary: first ~150 chars of the chunk
    """
    if not content or not content.strip():
        return []

    # Normalise whitespace
    content = re.sub(r'\n{3,}', '\n\n', content)
    content = re.sub(r' {2,}', ' ', content)
    content = content.strip()

    # If the whole document fits in one chunk, return as-is
    total_tokens = _count_tokens(content)
    if total_tokens <= chunk_size:
        chunk_id = _make_id(url, 0)
        return [{
            "id": chunk_id,
            "content": content,
            "title": title,
            "url": url,
            "category": category,
            "source_type": source_type,
            "chunk_index": 0,
            "summary": _make_summary(content),
        }]

    # Split into paragraphs first, then sentences
    paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
    sentences = []
    for para in paragraphs:
        sents = _split_into_sentences(para)
        sentences.extend(sents)
        sentences.append("")  # paragraph break marker

    # Build chunks using a sliding window over sentences
    chunks = []
    current_sentences: list[str] = []
    current_tokens = 0
    chunk_index = 0

    for sent in sentences:
        sent_tokens = _count_tokens(sent) if sent else 0

        if current_tokens + sent_tokens > chunk_size and current_sentences:
            # Emit current chunk
            chunk_text = " ".join(s for s in current_sentences if s).strip()
            if chunk_text:
                chunks.append({
                    "id": _make_id(url, chunk_index),
                    "content": chunk_text,
                    "title": title,
                    "url": url,
                    "category": category,
                    "source_type": source_type,
                    "chunk_index": chunk_index,
                    "summary": _make_summary(chunk_text),
                })
                chunk_index += 1

            # Keep overlap: walk backwards to find ~overlap tokens
            overlap_sentences: list[str] = []
            overlap_tokens = 0
            for s in reversed(current_sentences):
                st = _count_tokens(s) if s else 0
                if overlap_tokens + st > chunk_overlap:
                    break
                overlap_sentences.insert(0, s)
                overlap_tokens += st

            current_sentences = overlap_sentences
            current_tokens = overlap_tokens

        current_sentences.append(sent)
        current_tokens += sent_tokens

    # Emit final chunk
    if current_sentences:
        chunk_text = " ".join(s for s in current_sentences if s).strip()
        if chunk_text:
            chunks.append({
                "id": _make_id(url, chunk_index),
                "content": chunk_text,
                "title": title,
                "url": url,
                "category": category,
                "source_type": source_type,
                "chunk_index": chunk_index,
                "summary": _make_summary(chunk_text),
            })

    logger.info(
        f"Chunked '{title}' ({total_tokens} tokens) → {len(chunks)} chunks"
    )
    return chunks


def _make_id(url: str, chunk_index: int) -> str:
    """Create a deterministic ID from URL + chunk index."""
    raw = f"{url}::chunk::{chunk_index}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def _make_summary(text: str, max_chars: int = 150) -> str:
    """Generate a brief summary (first N characters)."""
    clean = text.replace("\n", " ").strip()
    if len(clean) <= max_chars:
        return clean
    return clean[:max_chars].rsplit(" ", 1)[0] + "…"

"""
Knowledge Base Converter
-------------------------
Converts the university_knowledge.json Q&A pairs into RAG-compatible chunks
and injects them into the vector store alongside existing knowledge base content.

This ensures all university knowledge is retrieved and blended seamlessly
through the Gemini LLM — producing natural, contextual answers.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))


def convert_knowledge_to_chunks(kb_path: str) -> list[dict]:
    """
    Convert knowledge base Q&A entries into RAG-compatible document chunks.
    Each entry becomes a rich context chunk that the LLM can use.
    """
    with open(kb_path, "r", encoding="utf-8") as f:
        entries = json.load(f)

    chunks = []
    for entry in entries:
        entry_id = entry.get("id", 0)
        category = entry.get("category", "General")
        question = entry.get("question", "")
        answer = entry.get("answer", "")

        if not question or not answer:
            continue

        # Create a natural document that contains both Q and A,
        # so the vector search can match on the question and the
        # LLM has the answer in context to generate a natural response.
        content = f"Question: {question}\nAnswer: {answer}"

        chunk = {
            "id": f"kb_{entry_id}",
            "content": content,
            "title": "University of Layyah",
            "category": category,
            "url": "https://ul.edu.pk",
            "summary": question,
            "source_type": "university_knowledge",
            "chunk_index": 0,
        }
        chunks.append(chunk)

    return chunks


def main():
    from services.vector_store import vector_store

    # Path to knowledge base
    kb_path = os.path.join(os.path.dirname(__file__), "data", "university_knowledge.json")

    if not os.path.exists(kb_path):
        print(f"ERROR: Knowledge base file not found at {kb_path}")
        return

    print("Converting knowledge base to RAG chunks...")
    chunks = convert_knowledge_to_chunks(kb_path)
    print(f"Created {len(chunks)} RAG chunks from knowledge base.")

    # Check existing store
    existing_count = vector_store.count()
    print(f"Current vector store size: {existing_count} documents")

    # Add chunks to the vector store
    print("Injecting knowledge chunks into vector store...")
    added = vector_store.add_documents_batch(chunks, batch_size=50)
    print(f"Successfully added {added} knowledge chunks to vector store.")
    print(f"New vector store size: {vector_store.count()} documents")


if __name__ == "__main__":
    main()

import chromadb
from chromadb.config import Settings
from config import GEMINI_API_KEY, CHROMA_DB_PATH, COLLECTION_NAME, MODEL_NAME
import json
import os
import logging
import time
import re

logger = logging.getLogger(__name__)


class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        from chromadb.utils import embedding_functions
        
        # Test Gemini Embedding Function first
        self.using_local_embeddings = False
        try:
            if not GEMINI_API_KEY:
                raise ValueError("Gemini API Key is missing.")
                
            gemini_ef = embedding_functions.GoogleGenerativeAiEmbeddingFunction(
                api_key=GEMINI_API_KEY,
                task_type="RETRIEVAL_DOCUMENT"
            )
            # Test it
            gemini_ef(["test"])
            self.embedding_function = gemini_ef
            logger.info("Using Gemini embeddings.")
        except Exception as e:
            logger.warning(
                f"Gemini embedding verification failed ({e}). "
                f"Falling back to local DefaultEmbeddingFunction."
            )
            self.embedding_function = embedding_functions.DefaultEmbeddingFunction()
            self.using_local_embeddings = True

        # Get or create collection safely. Recreate if dimension mismatch occurs.
        try:
            self.collection = self.client.get_collection(
                name=COLLECTION_NAME, embedding_function=self.embedding_function
            )
            # Trigger a small operation to verify dimensions/connection
            self.collection.count()
            if self.collection.count() > 0:
                # Dummy query to ensure no dimension mismatch on vector query
                self.collection.query(query_texts=["test"], n_results=1)
        except Exception as e:
            logger.warning(
                f"ChromaDB collection {COLLECTION_NAME} mismatch, corrupted or not found. "
                f"Recreating: {e}"
            )
            try:
                self.client.delete_collection(COLLECTION_NAME)
            except Exception:
                pass
            self.collection = self.client.get_or_create_collection(
                name=COLLECTION_NAME, embedding_function=self.embedding_function
            )

    def add_documents(self, documents: list[dict]):
        """Add documents to the vector store (legacy method for backward compat)."""
        if not documents:
            return

        ids = [str(i) for i in range(len(documents))]
        texts = [doc["content"] for doc in documents]
        metadatas = []
        for doc in documents:
            meta = doc.get("metadata", {})
            metadatas.append({
                "title": doc.get("title", "Unknown"),
                "category": doc.get("category", "General"),
                "url": meta.get("source", "https://ul.edu.pk"),
                "summary": doc.get("summary", ""),
                "source_reference": "University of Layyah Knowledge Base",
            })

        self.collection.add(documents=texts, metadatas=metadatas, ids=ids)

    def add_documents_batch(self, chunks: list[dict], batch_size: int = 100):
        """
        Add chunked documents in batches (for large-scale indexing).
        Each chunk must have: id, content, title, url, category, summary,
        source_type, chunk_index.
        """
        if not chunks:
            return 0

        total_added = 0
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i : i + batch_size]
            ids = [c["id"] for c in batch]
            texts = [c["content"] for c in batch]
            metadatas = [
                {
                    "title": c.get("title", ""),
                    "category": c.get("category", ""),
                    "url": c.get("url", ""),
                    "summary": c.get("summary", ""),
                    "source_type": c.get("source_type", "html"),
                    "chunk_index": c.get("chunk_index", 0),
                }
                for c in batch
            ]

            try:
                self.collection.upsert(documents=texts, metadatas=metadatas, ids=ids)
                total_added += len(batch)
                logger.info(f"Indexed batch {i // batch_size + 1}: {len(batch)} chunks")
            except Exception as e:
                logger.error(f"Failed to index batch {i // batch_size + 1}: {e}")

        logger.info(f"Total chunks indexed: {total_added}")
        return total_added

    def clear_collection(self):
        """Delete and recreate the collection (for full re-index)."""
        try:
            self.client.delete_collection(COLLECTION_NAME)
            logger.info("Deleted existing collection for re-index")
        except Exception:
            pass

        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME, embedding_function=self.embedding_function
        )
        logger.info("Created fresh collection")

    def search(self, query: str, n_results: int = 5) -> list[dict]:
        """Search for relevant documents. Returns docs with distance scores and hybrid boosting."""
        count = self.collection.count()
        if count == 0:
            return []

        # Retrieve more candidates than requested to allow for hybrid reranking/filtering
        candidate_count = min(max(n_results * 3, 15), count)
        results = self.collection.query(
            query_texts=[query], n_results=candidate_count,
            include=["documents", "metadatas", "distances"],
        )

        documents = []
        if results["documents"] and results["documents"][0]:
            from config import RELEVANCE_THRESHOLD
            
            # Simple stop words for query overlap boosting
            stopwords = {'what', 'is', 'the', 'a', 'for', 'in', 'of', 'on', 'at', 'to', 'and', 'or', 'with', 'about', 'how', 'ki', 'ka', 'ke', 'ko', 'se', 'he', 'hai'}
            query_words = set(re.findall(r'[a-zA-Z\u0600-\u06FF]+', query.lower()))
            query_words = {w for w in query_words if len(w) > 2 and w not in stopwords}

            for i in range(len(results["documents"][0])):
                doc_content = results["documents"][0][i]
                distance = (
                    results["distances"][0][i]
                    if results.get("distances") and results["distances"][0]
                    else 999
                )
                
                # Hybrid matching: calculate term overlap
                if query_words:
                    doc_words = set(re.findall(r'[a-zA-Z\u0600-\u06FF]+', doc_content.lower()))
                    overlap = len(query_words & doc_words)
                    match_ratio = overlap / len(query_words)
                else:
                    match_ratio = 0.0

                # Adjust distance based on keyword matches (boost match = decrease L2 distance)
                adjusted_distance = distance - 0.25 * match_ratio

                # Apply threshold using adjusted distance (lower is more relevant)
                if adjusted_distance > RELEVANCE_THRESHOLD:
                    logger.debug(f"Skipped document due to high adjusted distance ({adjusted_distance}): {results['metadatas'][0][i].get('title')}")
                    continue

                doc = {
                    "content": doc_content,
                    "distance": distance,
                    "adjusted_distance": adjusted_distance,
                    **results["metadatas"][0][i],
                }
                documents.append(doc)

            # Sort results by adjusted distance (ascending) and take top n_results
            documents.sort(key=lambda x: x["adjusted_distance"])
            documents = documents[:n_results]

        return documents

    def count(self) -> int:
        return self.collection.count()

    def count_by_category(self) -> dict:
        """Get document counts per category (for diagnostics)."""
        try:
            all_meta = self.collection.get(include=["metadatas"])
            counts: dict[str, int] = {}
            if all_meta["metadatas"]:
                for m in all_meta["metadatas"]:
                    cat = m.get("category", "Unknown")
                    counts[cat] = counts.get(cat, 0) + 1
            return counts
        except Exception:
            return {}


# Global instance
vector_store = VectorStore()

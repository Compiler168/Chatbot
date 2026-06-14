from fastapi import APIRouter, BackgroundTasks
import logging
from services.crawler import WebCrawler
from services.chunker import chunk_document
from services.vector_store import vector_store

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/admin", tags=["Admin"])

async def run_ingestion_pipeline():
    logger.info("Starting background ingestion pipeline...")
    crawler = WebCrawler()
    
    # 1. Crawl website and download PDFs
    results = await crawler.crawl()
    all_pages = results["pages"] + results["pdf_pages"]
    
    # 2. Chunk crawled pages
    all_chunks = []
    if all_pages:
        logger.info(f"Crawled {len(all_pages)} total pages. Starting chunking process...")
        for page in all_pages:
            chunks = chunk_document(
                content=page["content"],
                title=page["title"],
                url=page["url"],
                category=page["category"],
                source_type=page["source_type"]
            )
            all_chunks.extend(chunks)
    else:
        logger.warning("Crawl returned no pages. Will proceed with local data indexing only.")

    # 3. Import and load all local structured datasets
    try:
        from ingest_data import (
            process_faqs,
            process_fee_structure,
            process_scholarships,
            process_programs_eligibility,
            process_faculty
        )
        logger.info("Processing local structured files (FAQs, fees, scholarships, programs, faculty)...")
        all_chunks.extend(process_faqs())
        all_chunks.extend(process_fee_structure())
        all_chunks.extend(process_scholarships())
        all_chunks.extend(process_programs_eligibility())
        all_chunks.extend(process_faculty())
    except Exception as e:
        logger.error(f"Failed to process local files during background ingestion: {e}")

    logger.info(f"Generated {len(all_chunks)} total chunks. Updating vector store...")

    # 4. Clear existing and index new chunks
    if all_chunks:
        vector_store.clear_collection()
        vector_store.add_documents_batch(all_chunks, batch_size=40)
        logger.info("Ingestion pipeline completed successfully.")
    else:
        logger.warning("No chunks generated. Vector store was not updated.")

@router.post("/index")
async def trigger_indexing(background_tasks: BackgroundTasks):
    """Triggers the web crawler and document ingestion pipeline in the background."""
    background_tasks.add_task(run_ingestion_pipeline)
    return {
        "status": "accepted",
        "message": "Data ingestion pipeline started in the background. Check server logs for progress."
    }

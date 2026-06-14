from fastapi import APIRouter, Query
from models.schemas import SearchResponse
from services.vector_store import vector_store

router = APIRouter(prefix="/api/search", tags=["Search"])

@router.get("", response_model=SearchResponse)
async def search(q: str = Query(..., min_length=1)):
    docs = vector_store.search(q, n_results=5)
    
    results = []
    for doc in docs:
        results.append({
            "title": doc.get('title', ''),
            "category": doc.get('category', ''),
            "url": doc.get('url', ''),
            "summary": doc.get('summary', '')
        })
        
    return {"results": results}

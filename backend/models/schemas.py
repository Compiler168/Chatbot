from pydantic import BaseModel
from typing import List, Optional

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class Source(BaseModel):
    title: str
    url: str
    category: str

class ChatResponse(BaseModel):
    response: str
    sources: List[Source]
    suggestions: List[str]
    session_id: str

class SearchResponse(BaseModel):
    results: List[dict]

class ResetRequest(BaseModel):
    session_id: str

class KnowledgeEntry(BaseModel):
    title: str
    category: str
    url: str
    summary: str
    content: str
    source_reference: str

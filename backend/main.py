from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import os
import json

from routers import chat, search, admin, auth, conversations, share
from services.vector_store import vector_store
from services.intent_matcher import intent_matcher
from services.fee_lookup import fee_lookup
from services.program_lookup import program_lookup
from services.faculty_lookup import faculty_lookup
from services.scholarship_lookup import scholarship_lookup
from config import HOST, PORT

from database import engine
from models import db_models

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize the vector store and database on startup."""
    print("Starting up University of Layyah AI Assistant...")
    
    # Initialize SQL Database
    db_models.Base.metadata.create_all(bind=engine)
    print("Database tables ensured.")
    
    # Load Intent Datasets + Knowledge Base Q&A
    intent_matcher.load_data()
    print(f"Loaded {len(intent_matcher.intents)} intents + {len(intent_matcher.knowledge)} knowledge entries = {len(intent_matcher._all_entries)} total.")

    # Load Fee Structure Knowledge Base
    fee_lookup.load_data()
    print(f"Fee Structure: {len(fee_lookup.fee_groups)} fee groups loaded.")

    # Load Program & Eligibility Data
    program_lookup.load_data()
    print(f"Program Lookup: Loaded eligibility criteria.")

    # Load Faculty Knowledge Base
    faculty_lookup.load_data()
    print(f"Faculty Lookup: Loaded faculty data.")

    # Load Scholarships Knowledge Base
    scholarship_lookup.load_data()
    print(f"Scholarship Lookup: Loaded scholarships data.")

    # Load knowledge base if vector store is empty
    if vector_store.count() == 0:
        print("Vector store is empty. Loading and indexing knowledge base...")
        try:
            from ingest_data import main as run_ingest
            run_ingest()
            print("Vector store loaded and indexed successfully.")
        except Exception as e:
            print(f"Error indexing knowledge base: {e}")
    else:
        print(f"Vector store already contains {vector_store.count()} documents.")
    yield

app = FastAPI(title="University of Layyah AI Assistant API", lifespan=lifespan)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all for hackathon demo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(auth.router)
app.include_router(conversations.router)
app.include_router(chat.router)
app.include_router(search.router)
app.include_router(admin.router)
app.include_router(share.router)

@app.get("/api/health")
async def health_check():
    return {
        "status": "ok",
        "version": "1.0.0",
        "knowledge_base_loaded": vector_store.count() > 0
    }

# Mount frontend static files
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=HOST, port=PORT, reload=True)

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import shutil
import os
from pathlib import Path
import logging

from .ingest import ingest_document
from .assistant import query_assistant
from .database import log_query_to_mongo, get_query_history

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Assistant", version="1.0.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure directories exist
UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

class QueryRequest(BaseModel):
    question: str
    session_id: Optional[str] = "default"

class QueryResponse(BaseModel):
    answer: str
    sources: List[dict]
    session_id: str

@app.get("/")
async def root():
    return {
        "message": "Corporate AI Assistant API",
        "version": "1.0.0",
        "status": "active"
    }

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and ingest a PDF document into the vector database
    """
    try:
        # Validate file type
        if not file.filename.endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are supported")
        
        # Save uploaded file
        file_path = UPLOAD_DIR / file.filename
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"File saved: {file_path}")
        
        # Ingest document into vector DB
        num_chunks = ingest_document(str(file_path))
        
        logger.info(f"Document ingested: {num_chunks} chunks created")
        
        return {
            "message": "Document uploaded and processed successfully",
            "filename": file.filename,
            "chunks_created": num_chunks,
            "file_path": str(file_path)
        }
    
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")

@app.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """
    Query the RAG system with a question
    """
    try:
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        logger.info(f"Processing query: {request.question}")
        
        # Get answer from RAG system
        result = query_assistant(request.question)
        
        # Log query to MongoDB
        log_query_to_mongo(
            question=request.question,
            answer=result["answer"],
            sources=result["sources"],
            session_id=request.session_id
        )
        
        return QueryResponse(
            answer=result["answer"],
            sources=result["sources"],
            session_id=request.session_id
        )
    
    except Exception as e:
        logger.error(f"Query error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.get("/history")
async def get_history(limit: int = 10):
    """
    Get query history from MongoDB
    """
    try:
        history = get_query_history(limit=limit)
        return {"history": history, "count": len(history)}
    except Exception as e:
        logger.error(f"History error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching history: {str(e)}")

@app.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "vector_db": "chroma",
        "database": "mongodb",
        "llm": "groq"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
"""FastAPI application for Sterling LLM."""

import uuid
import logging
from pathlib import Path
from typing import List
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .models import (
    DocumentUploadResponse,
    DocumentListResponse,
    QuestionRequest,
    QuestionResponse,
    DeleteDocumentResponse,
    HealthResponse,
    ErrorResponse,
    DocumentInfo,
)
from ..config import settings
from ..document_processor import DocumentLoader, DocumentProcessor
from ..storage import VectorStore, DocumentStore
from ..llm import QAEngine
from .. import __version__

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Sterling LLM",
    description="Multi-format document processing and question-answering system",
    version=__version__,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
vector_store = VectorStore()
document_store = DocumentStore(str(settings.get_upload_path()))
qa_engine = QAEngine(vector_store=vector_store)


@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version=__version__,
        llm_provider=settings.llm_provider,
    )


@app.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and process a document.

    Supports: PDF, DOCX, CSV, XLSX, TXT
    """
    try:
        # Validate file type
        file_ext = Path(file.filename).suffix.lower()
        if not DocumentLoader.is_supported(file.filename):
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {file_ext}. Supported types: {', '.join(DocumentLoader.SUPPORTED_EXTENSIONS.keys())}",
            )

        # Validate file size
        file_content = await file.read()
        file_size_mb = len(file_content) / (1024 * 1024)
        if file_size_mb > settings.max_file_size:
            raise HTTPException(
                status_code=400,
                detail=f"File size ({file_size_mb:.2f}MB) exceeds maximum allowed size ({settings.max_file_size}MB)",
            )

        # Generate unique document ID
        document_id = str(uuid.uuid4())

        # Save file
        upload_path = settings.get_upload_path()
        file_path = upload_path / f"{document_id}_{file.filename}"

        with open(file_path, "wb") as f:
            f.write(file_content)

        logger.info(f"Saved file: {file_path}")

        # Load and process document
        documents = DocumentLoader.load(str(file_path))
        processor = DocumentProcessor()
        chunks = processor.process_documents(documents)

        logger.info(f"Processed document into {len(chunks)} chunks")

        # Add to vector store
        vector_store.add_documents(chunks, document_id=document_id)

        # Save metadata
        file_type = DocumentLoader.get_file_type(file.filename)
        document_store.add_document(
            document_id=document_id,
            file_path=str(file_path),
            file_name=file.filename,
            file_type=file_type,
            chunk_count=len(chunks),
        )

        return DocumentUploadResponse(
            document_id=document_id,
            file_name=file.filename,
            file_type=file_type,
            chunk_count=len(chunks),
            message="Document uploaded and processed successfully",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading document: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")


@app.get("/documents", response_model=DocumentListResponse)
async def list_documents():
    """List all uploaded documents."""
    try:
        documents = document_store.get_all_documents()

        doc_list = [
            DocumentInfo(
                document_id=doc["document_id"],
                file_name=doc["file_name"],
                file_type=doc["file_type"],
                chunk_count=doc["chunk_count"],
                uploaded_at=doc["uploaded_at"],
            )
            for doc in documents
        ]

        return DocumentListResponse(
            total_documents=len(doc_list),
            documents=doc_list,
        )

    except Exception as e:
        logger.error(f"Error listing documents: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/documents/{document_id}", response_model=DeleteDocumentResponse)
async def delete_document(document_id: str):
    """Delete a document and all its chunks."""
    try:
        if not document_store.document_exists(document_id):
            raise HTTPException(status_code=404, detail="Document not found")

        # Delete from vector store
        vector_store.delete_by_document_id(document_id)

        # Delete from document store
        document_store.delete_document(document_id)

        return DeleteDocumentResponse(
            document_id=document_id,
            message="Document deleted successfully",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ask", response_model=QuestionResponse)
async def ask_question(request: QuestionRequest):
    """
    Ask a question based on uploaded documents.

    The system will search through all uploaded documents and provide
    an answer based only on the content found in those documents.
    """
    try:
        # Check if any documents are uploaded
        if document_store.get_document_count() == 0:
            raise HTTPException(
                status_code=400,
                detail="No documents uploaded. Please upload documents first.",
            )

        # Prepare document filter if document_id is provided
        document_filter = None
        if request.document_id:
            if not document_store.document_exists(request.document_id):
                raise HTTPException(status_code=404, detail="Document not found")
            document_filter = {"document_id": request.document_id}

        # Get answer
        if request.include_scores:
            result = qa_engine.ask_with_scores(
                question=request.question,
                document_filter=document_filter,
                k=request.k,
            )
        else:
            result = qa_engine.ask(
                question=request.question,
                document_filter=document_filter,
                k=request.k,
            )

        return QuestionResponse(**result)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error answering question: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")


@app.delete("/documents", response_model=dict)
async def clear_all_documents():
    """Clear all documents from the system."""
    try:
        vector_store.clear()
        document_store.clear()

        return {
            "message": "All documents cleared successfully",
        }

    except Exception as e:
        logger.error(f"Error clearing documents: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=settings.api_host, port=settings.api_port)

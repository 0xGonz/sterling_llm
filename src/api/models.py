"""Pydantic models for API request/response."""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime


class DocumentUploadResponse(BaseModel):
    """Response model for document upload."""
    document_id: str
    file_name: str
    file_type: str
    chunk_count: int
    message: str


class DocumentInfo(BaseModel):
    """Document information model."""
    document_id: str
    file_name: str
    file_type: str
    chunk_count: int
    uploaded_at: str


class DocumentListResponse(BaseModel):
    """Response model for document list."""
    total_documents: int
    documents: List[DocumentInfo]


class QuestionRequest(BaseModel):
    """Request model for questions."""
    question: str = Field(..., description="The question to ask")
    document_id: Optional[str] = Field(None, description="Optional document ID to filter search")
    k: int = Field(5, description="Number of relevant chunks to retrieve", ge=1, le=20)
    include_scores: bool = Field(False, description="Include relevance scores in response")


class SourceInfo(BaseModel):
    """Source information model."""
    content: str
    metadata: Dict[str, Any]
    relevance_score: Optional[float] = None


class QuestionResponse(BaseModel):
    """Response model for questions."""
    question: str
    answer: str
    sources: List[SourceInfo]


class DeleteDocumentResponse(BaseModel):
    """Response model for document deletion."""
    document_id: str
    message: str


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    llm_provider: str


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None

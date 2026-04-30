from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class DocumentResponse(BaseModel):
    id: UUID
    society_id: UUID
    title: str
    file_name: str
    file_type: str
    storage_path: Optional[str] = None
    storage_bucket: Optional[str] = None
    status: str
    chunk_count: int = 0
    file_size_bytes: int = 0
    uploaded_by_user_id: Optional[UUID] = None
    uploaded_at: datetime
    indexed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    processing_step: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class DocumentStatusResponse(BaseModel):
    id: UUID
    status: str
    processing_step: Optional[str] = None
    chunk_count: int = 0
    error_message: Optional[str] = None
    indexed_at: Optional[datetime] = None


class DocumentReindexResponse(BaseModel):
    message: str
    document: DocumentResponse


class DocumentDeleteResponse(BaseModel):
    message: str


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from supabase import Client

from core.db import get_supabase
from core.rag import (
    build_embedding,
    chunk_text,
    clean_text,
    extract_text_from_upload,
    insert_analytics_event,
    persist_local_file,
    serialize_document_row,
    try_upload_to_storage,
)
from schemas.documents import (
    DocumentDeleteResponse,
    DocumentListResponse,
    DocumentReindexResponse,
    DocumentResponse,
    DocumentStatusResponse,
)


router = APIRouter()
DOCUMENT_BUCKET = "society-documents"


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _fetch_document(db: Client, document_id: UUID) -> dict | None:
    response = db.table("documents").select("*").eq("id", str(document_id)).limit(1).execute()
    return response.data[0] if response.data else None


def _set_document_status(db: Client, document_id: UUID, **fields: object) -> None:
    payload = {**fields, "updated_at": _utc_now().isoformat()}
    db.table("documents").update(payload).eq("id", str(document_id)).execute()


def _fetch_document_bytes(db: Client, document: dict) -> bytes:
    storage_path = document.get("storage_path") or ""
    storage_bucket = document.get("storage_bucket") or DOCUMENT_BUCKET

    if storage_path.startswith("local://"):
        local_path = Path(storage_path.replace("local://", ""))
        return local_path.read_bytes() if local_path.exists() else b""

    if storage_path:
        try:
            bucket = db.storage.from_(storage_bucket)
            return bucket.download(storage_path)
        except Exception:
            return b""

    return b""


def _process_document(db: Client, document_id: UUID) -> dict:
    document = _fetch_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    _set_document_status(db, document_id, status="extracting", processing_step="extracting", error_message=None)
    file_bytes = _fetch_document_bytes(db, document)
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Document file could not be read")

    raw_text = extract_text_from_upload(document["file_name"], file_bytes)
    cleaned_text = clean_text(raw_text)

    _set_document_status(db, document_id, status="chunking", processing_step="chunking")

    chunks = chunk_text(cleaned_text)
    db.table("embeddings").delete().eq("document_id", str(document_id)).execute()

    if chunks:
        payload = [
            {
                "document_id": document["id"],
                "society_id": document["society_id"],
                "chunk_index": chunk["chunk_index"],
                "chunk_text": chunk["chunk_text"],
                "section_ref": chunk["section_ref"],
                "embedding": build_embedding(chunk["chunk_text"]),
            }
            for chunk in chunks
        ]
        db.table("embeddings").insert(payload).execute()

    _set_document_status(
        db,
        document_id,
        status="indexed",
        processing_step="indexed",
        chunk_count=len(chunks),
        indexed_at=_utc_now().isoformat(),
        error_message=None,
    )

    insert_analytics_event(
        db,
        str(document.get("society_id")),
        str(document.get("uploaded_by_user_id")) if document.get("uploaded_by_user_id") else None,
        "document_indexed",
        {
            "document_id": str(document_id),
            "chunk_count": len(chunks),
            "file_type": document.get("file_type"),
        },
    )

    refreshed = _fetch_document(db, document_id)
    return refreshed or document


@router.post("", response_model=DocumentResponse)
async def upload_document(
    society_id: UUID = Form(...),
    title: str | None = Form(default=None),
    uploaded_by_user_id: UUID | None = Form(default=None),
    file: UploadFile = File(...),
    db: Client = Depends(get_supabase),
):
    try:
        file_bytes = await file.read()
        if not file_bytes:
            raise HTTPException(status_code=400, detail="Uploaded file is empty")

        file_name = file.filename or f"document-{uuid4()}.bin"
        file_type = file.content_type or "application/octet-stream"
        document_id = str(uuid4())
        object_path = f"{society_id}/{document_id}/{file_name}"
        storage_path = try_upload_to_storage(db, DOCUMENT_BUCKET, object_path, file_bytes, file_type)
        if storage_path is None:
            storage_path = f"local://{persist_local_file(document_id, file_name, file_bytes)}"

        document_payload = {
            "id": document_id,
            "society_id": str(society_id),
            "title": title or Path(file_name).stem,
            "file_name": file_name,
            "file_type": file_type,
            "storage_path": storage_path,
            "storage_bucket": DOCUMENT_BUCKET,
            "status": "queued",
            "processing_step": "queued",
            "chunk_count": 0,
            "file_size_bytes": len(file_bytes),
            "uploaded_by_user_id": str(uploaded_by_user_id) if uploaded_by_user_id else None,
            "uploaded_at": _utc_now().isoformat(),
            "created_at": _utc_now().isoformat(),
            "updated_at": _utc_now().isoformat(),
        }

        response = db.table("documents").insert(document_payload).execute()
        if not response.data:
            raise HTTPException(status_code=500, detail="Failed to create document record")

        try:
            processed_document = _process_document(db, UUID(document_id))
        except HTTPException as exc:
            _set_document_status(
                db,
                UUID(document_id),
                status="failed",
                processing_step="failed",
                error_message=str(exc.detail),
            )
            raise

        insert_analytics_event(
            db,
            str(society_id),
            str(uploaded_by_user_id) if uploaded_by_user_id else None,
            "document_uploaded",
            {
                "document_id": document_id,
                "file_name": file_name,
                "file_type": file_type,
                "file_size_bytes": len(file_bytes),
            },
        )

        return serialize_document_row(processed_document)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    society_id: UUID,
    db: Client = Depends(get_supabase),
):
    try:
        response = (
            db.table("documents")
            .select("*")
            .eq("society_id", str(society_id))
            .order("uploaded_at", desc=True)
            .execute()
        )
        documents = [serialize_document_row(row) for row in (response.data or [])]
        return {"documents": documents}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/{document_id}/status", response_model=DocumentStatusResponse)
async def get_document_status(document_id: UUID, db: Client = Depends(get_supabase)):
    try:
        document = _fetch_document(db, document_id)
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        return {
            "id": document["id"],
            "status": document.get("status", "queued"),
            "processing_step": document.get("processing_step"),
            "chunk_count": document.get("chunk_count", 0),
            "error_message": document.get("error_message"),
            "indexed_at": document.get("indexed_at"),
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/{document_id}/reindex", response_model=DocumentReindexResponse)
async def reindex_document(document_id: UUID, db: Client = Depends(get_supabase)):
    try:
        document = _fetch_document(db, document_id)
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")

        _set_document_status(
            db,
            document_id,
            status="queued",
            processing_step="queued",
            error_message=None,
        )
        try:
            reindexed = _process_document(db, document_id)
        except HTTPException as exc:
            _set_document_status(
                db,
                document_id,
                status="failed",
                processing_step="failed",
                error_message=str(exc.detail),
            )
            raise

        insert_analytics_event(
            db,
            str(document.get("society_id")),
            str(document.get("uploaded_by_user_id")) if document.get("uploaded_by_user_id") else None,
            "document_reindexed",
            {"document_id": str(document_id)},
        )
        return {"message": "Document reindexed successfully", "document": serialize_document_row(reindexed)}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.delete("/{document_id}", response_model=DocumentDeleteResponse)
async def delete_document(document_id: UUID, db: Client = Depends(get_supabase)):
    try:
        document = _fetch_document(db, document_id)
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")

        storage_path = document.get("storage_path")
        if storage_path and not storage_path.startswith("local://"):
            try:
                bucket = db.storage.from_(document.get("storage_bucket") or DOCUMENT_BUCKET)
                bucket.remove([storage_path])
            except Exception:
                pass

        if storage_path and storage_path.startswith("local://"):
            try:
                local_path = Path(storage_path.replace("local://", ""))
                if local_path.exists():
                    local_path.unlink()
            except Exception:
                pass

        db.table("embeddings").delete().eq("document_id", str(document_id)).execute()
        db.table("documents").delete().eq("id", str(document_id)).execute()

        insert_analytics_event(
            db,
            str(document.get("society_id")),
            str(document.get("uploaded_by_user_id")) if document.get("uploaded_by_user_id") else None,
            "document_deleted",
            {"document_id": str(document_id)},
        )

        return {"message": "Document deleted successfully"}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

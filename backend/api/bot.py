from __future__ import annotations

from datetime import datetime, timezone
from time import perf_counter
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException
from supabase import Client

from core.db import get_supabase
from core.rag import (
    build_answer,
    insert_analytics_event,
    rank_chunks,
    safe_json_dumps,
    safe_json_loads,
    serialize_interaction_row,
)
from schemas.bot import (
    BotEscalationResponse,
    BotFeedbackUpdate,
    BotHistoryResponse,
    BotInteractionResponse,
    BotQueryRequest,
    BotQueryResponse,
    BotSourceReference,
    BotVoiceQueryRequest,
)


router = APIRouter()


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _fetch_documents(db: Client, society_id: UUID) -> dict[str, dict]:
    response = db.table("documents").select("id,title,file_name,storage_path,status,chunk_count,society_id").eq("society_id", str(society_id)).execute()
    documents = response.data or []
    return {row["id"]: row for row in documents}


def _fetch_chunks(db: Client, society_id: UUID) -> list[dict]:
    response = (
        db.table("embeddings")
        .select("*")
        .eq("society_id", str(society_id))
        .order("chunk_index", desc=False)
        .execute()
    )
    return response.data or []


def _serialize_sources(sources: list[dict]) -> list[BotSourceReference]:
    return [BotSourceReference(**source) for source in sources]


def _prepare_ranked_chunks(db: Client, society_id: UUID, query: str) -> list[dict]:
    documents = _fetch_documents(db, society_id)
    raw_chunks = _fetch_chunks(db, society_id)
    enriched_chunks: list[dict] = []

    for chunk in raw_chunks:
        document = documents.get(chunk.get("document_id"))
        if not document:
            continue
        enriched_chunks.append(
            {
                "document_id": chunk.get("document_id"),
                "document_title": document.get("title") or document.get("file_name") or "Document",
                "section_ref": chunk.get("section_ref") or f"Chunk {chunk.get('chunk_index', 0) + 1}",
                "chunk_index": chunk.get("chunk_index", 0),
                "chunk_text": chunk.get("chunk_text", ""),
                "embedding": chunk.get("embedding"),
            }
        )

    return rank_chunks(query, enriched_chunks)


def _save_interaction(
    db: Client,
    interaction_id: UUID,
    request: BotQueryRequest | BotVoiceQueryRequest,
    answer: str,
    confidence: float,
    response_time_ms: int,
    sources: list[dict],
    suggestions: list[str],
    escalated: bool,
    escalation_reason: str | None,
) -> dict:
    payload = {
        "id": str(interaction_id),
        "society_id": str(request.society_id),
        "user_id": str(request.user_id) if request.user_id else None,
        "query_text": request.query,
        "query_type": request.query_type if hasattr(request, "query_type") else "voice",
        "transcript_text": request.transcript_text,
        "response_text": answer,
        "confidence": confidence,
        "response_time_ms": response_time_ms,
        "sources": safe_json_dumps(sources),
        "suggestions": safe_json_dumps(suggestions),
        "helpful": None,
        "feedback_text": None,
        "asked_secretary": request.asked_secretary,
        "escalated": escalated,
        "escalation_reason": escalation_reason,
        "created_at": _utc_now().isoformat(),
        "updated_at": _utc_now().isoformat(),
    }
    response = db.table("bot_interactions").insert(payload).execute()
    if not response.data:
        raise HTTPException(status_code=500, detail="Failed to save bot interaction")
    return response.data[0]


def _handle_query(db: Client, request: BotQueryRequest | BotVoiceQueryRequest, query_type: str) -> BotQueryResponse:
    started_at = perf_counter()
    interaction_id = uuid4()
    query_text = request.transcript_text or request.query

    insert_analytics_event(
        db,
        str(request.society_id),
        str(request.user_id) if request.user_id else None,
        "bot_query_started",
        {
            "interaction_id": str(interaction_id),
            "query_type": query_type,
            "query_length_chars": len(query_text),
        },
    )

    ranked_chunks = _prepare_ranked_chunks(db, request.society_id, query_text)
    answer, confidence, escalated, sources, suggestions = build_answer(query_text, ranked_chunks)

    escalation_reason = None
    if request.asked_secretary:
        escalated = True
        escalation_reason = "Resident asked the secretary directly."
    elif escalated:
        escalation_reason = "Low confidence answer from document search."

    if request.asked_secretary:
        answer = f"{answer} I have also sent this to the secretary."

    response_time_ms = max(1, int((perf_counter() - started_at) * 1000))
    saved_row = _save_interaction(
        db,
        interaction_id,
        request,
        answer,
        confidence,
        response_time_ms,
        sources,
        suggestions,
        escalated,
        escalation_reason,
    )

    insert_analytics_event(
        db,
        str(request.society_id),
        str(request.user_id) if request.user_id else None,
        "bot_query_completed",
        {
            "interaction_id": str(interaction_id),
            "query_type": query_type,
            "response_time_ms": response_time_ms,
            "confidence": confidence,
            "sources_count": len(sources),
            "escalated": escalated,
        },
    )
    if escalated:
        insert_analytics_event(
            db,
            str(request.society_id),
            str(request.user_id) if request.user_id else None,
            "bot_escalated",
            {
                "interaction_id": str(interaction_id),
                "query_text_preview": query_text[:120],
            },
        )

    return BotQueryResponse(
        interaction=BotInteractionResponse(**serialize_interaction_row(saved_row)),
        answer=answer,
        confidence=confidence,
        escalated=escalated,
        response_time_ms=response_time_ms,
        sources=_serialize_sources(sources),
        suggestions=suggestions,
        confidence_note="Needs secretary review" if escalated or confidence < 0.4 else "Supported by indexed documents",
    )


@router.post("/query", response_model=BotQueryResponse)
async def query_bot(data: BotQueryRequest, db: Client = Depends(get_supabase)):
    try:
        return _handle_query(db, data, "text")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/voice-query", response_model=BotQueryResponse)
async def voice_query_bot(data: BotVoiceQueryRequest, db: Client = Depends(get_supabase)):
    try:
        return _handle_query(db, data, "voice")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.patch("/interactions/{interaction_id}", response_model=BotInteractionResponse)
async def update_interaction(interaction_id: UUID, data: BotFeedbackUpdate, db: Client = Depends(get_supabase)):
    try:
        update_payload = {"updated_at": _utc_now().isoformat()}
        if data.helpful is not None:
            update_payload["helpful"] = data.helpful
        if data.feedback_text is not None:
            update_payload["feedback_text"] = data.feedback_text
        if data.asked_secretary is not None:
            update_payload["asked_secretary"] = data.asked_secretary
            if data.asked_secretary:
                update_payload["escalated"] = True
        if data.escalation_reason is not None:
            update_payload["escalation_reason"] = data.escalation_reason

        response = db.table("bot_interactions").update(update_payload).eq("id", str(interaction_id)).execute()
        if not response.data:
            raise HTTPException(status_code=404, detail="Interaction not found")

        row = response.data[0]
        insert_analytics_event(
            db,
            str(row.get("society_id")),
            str(row.get("user_id")) if row.get("user_id") else None,
            "bot_feedback_given",
            {
                "interaction_id": str(interaction_id),
                "helpful": data.helpful,
                "asked_secretary": data.asked_secretary,
            },
        )
        if data.asked_secretary:
            insert_analytics_event(
                db,
                str(row.get("society_id")),
                str(row.get("user_id")) if row.get("user_id") else None,
                "bot_escalated",
                {
                    "interaction_id": str(interaction_id),
                    "query_text_preview": str(row.get("query_text", ""))[:120],
                },
            )

        return BotInteractionResponse(**serialize_interaction_row(row))
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/history", response_model=BotHistoryResponse)
async def bot_history(society_id: UUID, limit: int = 20, db: Client = Depends(get_supabase)):
    try:
        response = (
            db.table("bot_interactions")
            .select("*")
            .eq("society_id", str(society_id))
            .order("created_at", desc=True)
            .limit(limit)
            .execute()
        )
        interactions = [BotInteractionResponse(**serialize_interaction_row(row)) for row in (response.data or [])]
        return {"interactions": interactions}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/escalations", response_model=BotEscalationResponse)
async def bot_escalations(society_id: UUID, limit: int = 20, db: Client = Depends(get_supabase)):
    try:
        response = (
            db.table("bot_interactions")
            .select("*")
            .eq("society_id", str(society_id))
            .order("created_at", desc=True)
            .execute()
        )
        rows = response.data or []
        filtered_rows = [row for row in rows if row.get("escalated") or row.get("helpful") is False]
        interactions = [BotInteractionResponse(**serialize_interaction_row(row)) for row in filtered_rows[:limit]]
        return {"interactions": interactions}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

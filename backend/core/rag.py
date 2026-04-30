from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path
from typing import Any

from supabase import Client


EMBEDDING_DIMENSIONS = 48
CHUNK_WORDS = 160
CHUNK_OVERLAP = 35
CONFIDENCE_THRESHOLD = 0.18


def clean_text(text: str) -> str:
    text = re.sub(r"\r\n|\r", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_text_from_upload(file_name: str, file_bytes: bytes) -> str:
    lower_name = file_name.lower()

    if lower_name.endswith(".pdf"):
        try:
            from io import BytesIO

            from PyPDF2 import PdfReader

            reader = PdfReader(BytesIO(file_bytes))
            pages: list[str] = []
            for page in reader.pages:
                page_text = page.extract_text() or ""
                if page_text:
                    pages.append(page_text)
            return clean_text("\n".join(pages))
        except Exception:
            pass

    if lower_name.endswith(".docx"):
        try:
            from io import BytesIO

            from docx import Document

            document = Document(BytesIO(file_bytes))
            paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
            return clean_text("\n".join(paragraphs))
        except Exception:
            pass

    try:
        return clean_text(file_bytes.decode("utf-8"))
    except Exception:
        return clean_text(file_bytes.decode("latin-1", errors="ignore"))


def chunk_text(text: str, chunk_words: int = CHUNK_WORDS, overlap: int = CHUNK_OVERLAP) -> list[dict[str, Any]]:
    words = text.split()
    if not words:
        return []

    chunks: list[dict[str, Any]] = []
    start = 0
    index = 0

    while start < len(words):
        end = min(len(words), start + chunk_words)
        chunk_words_list = words[start:end]
        chunk_text_value = " ".join(chunk_words_list).strip()

        if chunk_text_value:
            chunks.append(
                {
                    "chunk_index": index,
                    "chunk_text": chunk_text_value,
                    "section_ref": extract_section_reference(chunk_text_value, index),
                }
            )

        index += 1
        if end >= len(words):
            break
        start = max(end - overlap, start + 1)

    return chunks


def extract_section_reference(text: str, chunk_index: int) -> str:
    match = re.search(r"Section\s+([\w.-]+)", text, flags=re.IGNORECASE)
    if match:
        return f"Section {match.group(1)}"
    return f"Chunk {chunk_index + 1}"


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def build_embedding(text: str, dimensions: int = EMBEDDING_DIMENSIONS) -> list[float]:
    vector = [0.0] * dimensions
    tokens = tokenize(text)
    if not tokens:
        return vector

    for token in tokens:
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        bucket = int.from_bytes(digest[:4], "big") % dimensions
        weight = 1.0 + (digest[4] / 255.0)
        vector[bucket] += weight

    magnitude = math.sqrt(sum(value * value for value in vector))
    if magnitude == 0:
        return vector

    return [value / magnitude for value in vector]


def cosine_similarity(left: list[float], right: list[float]) -> float:
    return float(sum(l * r for l, r in zip(left, right)))


def build_embedding_gemini(text: str) -> list[float]:
    """Generate embedding using Google Gemini API."""
    try:
        import google.generativeai as genai
        from core.config import get_settings
        
        settings = get_settings()
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not set")
        
        genai.configure(api_key=settings.GEMINI_API_KEY)
        response = genai.embed_content(
            model=f"models/{settings.GEMINI_EMBEDDING_MODEL}",
            content=text
        )
        return response["embedding"]
    except Exception as e:
        print(f"Gemini embedding failed: {e}. Falling back to local.")
        return build_embedding(text)


def build_embedding_openrouter(text: str) -> list[float]:
    """Generate embedding using OpenRouter API."""
    try:
        import httpx
        from core.config import get_settings
        
        settings = get_settings()
        if not settings.OPENROUTER_API_KEY:
            raise ValueError("OPENROUTER_API_KEY not set")
        
        # OpenRouter doesn't have embeddings, fallback to local
        print("OpenRouter doesn't support embeddings. Using local approach.")
        return build_embedding(text)
    except Exception as e:
        print(f"OpenRouter embedding failed: {e}. Falling back to local.")
        return build_embedding(text)


def build_embedding_smart(text: str) -> list[float]:
    """Build embedding using configured provider."""
    from core.config import get_settings
    
    settings = get_settings()
    provider = settings.LLM_PROVIDER.lower()
    
    if provider == "gemini":
        return build_embedding_gemini(text)
    elif provider == "openrouter":
        return build_embedding_openrouter(text)
    else:
        # Default to local hash-based (free, fast, no API key needed)
        return build_embedding(text)


def rank_chunks(query: str, chunks: list[dict[str, Any]], limit: int = 4) -> list[dict[str, Any]]:
    query_embedding = build_embedding_smart(query)
    ranked: list[dict[str, Any]] = []

    for chunk in chunks:
        chunk_embedding = chunk.get("embedding") or build_embedding_smart(chunk["chunk_text"])
        score = cosine_similarity(query_embedding, chunk_embedding)
        ranked.append({**chunk, "score": score})

    ranked.sort(key=lambda item: item["score"], reverse=True)
    return ranked[:limit]


def confidence_from_score(score: float) -> float:
    return max(0.0, min(0.99, round((score + 0.08) * 1.8, 3)))


def summarize_excerpt(text: str, max_length: int = 220) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= max_length:
        return text
    return text[: max_length - 1].rsplit(" ", 1)[0].rstrip(" ,;:") + "..."


def generate_answer_gemini(query: str, ranked_chunks: list[dict[str, Any]]) -> tuple[str, float]:
    """Generate answer using Gemini API based on ranked chunks."""
    try:
        import google.generativeai as genai
        from core.config import get_settings
        
        settings = get_settings()
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not set")
        
        if not ranked_chunks:
            return "I could not find relevant information to answer your question.", 0.0
        
        genai.configure(api_key=settings.GEMINI_API_KEY)
        
        # Build context from ranked chunks
        context = "\n\n".join([
            f"From {chunk['document_title']} ({chunk['section_ref']}):\n{chunk['chunk_text']}"
            for chunk in ranked_chunks[:3]
        ])
        
        prompt = f"""You are a helpful society bot. Answer the following question based ONLY on the provided document context.
If you cannot answer from the context, say so clearly.

Context:
{context}

Question: {query}

Provide a clear, concise answer."""
        
        model = genai.GenerativeModel(settings.GEMINI_LLM_MODEL)
        response = model.generate_content(prompt)
        answer = response.text if response else "Could not generate response."
        
        # Simple confidence: higher if top chunk had good score
        top_confidence = confidence_from_score(ranked_chunks[0].get("score", 0.3))
        
        return answer, top_confidence
    except Exception as e:
        print(f"Gemini answer generation failed: {e}. Using template approach.")
        return None, None


def generate_answer_openrouter(query: str, ranked_chunks: list[dict[str, Any]]) -> tuple[str, float]:
    """Generate answer using OpenRouter API based on ranked chunks."""
    try:
        import httpx
        from core.config import get_settings
        
        settings = get_settings()
        if not settings.OPENROUTER_API_KEY:
            raise ValueError("OPENROUTER_API_KEY not set")
        
        if not ranked_chunks:
            return "I could not find relevant information to answer your question.", 0.0
        
        # Build context from ranked chunks
        context = "\n\n".join([
            f"From {chunk['document_title']} ({chunk['section_ref']}):\n{chunk['chunk_text']}"
            for chunk in ranked_chunks[:3]
        ])
        
        prompt = f"""You are a helpful society bot. Answer the following question based ONLY on the provided document context.
If you cannot answer from the context, say so clearly.

Context:
{context}

Question: {query}

Provide a clear, concise answer."""
        
        response = httpx.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
                "HTTP-Referer": "https://panchayat.app",
                "X-Title": "Panchayat",
            },
            json={
                "model": settings.OPENROUTER_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.7,
            },
            timeout=10,
        )
        
        data = response.json()
        answer = data["choices"][0]["message"]["content"] if data.get("choices") else "Could not generate response."
        
        # Simple confidence: higher if top chunk had good score
        top_confidence = confidence_from_score(ranked_chunks[0].get("score", 0.3))
        
        return answer, top_confidence
    except Exception as e:
        print(f"OpenRouter answer generation failed: {e}. Using template approach.")
        return None, None


def build_suggestions(query: str, ranked_chunks: list[dict[str, Any]]) -> list[str]:
    query_tokens = set(tokenize(query))
    suggestions: list[str] = []

    for chunk in ranked_chunks:
        for token in tokenize(chunk["chunk_text"]):
            if token in query_tokens or len(token) < 4:
                continue
            candidate = token.replace("_", " ").title()
            if candidate not in suggestions:
                suggestions.append(candidate)
            if len(suggestions) == 3:
                return suggestions

    if not suggestions:
        suggestions = ["Pet policy", "Visitor parking", "Maintenance charges"]

    return suggestions[:3]


def build_answer(query: str, ranked_chunks: list[dict[str, Any]]) -> tuple[str, float, bool, list[dict[str, Any]], list[str]]:
    from core.config import get_settings
    
    settings = get_settings()
    provider = settings.LLM_PROVIDER.lower()
    
    # Try provider-based answer generation
    if provider == "gemini":
        answer, confidence = generate_answer_gemini(query, ranked_chunks)
        if answer is not None:
            sources = []
            for chunk in ranked_chunks:
                sources.append({
                    "document_id": chunk["document_id"],
                    "document_title": chunk["document_title"],
                    "section_ref": chunk["section_ref"],
                    "chunk_index": chunk["chunk_index"],
                    "excerpt": summarize_excerpt(chunk["chunk_text"]),
                })
            suggestions = build_suggestions(query, ranked_chunks)
            escalated = confidence < CONFIDENCE_THRESHOLD
            return answer, confidence, escalated, sources, suggestions
    
    elif provider == "openrouter":
        answer, confidence = generate_answer_openrouter(query, ranked_chunks)
        if answer is not None:
            sources = []
            for chunk in ranked_chunks:
                sources.append({
                    "document_id": chunk["document_id"],
                    "document_title": chunk["document_title"],
                    "section_ref": chunk["section_ref"],
                    "chunk_index": chunk["chunk_index"],
                    "excerpt": summarize_excerpt(chunk["chunk_text"]),
                })
            suggestions = build_suggestions(query, ranked_chunks)
            escalated = confidence < CONFIDENCE_THRESHOLD
            return answer, confidence, escalated, sources, suggestions
    
    # Fallback to template-based answer (local, free)
    if not ranked_chunks:
        answer = (
            "I could not find a matching document passage for that question yet. "
            "I have sent it to the secretary for review."
        )
        return answer, 0.0, True, [], ["Try asking about a specific rule, charge, or meeting notice."]

    top = ranked_chunks[0]
    top_confidence = confidence_from_score(top["score"])
    sources = []

    for chunk in ranked_chunks:
        sources.append(
            {
                "document_id": chunk["document_id"],
                "document_title": chunk["document_title"],
                "section_ref": chunk["section_ref"],
                "chunk_index": chunk["chunk_index"],
                "excerpt": summarize_excerpt(chunk["chunk_text"]),
            }
        )

    primary_excerpt = summarize_excerpt(top["chunk_text"])
    answer = f"Based on {top['document_title']} ({top['section_ref']}), {primary_excerpt}"
    if top_confidence < 0.4:
        answer += " I am not fully confident, so this has also been flagged for secretary review."

    suggestions = build_suggestions(query, ranked_chunks)
    escalated = top_confidence < CONFIDENCE_THRESHOLD

    return answer, top_confidence, escalated, sources, suggestions


def local_document_storage_root() -> Path:
    root = Path(__file__).resolve().parents[1] / ".local_storage" / "documents"
    root.mkdir(parents=True, exist_ok=True)
    return root


def persist_local_file(document_id: str, file_name: str, file_bytes: bytes) -> str:
    storage_root = local_document_storage_root() / document_id
    storage_root.mkdir(parents=True, exist_ok=True)
    path = storage_root / file_name
    path.write_bytes(file_bytes)
    return str(path)


def safe_json_dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=True)


def safe_json_loads(value: Any, default: Any) -> Any:
    if value in (None, ""):
        return default
    if isinstance(value, (dict, list)):
        return value
    try:
        return json.loads(value)
    except Exception:
        return default


def try_upload_to_storage(db: Client, bucket_name: str, object_path: str, file_bytes: bytes, content_type: str) -> str | None:
    try:
        bucket = db.storage.from_(bucket_name)
        bucket.upload(
            object_path,
            file_bytes,
            file_options={"content-type": content_type},
        )
        return object_path
    except Exception:
        return None


def insert_analytics_event(db: Client, society_id: str | None, user_id: str | None, event_name: str, properties: dict[str, Any]) -> None:
    try:
        db.table("analytics_events").insert(
            {
                "society_id": society_id,
                "user_id": user_id,
                "event_name": event_name,
                "properties": properties,
            }
        ).execute()
    except Exception:
        return


def serialize_document_row(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": row.get("id"),
        "society_id": row.get("society_id"),
        "title": row.get("title"),
        "file_name": row.get("file_name"),
        "file_type": row.get("file_type"),
        "storage_path": row.get("storage_path"),
        "storage_bucket": row.get("storage_bucket"),
        "status": row.get("status"),
        "chunk_count": row.get("chunk_count", 0),
        "file_size_bytes": row.get("file_size_bytes", 0),
        "uploaded_by_user_id": row.get("uploaded_by_user_id"),
        "uploaded_at": row.get("uploaded_at"),
        "indexed_at": row.get("indexed_at"),
        "error_message": row.get("error_message"),
        "processing_step": row.get("processing_step"),
        "created_at": row.get("created_at"),
        "updated_at": row.get("updated_at"),
    }


def serialize_interaction_row(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": row.get("id"),
        "society_id": row.get("society_id"),
        "user_id": row.get("user_id"),
        "query_text": row.get("query_text"),
        "query_type": row.get("query_type"),
        "transcript_text": row.get("transcript_text"),
        "response_text": row.get("response_text"),
        "confidence": row.get("confidence"),
        "response_time_ms": row.get("response_time_ms"),
        "sources": safe_json_loads(row.get("sources"), []),
        "suggestions": safe_json_loads(row.get("suggestions"), []),
        "helpful": row.get("helpful"),
        "feedback_text": row.get("feedback_text"),
        "asked_secretary": row.get("asked_secretary"),
        "escalated": row.get("escalated"),
        "escalation_reason": row.get("escalation_reason"),
        "created_at": row.get("created_at"),
        "updated_at": row.get("updated_at"),
    }

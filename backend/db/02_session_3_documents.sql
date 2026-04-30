-- backend/db/02_session_3_documents.sql

-- Enable pgvector if not enabled
CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public;

-- Documents table
CREATE TABLE IF NOT EXISTS public.documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    society_id UUID NOT NULL REFERENCES public.societies(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    file_type TEXT NOT NULL,
    file_url TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'queued', -- queued, extracting, chunking, indexing, indexed, failed
    chunk_count INT DEFAULT 0,
    uploaded_by UUID NOT NULL REFERENCES public.users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Embeddings table
CREATE TABLE IF NOT EXISTS public.embeddings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    society_id UUID NOT NULL REFERENCES public.societies(id) ON DELETE CASCADE,
    document_id UUID NOT NULL REFERENCES public.documents(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    embedding VECTOR(1536), -- text-embedding-3-small uses 1536 dimensions
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create HNSW or IVFFlat index for similarity search
CREATE INDEX IF NOT EXISTS embeddings_society_id_idx ON public.embeddings(society_id);
CREATE INDEX IF NOT EXISTS embeddings_document_id_idx ON public.embeddings(document_id);
-- We use a generic hnsw index for vector search
CREATE INDEX ON public.embeddings USING hnsw (embedding vector_cosine_ops);

-- Bot interactions/Logs
CREATE TABLE IF NOT EXISTS public.bot_interactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    society_id UUID NOT NULL REFERENCES public.societies(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES public.users(id),
    query_text TEXT NOT NULL,
    response_text TEXT,
    is_voice BOOLEAN DEFAULT FALSE,
    helpful BOOLEAN DEFAULT NULL, -- NULL = no feedback, TRUE = helpful, FALSE = not helpful
    escalated BOOLEAN DEFAULT FALSE,
    cititation_metadata JSONB DEFAULT '[]'::jsonb,
    token_usage INT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Storage bucket for documents
INSERT INTO storage.buckets (id, name, public) VALUES ('documents', 'documents', true) ON CONFLICT (id) DO NOTHING;

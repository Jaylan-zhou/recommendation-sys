CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS document (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR NOT NULL,
    summary TEXT NOT NULL,
    summary_embedding vector(512),
    file_type VARCHAR DEFAULT 'json',
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS segment (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES document(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    embedding vector(512),
    chunk_position INTEGER NOT NULL,
    chunk_size INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_document_summary_embedding
    ON document USING hnsw (summary_embedding vector_cosine_ops);

CREATE INDEX IF NOT EXISTS idx_segment_embedding
    ON segment USING hnsw (embedding vector_cosine_ops);

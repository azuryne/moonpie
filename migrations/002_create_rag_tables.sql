---- Documents: one row per pdf or source
CREATE TABLE IF NOT EXISTS documents (
    id          SERIAL PRIMARY KEY,
    source_id   TEXT UNIQUE NOT NULL, 
    title       TEXT NOT NULL, 
    authors     TEXT,
    year        INTEGER,
    topic       TEXT NOT NULL, 
    subtopic    TEXT, 
    source_type TEXT NOT NULL, 
    url         TEXT,
    drive_file_id   TEXT, 
    referenced_in   JSONB,
    ingested_at     TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_documents_topic ON documents(topic);
CREATE INDEX IF NOT EXISTS idx_documents_source_type ON documents(source_type);

---- Chunks: one row per chunk of text + its embedding 
---- Hot filters fields DENORMALIZED for fast HNSW-filtered search 
CREATE TABLE IF NOT EXISTS chunks (
    id              SERIAL PRIMARY KEY,
    document_id     INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE, 
    chunk_index     INTEGER NOT NULL, 
    content         TEXT NOT NULL,
    embedding       vector(1024) NOT NULL,  -- BGE-M3 dense dimension 
    topic           TEXT NOT NULL, 
    subtopic        TEXT, 
    source_type     TEXT NOT NULL, 
    token_count     INTEGER,
    page_number     INTEGER,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_chunks_embedding
    ON chunks USING hnsw (embedding vector_cosine_ops); 

CREATE INDEX IF NOT EXISTS idx_chunks_document_id ON chunks(document_id); 
CREATE INDEX IF NOT EXISTS idx_chunks_topic ON chunks(topic); 
CREATE INDEX IF NOT EXISTS idx_chunks_source_type ON chunks(source_type); 

------ Ingested files 
CREATE TABLE IF NOT EXISTS ingested_files(
    drive_file_id      TEXT PRIMARY KEY, 
    file_hash          TEXT NOT NULL, 
    document_id        INTEGER REFERENCES documents(id) ON DELETE SET NULL, 
    ingested_at        TIMESTAMPTZ DEFAULT NOW()
)
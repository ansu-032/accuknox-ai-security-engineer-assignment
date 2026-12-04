# Task 1.5 - Most Complex Database Code
  
**GitHub Link:** `Citely` [RAG-doc Q&A](https://github.com/ansu-032/RAG-doc-Q-A) - [src/db/models.py](https://github.com/ansu-032/RAG-doc-Q-A/blob/main/src/db/models.py), [alembic/versions/](https://github.com/ansu-032/RAG-doc-Q-A/tree/main/alembic/versions)

## Summary

Citely is a multi-document RAG Q&A app where users can upload files without creating an account, ask questions across one or more documents, and get answers with page citations. For the database layer, I used PostgreSQL with `pgvector`, async SQLAlchemy 2.0, and Alembic so user sessions, file metadata, extracted text chunks, 384-dimensional embeddings, and timing logs all live in one database instead of syncing Postgres with a separate vector store.

## Schema Overview

```mermaid
erDiagram
    USER_SESSIONS ||--o{ UPLOADED_FILES : "owns via cookie"
    UPLOADED_FILES ||--o{ DOCUMENT_CHUNKS : "splits into (CASCADE)"
    UPLOADED_FILES ||--o{ MODEL_PERFORMANCE : "logs runs (SET NULL)"

    USER_SESSIONS {
        uuid id PK "gen_random_uuid()"
        timestamptz last_activity_at "Indexed for cleanup"
        timestamptz created_at
    }

    UPLOADED_FILES {
        uuid id PK
        uuid session_id FK
        text original_filename
        bigint size_bytes
        varchar64 sha256_checksum "Indexed"
        text minio_bucket "Unique with object_key"
        text minio_object_key
        file_status status "pending/processing/ready/failed"
        int page_count
        int chunk_count
    }

    DOCUMENT_CHUNKS {
        uuid id PK
        uuid file_id FK "ON DELETE CASCADE"
        int chunk_index "Unique with file_id"
        int page_number "Nullable"
        text content
        vector384 embedding "HNSW cosine index"
    }

    MODEL_PERFORMANCE {
        uuid id PK
        uuid file_id FK "ON DELETE SET NULL"
        text operation "ingestion or query"
        bool success
        int total_ms "Stage timings"
        real top_similarity
        real avg_similarity
        bool answer_found
    }
```

## Request and Cleanup Flow

```mermaid
flowchart LR
    A["File Upload"] --> B["Create or update UserSession"]
    B --> C["Insert UploadedFile (pending)"]
    C -->|"Background job"| D["Extract text and chunk"]
    D --> E["Store DocumentChunks + 384-d vectors"]
    E -->|"HNSW cosine index"| F["Filter by session/file + vector search"]
    C --> G["Write ingestion timings to ModelPerformance"]
    F --> G2["Write query timings and similarity scores"]
    B -->|"Idle timeout"| H["Delete session -> cascades files & chunks"]
    H -->|"Keep metrics"| I["ModelPerformance.file_id -> NULL"]
```

## Tables and Key Constraints

| Table (`Model`) | Purpose | Key Database Choices |
|---|---|---|
| `user_sessions` (`UserSession`) | Anonymous browser sessions via cookie | Indexed `last_activity_at` so a cleanup job can find and drop expired sessions quickly. |
| `uploaded_files` (`UploadedFile`) | File status, checksum, and MinIO pointer | Native PostgreSQL `Enum` (`pending`, `processing`, `ready`, `failed`), `UniqueConstraint("minio_bucket", "minio_object_key")` to avoid object collisions, and indexed `sha256_checksum`. |
| `document_chunks` (`DocumentChunk`) | Chunk text, page number, and embeddings | `Vector(384)` column with an HNSW index (`vector_cosine_ops`), `UniqueConstraint("file_id", "chunk_index")`, and `ON DELETE CASCADE`. |
| `model_performance` (`ModelPerformance`) | Ingestion/query latency (`extraction_ms` to `total_ms`) and similarity metrics | `CheckConstraint` limiting `operation` to `'ingestion'` or `'query'`, descending `created_at` index for recent stats, and `ON DELETE SET NULL`. |

## What Makes This Setup Interesting

1. **Relational filtering and vector search in one query:** Storing `Vector(384)` embeddings alongside `session_id`, `file_id`, and `status` in PostgreSQL lets similarity search filter by user session and file state inside a single SQL query, without keeping a separate vector database in sync.
2. **Async session management (`src/db/session.py`):** Configured `create_async_engine(..., pool_pre_ping=True)` and `async_sessionmaker(expire_on_commit=False)` so FastAPI background ingestion and concurrent queries do not block the event loop.
3. **Different delete rules for chunks vs. metrics:** Removing an `UploadedFile` (or an expired `UserSession`) cascades down to `DocumentChunk` via `ondelete="CASCADE"` and SQLAlchemy `delete-orphan` so stale vectors do not linger. At the same time, `ModelPerformance.file_id` uses `ondelete="SET NULL"` so latency and similarity benchmarks stay intact after temporary user files are deleted.
4. **Alembic migrations (`alembic/versions/`):** Schema updates are versioned rather than recreated from scratch:
   - `0001_create_initial_tables.py` - the initial tables and indexes
   - `0002_add_user_sessions.py` - anonymous session isolation
   - `0003_add_page_number_to_document_chunks.py` - page-level citations


from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://rag:ragpassword@localhost:5432/rag_jobs")
EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME", "BAAI/bge-small-zh-v1.5")
EMBEDDING_DIMENSIONS = 512
CHUNK_SIZE = 300
CHUNK_OVERLAP = 50
SEED_COUNT = int(os.getenv("SEED_COUNT", "1000"))
DOC_TOP_K = int(os.getenv("DOC_TOP_K", "20"))
TOP_K = int(os.getenv("TOP_K", "10"))

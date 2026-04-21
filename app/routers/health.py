from __future__ import annotations

from fastapi import APIRouter

from ..database import get_connection
from ..embedding import get_model
from ..models import HealthResponse

router = APIRouter(prefix="/api", tags=["system"])


@router.get("/health", response_model=HealthResponse)
def health():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM document")
            doc_count = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM segment")
            seg_count = cur.fetchone()[0]
    finally:
        conn.close()

    model = get_model()
    return HealthResponse(
        status="ok",
        document_count=doc_count,
        segment_count=seg_count,
        model_loaded=model is not None,
    )

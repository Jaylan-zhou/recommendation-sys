from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, UploadFile

from ..database import search_similar_segments
from ..embedding import encode
from ..config import TOP_K
from ..models import RecommendResponse

router = APIRouter(prefix="/api", tags=["recommend"])


@router.post("/recommend", response_model=RecommendResponse)
def recommend(resume: UploadFile = File(...)):
    if not resume.filename or not resume.filename.endswith(".txt"):
        raise HTTPException(status_code=400, detail="仅支持 .txt 格式的简历文件")

    text = resume.file.read().decode("utf-8")
    if len(text.strip()) < 20:
        raise HTTPException(status_code=400, detail="简历内容过短，请上传更完整的简历")

    query_embedding = encode([text])[0]
    results = search_similar_segments(query_embedding, top_k=TOP_K)

    return RecommendResponse(
        success=True,
        query_preview=text[:100],
        matches=results,
    )

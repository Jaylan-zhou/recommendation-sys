from __future__ import annotations

import io
import os

import pdfplumber
from fastapi import APIRouter, File, HTTPException, UploadFile

from ..database import search_documents_by_summary, search_similar_segments
from ..embedding import encode
from ..config import DOC_TOP_K, TOP_K
from ..models import RecommendResponse

router = APIRouter(prefix="/api", tags=["recommend"])


def extract_pdf_text(upload: UploadFile) -> str:
    raw_bytes = upload.file.read()
    parts = []
    with pdfplumber.open(io.BytesIO(raw_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                parts.append(page_text)
    return "\n".join(parts)


@router.post("/recommend", response_model=RecommendResponse)
def recommend(resume: UploadFile = File(...)):
    if not resume.filename:
        raise HTTPException(status_code=400, detail="请上传简历文件")

    ext = os.path.splitext(resume.filename)[1].lower()
    if ext not in (".txt", ".pdf"):
        raise HTTPException(status_code=400, detail="仅支持 .txt 和 .pdf 格式的简历文件")

    if ext == ".pdf":
        text = extract_pdf_text(resume)
    else:
        text = resume.file.read().decode("utf-8")

    if len(text.strip()) < 20:
        raise HTTPException(status_code=400, detail="简历内容过短，请上传更完整的简历")

    query_embedding = encode([text])[0]

    # 第一阶段：文档摘要预过滤
    doc_ids = search_documents_by_summary(query_embedding, top_k=DOC_TOP_K)

    # 第二阶段：在召回文档的分段内检索，零召回则降级全表检索
    if doc_ids:
        results = search_similar_segments(query_embedding, top_k=TOP_K, document_ids=doc_ids)
    else:
        results = search_similar_segments(query_embedding, top_k=TOP_K)

    return RecommendResponse(
        success=True,
        query_preview=text[:100],
        matches=results,
    )

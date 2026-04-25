"""
数据入库脚本：读取 cleaned_jobs.json → 分片 → 向量化 → 写入 PostgreSQL

用法：
    uv run python scripts/seed_data.py
    SEED_COUNT=500 uv run python scripts/seed_data.py
"""

from __future__ import annotations

import json
import os
import re
import sys

# 将项目根目录加入 path，以便导入 app 模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import CHUNK_SIZE, CHUNK_OVERLAP, SEED_COUNT
from app.database import get_connection, insert_document, insert_segments
from app.embedding import encode

from langchain_text_splitters import RecursiveCharacterTextSplitter


def clean_chunk(text: str) -> str:
    """去除分片头部残留的标点和空白。"""
    return re.sub(r'^[\s。；，、：！？\n]+', '', text).strip()


def build_name(record: dict) -> str:
    return f"{record['job_title']} - {record['company']}"


def build_summary(record: dict) -> str:
    parts = [
        record.get("job_title", ""),
        record.get("company", ""),
        record.get("location", ""),
        record.get("salary", ""),
        record.get("experience", ""),
        record.get("education", ""),
        record.get("category", ""),
    ]
    return " | ".join(p for p in parts if p)


def main():
    data_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "cleaned_jobs.json")
    print(f"读取数据: {data_path}")
    with open(data_path, "r", encoding="utf-8") as f:
        all_records = json.load(f)

    records = all_records[:SEED_COUNT]
    # 确保两个方向各取一半
    data_analysis = [r for r in all_records if r.get("category") == "数据分析"]
    ops = [r for r in all_records if r.get("category") == "运维"]
    half = SEED_COUNT // 2
    records = data_analysis[:half] + ops[:half]
    print(f"取 {len(records)} 条记录（数据分析 {min(half, len(data_analysis))} + 运维 {min(half, len(ops))}，共 {len(all_records)} 条）")

    # 初始化分片器
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "；", "，", " "],
        length_function=len,
    )

    # 阶段1：构建所有 document 和 segment 文本
    print("阶段1：构建文档摘要与分片...")
    doc_infos = []  # [(name, summary, chunks_text)]
    for rec in records:
        name = build_name(rec)
        summary = build_summary(rec)
        chunks = splitter.split_text(rec["job_description"])
        if not chunks:
            chunks = [rec["job_description"]]
        # 清理分片头部残留的标点和空白
        chunks = [clean_chunk(c) for c in chunks]
        chunks = [c for c in chunks if len(c) >= 10]
        doc_infos.append((name, summary, chunks))

    # 阶段2：批量编码所有摘要
    print(f"阶段2：批量编码 {len(doc_infos)} 条文档摘要...")
    summaries = [info[1] for info in doc_infos]
    summary_embeddings = encode(summaries)
    print("  摘要编码完成")

    # 阶段3：批量编码所有分片
    all_chunks = []
    chunk_indices = []  # (doc_index, chunk_position)
    for i, (_, _, chunks) in enumerate(doc_infos):
        for j, chunk in enumerate(chunks):
            all_chunks.append(chunk)
            chunk_indices.append((i, j))

    print(f"阶段3：批量编码 {len(all_chunks)} 个分片...")
    chunk_embeddings = encode(all_chunks)
    print("  分片编码完成")

    # 阶段4：写入数据库
    print("阶段4：写入数据库...")
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE document CASCADE")
        conn.commit()

        for i, (name, summary, chunks) in enumerate(doc_infos):
            doc_id = insert_document(conn, name, summary, summary_embeddings[i])

            segments = []
            for j, chunk in enumerate(chunks):
                idx = chunk_indices.index((i, j))
                segments.append({
                    "content": chunk,
                    "embedding": chunk_embeddings[idx],
                    "chunk_position": j,
                    "chunk_size": len(chunk),
                })
            insert_segments(conn, doc_id, segments)

            if (i + 1) % 100 == 0:
                conn.commit()
                print(f"  已写入 {i + 1}/{len(doc_infos)} 条文档")

        conn.commit()
        print(f"写入完成：{len(doc_infos)} 条文档，{len(all_chunks)} 个分片")
    finally:
        conn.close()

    # 验证
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM document")
            doc_count = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM segment")
            seg_count = cur.fetchone()[0]
        print(f"\n验证：document={doc_count}, segment={seg_count}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()

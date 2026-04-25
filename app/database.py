from __future__ import annotations

from typing import Dict, List

import psycopg2
from psycopg2.extras import execute_values

from .config import DATABASE_URL


def get_connection():
    return psycopg2.connect(DATABASE_URL)


def insert_document(conn, name: str, summary: str, summary_embedding: List[float]) -> str:
    with conn.cursor() as cur:
        cur.execute(
            """INSERT INTO document (name, summary, summary_embedding)
               VALUES (%s, %s, %s::vector) RETURNING id""",
            (name, summary, str(summary_embedding)),
        )
        return str(cur.fetchone()[0])


def insert_segments(conn, document_id: str, segments: List[Dict]):
    with conn.cursor() as cur:
        values = [
            (document_id, s["content"], str(s["embedding"]), s["chunk_position"], s["chunk_size"])
            for s in segments
        ]
        execute_values(
            cur,
            """INSERT INTO segment (document_id, content, embedding, chunk_position, chunk_size)
               VALUES %s""",
            values,
            template="(%s, %s, %s::vector, %s, %s)",
        )


def search_documents_by_summary(
    query_embedding: List[float], top_k: int = 20
) -> List[str]:
    """第一阶段：基于摘要向量预过滤，返回最相关的文档 ID 列表。"""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT id
                   FROM document
                   ORDER BY summary_embedding <=> %s::vector
                   LIMIT %s""",
                (str(query_embedding), top_k),
            )
            return [str(row[0]) for row in cur.fetchall()]
    finally:
        conn.close()


def search_similar_segments(
    query_embedding: List[float],
    top_k: int = 10,
    document_ids: List[str] | None = None,
) -> List[Dict]:
    """第二阶段：在分段表上做向量检索。

    若传入 document_ids，则限定在这些文档的分段内检索（第一阶段召回）；
    否则全表检索（零召回降级）。
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            if document_ids:
                cur.execute(
                    """SELECT s.content, s.chunk_position, d.name, d.summary,
                              1 - (s.embedding <=> %s::vector) AS similarity
                       FROM segment s
                       JOIN document d ON d.id = s.document_id
                       WHERE s.document_id IN (
                           SELECT id FROM document
                           WHERE id = ANY(%s::uuid[])
                       )
                       ORDER BY s.embedding <=> %s::vector
                       LIMIT %s""",
                    (str(query_embedding), document_ids,
                     str(query_embedding), top_k),
                )
            else:
                cur.execute(
                    """SELECT s.content, s.chunk_position, d.name, d.summary,
                              1 - (s.embedding <=> %s::vector) AS similarity
                       FROM segment s
                       JOIN document d ON d.id = s.document_id
                       ORDER BY s.embedding <=> %s::vector
                       LIMIT %s""",
                    (str(query_embedding), str(query_embedding), top_k),
                )
            return [
                {
                    "content": row[0],
                    "chunk_position": row[1],
                    "job_name": row[2],
                    "job_summary": row[3],
                    "similarity": round(float(row[4]), 4),
                }
                for row in cur.fetchall()
            ]
    finally:
        conn.close()

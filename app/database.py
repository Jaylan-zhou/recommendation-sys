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


def search_similar_segments(query_embedding: List[float], top_k: int = 10) -> List[Dict]:
    conn = get_connection()
    try:
        with conn.cursor() as cur:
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

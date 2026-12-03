import numpy as np

from ingest.config import EMBEDDING_MODEL
from ingest.embed import embed_query
from ingest.models import Hit

SQL = """
select c.id, c.source, c.fiscal_year, c.chunk_index, c.text,
    1 - (e.embedding <=> %s) as score
from embeddings e
join chunks c on c.id = e.chunk_id
where e.model = %s and c.chunker = %s
order by score desc
limit %s
"""

def retrieve(conn, question: str, chunker: str, k: int = 5) -> list[Hit]:
  vector = np.array(embed_query(question))
  rows = conn.execute(SQL, (vector, EMBEDDING_MODEL, chunker, k)).fetchall()
  return [
    Hit(chunk_id=chunk_id, source=source, fiscal_year=fiscal_year, chunk_index=chunk_index, text=text, score=score) 
    for chunk_id, source, fiscal_year, chunk_index, text, score in rows
  ]
import numpy as np

from ingest.models import Chunk

def insert_chunks(conn, chunks: list[Chunk], chunker: str) -> list[int]:
  """
  Insert chunks into the chunks table and return their ids in input order.
  """
  if not chunks:
    raise ValueError("insert_chunks called with no chunks")
  sql = """
    insert into chunks (text, source, fiscal_year, source_url, chunker, chunk_index, token_count)
    values (%s, %s, %s, %s, %s, %s, %s)
    on conflict (source, fiscal_year, chunker, chunk_index)
    do update set text = excluded.text,
              source_url = excluded.source_url,
              token_count = excluded.token_count
    returning id
  """
  params = [(chunk.text, chunk.metadata.source, chunk.metadata.fiscal_year, chunk.metadata.source_url, chunker, chunk.chunk_index, chunk.token_count) for chunk in chunks]
  with conn.cursor() as cur:
    cur.executemany(sql, params, returning=True)
    ids = []
    while True:
      ids.append(cur.fetchone()[0])
      if not cur.nextset():
        break

    return ids

def insert_embeddings(conn, chunk_ids: list[int], embeddings: list[list[float]], model: str) -> None:
  if len(chunk_ids) != len(embeddings):
    raise ValueError(f"{len(chunk_ids)} chunk ids but {len(embeddings)} embeddings")

  sql = """
  insert into embeddings (chunk_id, model, embedding)
  values (%s, %s, %s)
  on conflict (chunk_id, model)
  do update set embedding = excluded.embedding
  """
  params = [(chunk_id, model, np.array(embedding)) for chunk_id, embedding in zip(chunk_ids, embeddings)]    #chunk_ids[i] pairs with embeddings[i]. That's the order guarantee from your docstring.
  with conn.cursor() as cur:
    cur.executemany(sql, params)
  
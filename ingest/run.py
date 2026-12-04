from pathlib import Path
import os
import psycopg

from pgvector.psycopg import register_vector

from ingest.chunk import CHUNK_OVERLAP, CHUNK_SIZE, chunk_document
from ingest.embed import embed_chunks, BATCH_SIZE
from ingest.load import load_documents
from ingest.store import insert_chunks, insert_embeddings
from ingest.config import EMBEDDING_MODEL
from ingest.cost import cost

CHUNKER = "sliding_window_v1"

DATA_DIR = Path(__file__).parent.parent / "data" / "processed"

def main() -> None:
  # 1. documents = load the documents from DATA_DIR
  documents = load_documents(DATA_DIR)
  # 2. chunks = empty list
  chunks = []
  #    for each document: extend chunks with chunk_document(document, CHUNK_SIZE, CHUNK_OVERLAP)
  for document in documents:
    chunks.extend(chunk_document(document, CHUNK_SIZE, CHUNK_OVERLAP))
  # 3. vectors, total_tokens = embed all the chunks with BATCH_SIZE
  vectors, total_tokens = embed_chunks(chunks, BATCH_SIZE)
  # 4. average = the sum of every chunk's token_count, divided by the number of chunks
  average =  sum(chunk.token_count for chunk in chunks) / len(chunks)
  # 5. print the four numbers 
  print(f"Chunker:        {CHUNKER}")
  print(f"Model:          {EMBEDDING_MODEL}")
  print(f"Files:          {len(documents)}")
  print(f"Chunks:         {len(chunks)}")
  print(f"Avg chunk size: {average:.1f} tokens")
  print(f"Embedding cost: ${cost(EMBEDDING_MODEL, total_tokens):.4f} ({total_tokens:,} tokens)")

  database_url = os.environ["DATABASE_URL"]
  with psycopg.connect(database_url) as conn:
    register_vector(conn)
    ids = insert_chunks(conn, chunks, CHUNKER)
    insert_embeddings(conn, ids, vectors, EMBEDDING_MODEL)

  print(f"Inserted:       {len(ids)} chunks, {len(vectors)} embeddings")

if __name__ == "__main__":
  main()
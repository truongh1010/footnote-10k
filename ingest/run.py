from pathlib import Path

from ingest.chunk import CHUNK_OVERLAP, CHUNK_SIZE, chunk_document
from ingest.embed import embed_chunks, embedding_cost, BATCH_SIZE
from ingest.load import load_documents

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
  print(f"Files:          {len(documents)}")
  print(f"Chunks:         {len(chunks)}")
  print(f"Avg chunk size: {average:.1f} tokens")
  print(f"Embedding cost: ${embedding_cost(total_tokens):.4f} ({total_tokens:,} tokens)")

if __name__ == "__main__":
  main()
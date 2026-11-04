from pathlib import Path
from ingest.load import load_documents
from ingest.chunk import chunk_document, CHUNK_SIZE, CHUNK_OVERLAP
from ingest.embed import embed_chunks, embedding_cost

docs = load_documents(Path("data/processed"))
chunks = chunk_document(docs[0], CHUNK_SIZE, CHUNK_OVERLAP)

vectors, tokens = embed_chunks(chunks[:3], batch_size=2)   # 2 forces two batches
print(len(vectors))                       # 3
print(len(vectors[0]))                    # 1536
print(tokens, sum(c.token_count for c in chunks[:3]))   # should be close
print(f"${embedding_cost(tokens):.6f}")
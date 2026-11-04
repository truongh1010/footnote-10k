import tiktoken

from ingest.config import EMBEDDING_MODEL
from ingest.models import Chunk, Document
from pathlib import Path
from ingest.load import load_documents

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

def make_windows(tokens: list[int], size: int, overlap: int) -> list[list[int]]:
  # 1. if overlap >= size, raise ValueError (the window would never move forward)
    # 2. step = size - overlap
  # 3. windows = empty list
  # 4. for start in range(0, len(tokens), step):
  #        append tokens[start : start + size] to windows
  #        if start + size >= len(tokens): break
  # 5. return windows
  if overlap >= size:
      raise ValueError(f"overlap ({overlap}) must be smaller than size ({size})")

  step = size - overlap       # this is where each chunk starts
  windows = []

  for start in range(0, len(tokens), step):
     windows.append(tokens[start : start + size])
     if start + size >= len(tokens):      # we reach the end of tokens
        break
  return windows

ENCODING = tiktoken.encoding_for_model(EMBEDDING_MODEL)

def chunk_document(document: Document, size: int, overlap: int) -> list[Chunk]:
  # 1. tokens = ENCODING.encode(document.text)
  # 2. windows = make_windows(tokens, size, overlap)
  # 3. build one Chunk per window:
  #      text        = ENCODING.decode(window)
  #      metadata    = document.metadata   (shared, which is safe because it's frozen)
  #      chunk_index = the window's position  (enumerate gives you this)
  #      token_count = len(window)
  # 4. return the list of chunks

  # turn text into tokens
  tokens = ENCODING.encode(document.text)
  # split tokens into windows
  chunks = []
  windows = make_windows(tokens, size, overlap)
  for index, window in enumerate(windows):
    chunks.append(
      Chunk(
        text = ENCODING.decode(window),
        metadata = document.metadata,
        chunk_index = index,
        token_count = len(window)   
      )
    )
    
  return chunks


# docs = load_documents(Path("data/processed"))
# chunks = chunk_document(docs[0], CHUNK_SIZE, CHUNK_OVERLAP)

# print(len(chunks))
# print(chunks[0].chunk_index, chunks[0].token_count, chunks[0].metadata.source)
# print(chunks[0].text[-200:])
# print("-----")
# print(chunks[1].text[:200])

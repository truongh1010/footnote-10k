from openai import OpenAI
from dotenv import load_dotenv

from ingest.config import EMBEDDING_MODEL, EMBEDDING_PRICE_PER_MILLION
from ingest.models import Chunk

load_dotenv(override=True)

BATCH_SIZE = 100          # 100 * 500 = 50,000 tokens per request
CLIENT = OpenAI()

def embed_chunks(chunks: list[Chunk], batch_size: int) -> tuple[list[list[float]], int]:
  vectors = []
  total_tokens = 0
  for start in range(0, len(chunks), batch_size):
    batch = chunks[start : start + batch_size]     
    texts = [chunk.text for chunk in batch]
    response = CLIENT.embeddings.create(model=EMBEDDING_MODEL, input=texts)
    vectors.extend(item.embedding for item in response.data)
    total_tokens += response.usage.total_tokens
  if len(vectors) != len(chunks):
    raise ValueError(f"Number of vectors ({len(vectors)}) is not the same as number of chunks ({len(chunks)})")

  return vectors, total_tokens

def embedding_cost(tokens: int) -> float:
  # tokens ÷ 1,000,000 × price per million
  cost = tokens / 1000000 * EMBEDDING_PRICE_PER_MILLION
  return cost

def embed_query(question: str) -> list[float]:
  response = CLIENT.embeddings.create(model=EMBEDDING_MODEL, input=question)
  return response.data[0].embedding
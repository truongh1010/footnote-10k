import os

import psycopg
from dotenv import load_dotenv
from openai import OpenAI

# load env variables
load_dotenv(override=True)

def check_openai() -> None:
  openai_api_key = os.environ["OPENAI_API_KEY"]
  client = OpenAI(api_key=openai_api_key)
  response = client.embeddings.create(model="text-embedding-3-small", input="hello")
  print(f"OpenAI OK: embeddings has {len(response.data[0].embedding)} dimensions")

def check_database() -> None:
  with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
    row = conn.execute(
      "select extversion from pg_extension where extname = 'vector'"
    ).fetchone()
  if row is None:
    raise RuntimeError("Connected, but pgvector is not enabled")
  print(f"Supabase OK: pgvector {row[0]}")

if __name__ == "__main__":
  check_openai()
  check_database()

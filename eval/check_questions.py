import json
from pathlib import Path
import psycopg
import os
from dotenv import load_dotenv

from pgvector.psycopg import register_vector
from eval.gold import gold_chunk_ids
from ingest.config import CHUNKER

load_dotenv()

DATA_DIR = Path(__file__).parent.parent / "data" / "processed"
QUESTIONS_PATH = Path(__file__).parent /"questions_v1.jsonl"

def main() -> None:
  lines = QUESTIONS_PATH.read_text(encoding="utf-8").splitlines()
  questions = [json.loads(line) for line in lines if line.strip()]

  for q in questions:
    for ev in q["evidence"]:
      filing = (DATA_DIR / ev["file"]).read_text(encoding="utf-8")
      count = filing.count(ev["text"])
      if count != 1:
        print(f"{q['id']}: found {count}x -> {ev['text'][:60]}")

  print(f"Checked {len(questions)} questions")

  with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
    answerable = [q for q in questions if q["evidence"]]

    unreachable = []
    for q in answerable:
      if not gold_chunk_ids(conn, q["evidence"], CHUNKER):
        unreachable.append(q["id"])
    print(f"Reachable: {len(answerable) - len(unreachable)}/{len(answerable)}")
    print(f"Unreachable: {unreachable}")

    split = []
    total = 0
    for q in answerable:
      for ev in q["evidence"]:
        total += 1
        if not gold_chunk_ids(conn, [ev], CHUNKER):
          split.append(f"{q['id']}: {ev['text'][:50]}")
    print(f"Snippets split by a chunk boundary: {len(split)}/{total}")
    for s in split:
      print(f"  {s}") 

if __name__ == "__main__":
  main()
import json
import sys
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data" / "processed"
QUESTION_PATH = Path(__file__).parent / "questions.jsonl"
WINDOW = 400

def show_context(filing: str, snippet: str) -> str:
  start = filing.find(snippet)
  if start == -1:
    raise ValueError(f"Snippet not found: {snippet[:60]}")
  end = start + len(snippet)
  before = filing[max(0, start - WINDOW):start]
  after = filing[end:end + WINDOW]
  return f"...{before}>>>{snippet}<<<{after}..."

def main() -> None:
  company = sys.argv[1].upper()
  lines = QUESTION_PATH.read_text(encoding="utf-8").splitlines()
  questions = [json.loads(line) for line in lines if line.strip()]

  for q in questions:
    if company not in q["companies"]:
      continue
    print(f"=== {q['id']}: {q['question']} ===")
    print(f"ANSWER: {q['answer']}\n")

    for ev in q["evidence"]:
      filing = (DATA_DIR / ev["file"]).read_text(encoding="utf-8")
      print(f"[{ev['file']}]")
      print(show_context(filing, ev["text"]))
      print()
    print()

if __name__ == "__main__":
  main()
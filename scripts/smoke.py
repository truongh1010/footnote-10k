import json
import urllib.request
from pathlib import Path

URL = "http://127.0.0.1:8000/ask"
QUESTIONS_PATH = Path(__file__).parent.parent / "eval" / "questions_v1.jsonl"

def post(question: str) -> dict:
  req = urllib.request.Request(
    URL,
    data=json.dumps({"question": question}).encode(),
    headers={"Content-Type": "application/json"},
  )
  with urllib.request.urlopen(req, timeout=30) as res:
    return json.load(res)


def main() -> None:
  lines = QUESTIONS_PATH.read_text(encoding="utf-8").splitlines()
  questions = [json.loads(line) for line in lines if line.strip()]

  for i, q in enumerate(questions, 1):
    try:
      r = post(q["question"])
      print(f"{i:2} ok    {len(r['citations'])} cites  {r['answer'][:70]!r}")
    except Exception as e:
      print(f"{i:2} FAIL  {type(e).__name__}: {e}")


if __name__ == "__main__":
  main()
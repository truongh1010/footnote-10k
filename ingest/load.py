from pathlib import Path
from ingest.models import Document, FilingMetadata
import re

FILENAME_PATTERN = r"^([a-z]+)-10k-\d{4}-\d{2}-\d{2}$"


def parse_ticker(path: Path) -> str:
  match = re.fullmatch(FILENAME_PATTERN, path.stem)
  if match is None:
    raise ValueError(f"Unexpected filename: {path.name}")
  ticker = match.group(1)
  return ticker.upper()



def load_documents(data_dir: Path) -> list[Document]:
  paths = sorted(data_dir.glob("*.md"))
  if not paths:
    raise ValueError(f"No .md files found in {data_dir}")

  documents = []

  for path in paths:
    # get ticker
    ticker = parse_ticker(path)
    text = path.read_text(encoding='utf-8')
    documents.append(Document(text=text, metadata=FilingMetadata(source=ticker)))
  return documents

# docs = load_documents(Path("data/processed"))
# len(docs)                                      # 5
# for d in docs:
#   print(f"=== {d.metadata.source} | {len(d.text):,} chars ===")
#   print(d.text[:200])
#   print()
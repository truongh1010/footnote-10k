from pathlib import Path
from ingest.models import Document, FilingMetadata
import re

FILENAME_PATTERN = r"^([a-z]+)-10k-(\d{4})-\d{2}-\d{2}$"

SOURCE_URLS = {
  "amzn-10k-2025-12-31": "https://www.sec.gov/Archives/edgar/data/1018724/000101872426000004/amzn-20251231.htm",
  "googl-10k-2025-12-31": "https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm",
  "meta-10k-2025-12-31": "https://www.sec.gov/Archives/edgar/data/1326801/000162828026003942/meta-20251231.htm",
  "msft-10k-2026-06-30": "https://www.sec.gov/Archives/edgar/data/789019/000119312526323660/msft-20260630.htm",
  "nvda-10k-2026-01-25": "https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm",
}


def parse_filename(path: Path) -> tuple[str, int]:
  match = re.fullmatch(FILENAME_PATTERN, path.stem)
  if match is None:
    raise ValueError(f"Unexpected filename: {path.name}")
  ticker = match.group(1)
  fiscal_year = int(match.group(2))
  return ticker.upper(), fiscal_year



def load_documents(data_dir: Path) -> list[Document]:
  paths = sorted(data_dir.glob("*.md"))
  if not paths:
    raise ValueError(f"No .md files found in {data_dir}")

  documents = []

  for path in paths:
    # get ticker
    ticker, fiscal_year = parse_filename(path)
    source_url = SOURCE_URLS[path.stem]
    text = path.read_text(encoding='utf-8')
    documents.append(Document(
      text=text, 
      metadata=FilingMetadata(
        source=ticker, 
        fiscal_year=fiscal_year, 
        source_url=source_url
      )
    ))
  return documents

import os
from pathlib import Path
import requests
from dotenv import load_dotenv

# load env variables
load_dotenv(override=True)

FILINGS = {
    "msft-10k-2026-06-30.htm": "https://www.sec.gov/Archives/edgar/data/0000789019/000119312526323660/msft-20260630.htm",
    "googl-10k-2025-12-31.htm": "https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm",
    "amzn-10k-2025-12-31.htm": "https://www.sec.gov/Archives/edgar/data/1018724/000101872426000004/amzn-20251231.htm",
    "meta-10k-2025-12-31.htm": "https://www.sec.gov/Archives/edgar/data/1326801/000162828026003942/meta-20251231.htm",
    "nvda-10k-2026-01-25.htm": "https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm",
}

def download(filename: str, url: str, out_dir: Path) -> None:
    resp = requests.get(url, headers={"User-Agent": os.environ["SEC_USER_AGENT"]}, timeout=30)
    resp.raise_for_status()
    (out_dir / filename).write_bytes(resp.content)

if __name__ == "__main__":
    out = Path(__file__).parent.parent / "data/raw"
    out.mkdir(parents=True, exist_ok=True)
    for filename, url in FILINGS.items():
        download(filename, url, out)
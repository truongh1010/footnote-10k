# tests/test_load.py
import pytest
from pathlib import Path

from ingest.load import load_documents, parse_ticker


def test_loads_valid_files(tmp_path):
    (tmp_path / "msft-10k-2026-06-30.md").write_text("Microsoft text", encoding="utf-8")
    (tmp_path / "amzn-10k-2025-12-31.md").write_text("Amazon text", encoding="utf-8")

    documents = load_documents(tmp_path)

    assert len(documents) == 2
    assert [d.metadata.source for d in documents] == ["AMZN", "MSFT"]

def test_empty_folder_raises(tmp_path):
    # tmp_path starts empty, so just call load_documents inside pytest.raises
    with pytest.raises(ValueError):
        load_documents(tmp_path)

def test_bad_filename_raises(tmp_path):
    # 1. write a file named "notes.md"
    # 2. call load_documents inside pytest.raises
    (tmp_path / "notes.md").write_text("Some notes", encoding="utf-8")

    with pytest.raises(ValueError):
        load_documents(tmp_path)

def test_parse_ticker():
    # no tmp_path needed: parse_ticker only looks at the name, not the file
    # 1. assert parse_ticker(Path("nvda-10k-2026-01-25.md")) == "NVDA"
    # 2. check that each of these raises ValueError:
    #    "msft.md", "msft-10q-2026-06-30.md", "msft-10k-2026-06-30-draft.md"
    assert parse_ticker(Path("nvda-10k-2026-01-25.md")) == "NVDA"

@pytest.mark.parametrize(
    "filename",
    ["msft.md", "msft-10q-2026-06-30.md", "msft-10k-2026-06-30-draft.md"],
)
def test_parse_ticker_rejects_bad_names(filename):
    with pytest.raises(ValueError):
        parse_ticker(Path(filename))
import pytest
from pydantic import ValidationError

from ingest.models import Chunk, Document, FilingMetadata

def test_valid_document_and_chunk():
  metadata = FilingMetadata(source="MSFT")

  document = Document(text="Revenue grew 18%", metadata=metadata)
  chunk = Chunk(text="Revenue grew", metadata=metadata, chunk_index=0, token_count=3)

  assert document.metadata.source == "MSFT"
  assert chunk.chunk_index == 0

def test_document_rejects_empty_text():
  metadata = FilingMetadata(source="MFST")

  with pytest.raises(ValidationError):
    Document(text="", metadata=metadata)
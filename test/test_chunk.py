import pytest

from ingest.chunk import chunk_document, make_windows
from ingest.models import Document, FilingMetadata


def test_make_windows_basic():
    assert make_windows(list(range(10)), 4, 1) == [
        [0, 1, 2, 3],
        [3, 4, 5, 6],
        [6, 7, 8, 9],
    ]


def test_make_windows_short_tail():
    assert make_windows(list(range(11)), 4, 1) == [
        [0, 1, 2, 3],
        [3, 4, 5, 6],
        [6, 7, 8, 9],
        [9, 10],
    ]


def test_make_windows_input_shorter_than_size():
    assert make_windows([0, 1, 2], 4, 1) == [[0, 1, 2]]


@pytest.mark.parametrize("size, overlap", [(4, 4), (4, 5)])
def test_make_windows_rejects_bad_overlap(size, overlap):
    with pytest.raises(ValueError):
        make_windows(list(range(10)), size, overlap)


def test_chunk_document():
    document = Document(
        text="The quick brown fox jumps over the lazy dog. " * 10,
        metadata=FilingMetadata(source="MSFT"),
    )

    chunks = chunk_document(document, size=20, overlap=5)

    assert len(chunks) > 1
    assert [c.chunk_index for c in chunks] == list(range(len(chunks)))
    assert all(c.metadata.source == "MSFT" for c in chunks)
    assert all(c.token_count <= 20 for c in chunks)
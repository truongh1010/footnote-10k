from pathlib import Path

from ingest.load import parse_filename

SQL = """
select id from chunks
where source = %s and fiscal_year = %s and chunker = %s
  and position(%s in text) > 0
"""

def gold_chunk_ids(conn, evidence: list[dict], chunker: str) -> set[int]:
  ids = set()
  for ev in evidence:
    ticker, fiscal_year = parse_filename(Path(ev["file"]))
    rows = conn.execute(SQL, (ticker, fiscal_year, chunker, ev["text"])).fetchall()
    ids.update(row[0] for row in rows)
  return ids
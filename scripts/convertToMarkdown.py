import re
from pathlib import Path

from bs4 import BeautifulSoup, Tag

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"

NAME = re.compile(r"^(?P<ticker>[a-z]+)-10k-(?P<period>\d{4}-\d{2}-\d{2})$")    # must match the file name format
HIDDEN = re.compile(r"display:\s*none", re.IGNORECASE)
HEADING = re.compile(r"^(?:PART\s+(?P<part>[IV]+)|ITEM\s+(?P<num>\d+)(?P<letter>[A-C]?))\b\.?\s*(?P<title>.*)$", re.IGNORECASE)
ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4}
LABEL = re.compile(r"^([•●▪◦·]|ITEM\s+\d+[A-C]?\.)(?=\S)", re.IGNORECASE)  # gap drawn by CSS, not text
NOISE = re.compile(r"^(\d{1,3}|table of contents)$", re.IGNORECASE)
LEADING = {"$", "(", "$("}
TRAILING = {")", "%", ")%"}
MAX_HEADING_LEN = 160

def parse_name(path: Path) -> dict:
  m = NAME.match(path.stem)
  if not m:
    raise ValueError(f"Bad filing name: {path.name}")
  return {"ticker": m["ticker"].upper(), "period": m["period"]}

def clean(text: str) -> str:
  return re.sub(r"\s+", " ", text.replace("\xa0", " ")).strip()

def remove_hidden(soup: BeautifulSoup) -> None:
  while el := soup.find(style=HIDDEN):
    el.decompose()
    while el := soup.find("ix:header"):
      el.decompose()

def expand_row(tr: Tag) -> list[str]:
  cells = []
  for td in tr.find_all(["td", "th"], recursive=False):
    cells.append(clean(td.get_text(" ")))
    cells.extend([""] * (int(td.get("colspan", 1)) - 1))
  return cells

def merge_symbols(cells: list[str]) -> list[str]:
  """Attach '$' / '(' to the next value and ')' / '%' to the previous one."""
  for i, c in enumerate(cells):
    if c in LEADING:
      j = next((k for k in range(i + 1, len(cells)) if cells[k]), None)
      if j is not None:
        cells[j] = c + cells[j]
        cells[i] = ""
    elif c in TRAILING:
      j = next((k for k in range(i - 1, -1, -1) if cells[k]), None)
      if j is not None:
        cells[j] += c
        cells[i] = ""
  return cells

def collapse_columns(rows: list[list[str]]) -> list[list[str]]:
  """Merge neighboring columns that never both hold a value in the same row.
 
  10-K tables spread one year across several cells ('$', value, ')'), with the
  year header in one cell and the number in another. This puts them back in
  one column and drops empty columns along the way.
  """
  cols = [list(c) for c in zip(*rows)]
  merged = [cols[0]]
  for col in cols[1:]:
    prev = merged[-1]
    if all(not (a and b) for a, b in zip(prev, col)):
      merged[-1] = [a or b for a, b in zip(prev, col)]
    else:
      merged.append(col)
  return [list(r) for r in zip(*merged)]

def table_to_md(table: Tag) -> str:
  rows = [merge_symbols(expand_row(tr)) for tr in table.find_all("tr")]
  rows = [r for r in rows if any(r)]
  if not rows:
    return ""
  width = max(map(len, rows))
  rows = collapse_columns([r + [""] * (width - len(r)) for r in rows])
  rows = [[c.replace("|", "\\|") for c in r] for r in rows]
  lines = [f"| {' | '.join(r)} |" for r in rows]
  lines.insert(1, "|" + " --- |" * len(rows[0]))
  return "\n".join(lines)

def to_blocks(soup: BeautifulSoup) -> list[str]:
  blocks = []
  for el in soup.find_all(["table", "div", "p"]):
    if el.find_parent("table"):
      continue
    if el.name == "table":
      # some filings (e.g. AMZN) lay out "Item 7. | Title" headings as a small table
      text = clean(el.get_text(" "))
      blocks.append(text if is_heading(text) else table_to_md(el))
    elif not el.find(["div", "p", "table"]):
      # spans render inline, so join them without a separator ("B" + "USINESS")
      for br in el.find_all("br"):
        br.replace_with(" ")
      blocks.append(LABEL.sub(r"\1 ", clean(el.get_text())))
  return [b for b in blocks if b and not NOISE.match(b)]

def is_heading(text: str) -> bool:
  return len(text) < MAX_HEADING_LEN and bool(HEADING.match(text))

def heading_key(m: re.Match) -> tuple[str, tuple]:
  if m["part"]:
    return "part", (ROMAN.get(m["part"].upper(), 0),)
  return "item", (int(m["num"]), m["letter"].upper())

def to_markdown(blocks: list[str]) -> str:
  """Emit each Part/Item heading once, in filing order.

  Running page headers ("PART II", "Item 8") repeat on every page, and body
  text cross-references items, so a heading only counts when it moves forward.
  """
  lines = []
  last = {"part": (0,), "item": (0, "")}
  for b in blocks:
    m = HEADING.match(b) if len(b) < MAX_HEADING_LEN else None
    if m:
      kind, key = heading_key(m)
      bare = not m["title"] or m["title"].startswith(",")  # "Item 1B, 1C" page header
      if key > last[kind] and not (kind == "item" and bare):
        last[kind] = key
        lines.append(f"{'#' if kind == 'part' else '##'} {b}")
        continue
      if bare:
        continue  # repeated running header
    lines.append("\\" + b if b.startswith("#") else b)
  return "\n\n".join(lines) + "\n"

def convert(path: Path) -> str:
  soup = BeautifulSoup(path.read_bytes(), "lxml")
  remove_hidden(soup)
  return to_markdown(to_blocks(soup))

if __name__ == "__main__":
  paths = sorted(RAW.glob("*.htm"))
  if not paths:
    raise FileNotFoundError(f"No .htm files in {RAW}")
  OUT.mkdir(parents=True, exist_ok=True)
  for path in paths:
    parse_name(path)
    md = convert(path)
    (OUT / f"{path.stem}.md").write_text(md, encoding="utf-8")
    headings = [line for line in md.splitlines() if line.startswith("#")]
    print(f"{path.name}: {len(headings)} headings")
    for h in headings:
      print(f"  {h}")

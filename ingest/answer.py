from pathlib import Path

from ingest.models import Hit, Generation, AskResponse, Citation
from ingest.config import ANSWER_MODEL
from ingest.embed import CLIENT
from ingest.retrieve import retrieve
from ingest.cost import cost

import re
import time

CITATION_PATTERN = r"\[(\d+)\]"
ABSTAIN_TEXT = "Not in the filings"

PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "answer_v1.txt"
TEMPLATE =  PROMPT_PATH.read_text(encoding="utf-8")

def format_context(hits: list[Hit]) -> str:
  if not hits:
    raise ValueError("format_context() called with no hits")
  passages = [f"[{hit.chunk_id}] ({hit.source}, FY{hit.fiscal_year}) {hit.text}" for hit in hits]
  return "\n\n".join(passages)

def build_prompt(question: str, hits: list[Hit]) -> str:
  return TEMPLATE.format(context=format_context(hits), question= question)

def generate(prompt: str) -> Generation:
  response = CLIENT.responses.create(model=ANSWER_MODEL, input=prompt)
  return Generation(
    text=response.output_text,
    input_tokens=response.usage.input_tokens,
    output_tokens=response.usage.output_tokens
  )

def parse_citations(text: str) -> set[int]:
  return {int(match) for match in re.findall(CITATION_PATTERN, text)}

def invalid_citations(cited: set[int], hits: list[Hit]) -> set[int]:
  retrieved = {hit.chunk_id for hit in hits}
  return cited - retrieved


def is_abstention(text: str) -> bool:
  return text.strip() == ABSTAIN_TEXT

def ask(conn, question: str, chunker: str) -> AskResponse:
  start = time.perf_counter()

  hits = retrieve(conn, question, chunker)
  gen = generate(build_prompt(question, hits))
  cited = parse_citations(gen.text)

  citations = [
    Citation(company=hit.source, chunk_id=hit.chunk_id, passage=hit.text)
    for hit in hits if hit.chunk_id in cited
  ]

  latency_ms = int((time.perf_counter() - start) * 1000)

  return AskResponse(
    answer = gen.text,
    citations = citations,
    latency_ms = latency_ms,
    cost_usd = cost(ANSWER_MODEL, gen.input_tokens, gen.output_tokens)
  )
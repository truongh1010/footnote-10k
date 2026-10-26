# footnote-10k: Spec (v1)

## User

A retail investor reading annual reports. Knows basic terms (revenue, operating income, segments) but doesn't want to read 100+ pages to answer one question.

## Problem

Answers are buried in 100+ page 10-K filings. Ctrl+F misses them when the question's wording doesn't match the filing's, and some answers need several sections, or several filings, combined.

## What v1 does

Ask a question in plain English about one or more of the five companies. Get back:

- An answer grounded only in the filings
- The cited passage(s), each with company, Item/section, and source URL
- "Not found in the filings" when the corpus doesn't contain the answer. No guessing.

Cross-company answers state each company's fiscal period, because the filings don't cover the same dates.

## Corpus (frozen for v1)

| Ticker | Fiscal year | Period ended | Accession #          | Source                                                                                          |
| ------ | ----------- | ------------ | -------------------- | ----------------------------------------------------------------------------------------------- |
| MSFT   | FY2026      | 2026-06-30   | 0001193125-26-323660 | [10-K](https://www.sec.gov/Archives/edgar/data/0000789019/000119312526323660/msft-20260630.htm) |
| GOOGL  | FY2025      | 2025-12-31   | 0001652044-26-000018 | [10-K](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm)    |
| AMZN   | FY2025      | 2025-12-31   | 0001018724-26-000004 | [10-K](https://www.sec.gov/Archives/edgar/data/1018724/000101872426000004/amzn-20251231.htm)    |
| META   | FY2025      | 2025-12-31   | 0001628280-26-003942 | [10-K](https://www.sec.gov/Archives/edgar/data/1326801/000162828026003942/meta-20251231.htm)    |
| NVDA   | FY2026      | 2026-01-25   | 0001045810-26-000021 | [10-K](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm)    |

## Interfaces

Built in this order. All three call the same `ask()` function.

1. CLI (also runs the eval harness)
2. FastAPI: `POST /ask`
3. Minimal web UI: question box, answer, citations

## Retrieval (starting point)

- Chunk by 10-K Item section, then split long sections into token windows
- Each chunk stores company, fiscal year, Item, and section heading
- Embeddings stored in Supabase Postgres with pgvector

## Evaluation

50 hand-labeled questions in `evals/questions.jsonl`. Each has a category, tier, gold section(s), and expected answer.

| Category                     | Tier | Count | Metric               |
| ---------------------------- | ---- | ----- | -------------------- |
| direct_fact                  | 1    | 10    | recall@5             |
| numerical (lookup)           | 1    | 5     | recall@5             |
| temporal                     | 2    | 6     | recall@5             |
| relationship                 | 2    | 6     | recall@5             |
| numerical (computed)         | 3    | 5     | all-gold@10          |
| comparative (within company) | 3    | 3     | all-gold@10          |
| comparative (cross-company)  | 4    | 3     | all-gold@10          |
| spanning                     | 4    | 5     | all-gold@10          |
| holistic                     | 5    | 3     | rubric-graded answer |
| unanswerable                 | —    | 4     | correct refusal      |

- **recall@5**: at least one gold section appears in the top 5 chunks.
- **all-gold@10**: every gold section appears in the top 10 chunks.

Results are reported by tier, not by company.

## Success criteria (v1)

- At least 80% recall@5 on tier 1–2 questions
- Every answer cites at least one source with its URL
- Baselines recorded for tiers 3–5 and unanswerable questions; targets for those are set in v2

## Non-goals (v1)

- Companies beyond these five; 10-Q, 8-K, or earnings calls
- Automatic corpus updates
- Investment advice, ratings, or price targets
- User accounts, chat history, or deployment (v3)
- Multi-step agent reasoning (v4)

## Stack

Python, Supabase Postgres + pgvector, OpenAI API, FastAPI, React

## Open questions

- Financial tables: embed as plain text, markdown, or structured rows?
- Cross-company retrieval: one search over all filings, or a search per company with merged results?
- Chunk size and overlap
- Embedding model
- Holistic grading: rubric by hand, or a model judge with manual spot checks?

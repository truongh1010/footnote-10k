# footnote-10k

Ask a question about Microsoft, Alphabet, Amazon, Meta, or Nvidia and get
an answer from their latest 10-K, with a citation to the exact passage.

## Problem

A 10-K runs over a hundred pages. If you want to learn about a company,
for example as someone learning to invest, finding one fact means digging
through long sections and tables. A general chatbot answers faster, but
it can make up numbers, and you can't check where they came from.

footnote-10k answers only from the filings. Every answer cites the passage
it used, and if the answer isn't there, it says "Not in the filings"
instead of guessing.

## How it works

### Ingest (runs once)

```mermaid
flowchart LR
  A[10-K filings] --> B[Chunk] --> C[Embed] --> D[(Postgres + pgvector)]
```

Each filing is split into chunks, and each chunk is embedded with
`text-embedding-3-small` and stored in Postgres with pgvector.

### Answering a question

```mermaid
sequenceDiagram
  participant UI as React page
  participant API as FastAPI
  participant DB as Postgres + pgvector
  participant AI as OpenAI

  UI->>API: POST /ask {question}
  API->>AI: embed question
  AI-->>API: vector
  API->>DB: find 5 nearest chunks
  DB-->>API: chunks
  API->>AI: question + chunks
  AI-->>API: answer with [ids]
  API-->>UI: answer + citations
```

The question is embedded with the same model as the chunks, so both live in
the same vector space. The 5 nearest chunks go to the LLM with instructions
to answer only from them, cite chunk IDs like `[550]`, and reply
"Not in the filings" when the answer isn't there.

## Data

Latest 10-K for each company, downloaded from SEC EDGAR and committed to
the repo for reproducibility:

| Company   | Ticker |
| --------- | ------ |
| Microsoft | MSFT   |
| Alphabet  | GOOGL  |
| Amazon    | AMZN   |
| Meta      | META   |
| Nvidia    | NVDA   |

## How to run

**Requirements:** Python 3.9+, Node 20+, a Postgres database with the
`vector` extension (a free Supabase project works), and an OpenAI API key.

**1. Set up the environment**

```bash
git clone https://github.com/<your-username>/footnote-10k.git
cd footnote-10k
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in OPENAI_API_KEY and DATABASE_URL
```

**2. Create the tables**

Run `db/schema.sql` in your database.

**3. Ingest the filings**

```bash
python -m ingest.run
```

**4. Start the API** (terminal 1, repo root)

```bash
uvicorn app:app --reload
```

**5. Start the page** (terminal 2)

```bash
cd web
npm install
npm run dev
```

Open http://localhost:5173.

## Known limits

- **Recall isn't measured yet.** An eval set exists; scoring it is the next version.
- **Chunks can cut mid-sentence.** The current chunker uses fixed token
  windows. A paragraph-based chunker is planned.
- **Some answerable questions get "Not in the filings."** When retrieval
  misses the right chunk, the model correctly refuses to guess, but the
  user gets no answer.
- **Abstentions aren't always the exact phrase.** Some come back worded
  differently, which breaks exact-match detection.
- **Markdown in answers shows as raw text** on the page.
- **Runs locally only.** The API opens a new database connection per request.

## Roadmap

- **v2:** evals — recall@5 and answer quality on the question set
- **v3:** production — deployment, connection pooling, generated API types
- **v4:** an agent that can compare across filings

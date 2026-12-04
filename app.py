import os

import psycopg
from fastapi import FastAPI
from pgvector.psycopg import register_vector

from ingest.answer import ask
from ingest.config import CHUNKER
from ingest.models import AskResponse, AskRequest

app = FastAPI()

@app.post("/ask", response_model=AskResponse)
def ask_endpoint(request: AskRequest) -> AskResponse:
  with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
    register_vector(conn)
    return ask(conn, request.question, CHUNKER)
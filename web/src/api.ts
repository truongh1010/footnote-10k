export interface Citation {
  company: string;
  chunk_id: number;
  passage: string;
}

export interface AskResponse {
  answer: string;
  citations: Citation[];
  latency_ms: number;
  cost_usd: number;
}

export interface AskRequest {
  question: string;
}

export async function ask(question: string): Promise<AskResponse> {
  const res = await fetch("/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question } satisfies AskRequest),
  });
  if (!res.ok) throw new Error(`/ask failed: ${res.status} ${await res.text()}`);
  return res.json();
}

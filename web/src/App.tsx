import { useState, type FormEvent } from "react";
import { ask, type AskResponse, type Citation } from "./api";

export default function App() {
  const [question, setQuestion] = useState("");
  const [response, setResponse] = useState<AskResponse | null>(null);
  const [selected, setSelected] = useState<Citation | null>(null);
  const [loading, setLoading] = useState(false);                
  const [error, setError] = useState<string | null>(null);      

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setSelected(null);
    setResponse(null);                                          
    setError(null);                                             
    setLoading(true);                                           
    try {
      setResponse(await ask(question));
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err)); 
    } finally {
      setLoading(false);                                        
    }
  }

  return (
    <>
      <form onSubmit={handleSubmit}>
        <input value={question} onChange={(e) => setQuestion(e.target.value)} />
        <button disabled={loading || !question.trim()}>
          {loading ? "Asking…" : "Ask"}
        </button>
      </form>

      {error && <p>{error}</p>}

      {response && <p>{response.answer}</p>}

      {response && (
        <div>
          {response.citations.map((c) => (
            <button key={c.chunk_id} onClick={() => setSelected(c)}>
              {c.company} [{c.chunk_id}]
            </button>
          ))}
        </div>
      )}

      {selected && <blockquote>{selected.passage}</blockquote>}
    </>
  );
}
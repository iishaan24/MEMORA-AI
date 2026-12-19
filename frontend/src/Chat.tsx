import { useEffect, useState } from "react";
import { api } from "./api";

export default function Chat() {
  const [log, setLog] = useState<any[]>([]);
  const [memories, setMemories] = useState<string[]>([]);
  const [actions, setActions] = useState<any[]>([]);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [mood, setMood] = useState("");
  const refresh = () => Promise.all([api("/messages").then(setLog), api("/actions").then(setActions)])
    .catch(e => setError(e.message));
  useEffect(() => { refresh(); }, []);

  async function send() {
    if (!text.trim() || busy) return;
    setBusy(true); setError("");
    try {
      const r = await api("/chat", { message: text });
      setMemories(r.memories); setMood(r.sentiment); setText(""); await refresh();
    } catch (e) { setError((e as Error).message); }
    setBusy(false);
  }
  const confirm = (id: string) => api(`/actions/${id}/confirm`, undefined, "POST").then(refresh).catch(e => setError(e.message));

  return (
    <div className="grid gap-4 lg:grid-cols-[1fr_20rem]">
      <section className="space-y-3">
        {!log.length && <p className="text-white/60">Tell us what happened with your order.</p>}
        {log.map(m => (
          <div key={m.id} className={`panel max-w-[80%] whitespace-pre-wrap ${m.role === "user" ? "ml-auto !bg-violet-800" : ""}`}>
            {m.text}<small className="block text-white/50">{new Date(m.created).toLocaleString()}</small>
          </div>
        ))}
        {busy && <p>MEMORA is checking your history…</p>}
        {actions.filter(a => a.status === "awaiting_confirmation").map(a => (
          <div key={a.id} className="panel">Exchange order {a.order_id} for size {a.new_size}?
            <button className="btn ml-3" onClick={() => confirm(a.id)}>Confirm exchange</button></div>
        ))}
        {error && <p role="alert" className="text-rose-300">{error}</p>}
        <div className="flex gap-2">
          <input className="field" aria-label="Message" value={text} maxLength={2000} onChange={e => setText(e.target.value)} onKeyDown={e => e.key === "Enter" && send()} />
          <button className="btn" onClick={send} disabled={busy}>Send</button>
        </div>
        <button className="text-violet-300" onClick={() => setText("I want to speak to a human agent.")}>Ask for a human</button>
      </section>
      <aside className="space-y-3">
        <h2 className="font-semibold">What MEMORA recalled</h2>
        {mood && <p className="text-white/60">Current mood: {mood}</p>}
        {memories.length ? memories.map((m, i) => <p key={i} className="stitch text-sm">{m}</p>) : <p className="text-white/60">Send a message to see recalled memories.</p>}
      </aside>
    </div>
  );
}

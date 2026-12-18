import { useEffect, useState } from "react";
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "./api";

function useData(path: string) {
  const [data, setData] = useState<any>();
  const [error, setError] = useState("");
  useEffect(() => { api(path).then(setData).catch(e => setError(e.message)); }, [path]);
  return { data, error };
}

const Rows = ({ items, line }: { items: any[]; line: (x: any) => string }) =>
  items.length ? <>{items.map(x => <p key={x.id} className="panel">{line(x)}</p>)}</> : <p className="text-white/60">Nothing here yet.</p>;

export function Records() {
  const o = useData("/orders"), t = useData("/tickets");
  if (o.error || t.error) return <p role="alert">{o.error || t.error}</p>;
  if (!o.data || !t.data) return <p>Loading…</p>;
  return (
    <div className="space-y-3">
      <h2 className="text-2xl font-semibold">Orders</h2>
      <Rows items={o.data} line={x => `#${x.id} ${x.product}, size ${x.size}: ${x.status}`} />
      <h2 className="text-2xl font-semibold">Tickets</h2>
      <Rows items={t.data} line={x => `#${x.id} ${x.issue}: ${x.status}`} />
    </div>
  );
}

function Memory({ id }: { id: string }) {
  const { data, error } = useData(`/customers/${id}/memory`);
  if (error) return <p role="alert">{error}</p>;
  if (!data) return <p>Reading memory…</p>;
  return (
    <div className="space-y-3">
      <p className="panel whitespace-pre-wrap">{data.summary}</p>
      {data.memories.map((m: string, i: number) => <p key={i} className="stitch">{m}</p>)}
    </div>
  );
}

export function Admin() {
  const { data, error } = useData("/admin/overview");
  const [id, setId] = useState("");
  if (error) return <p role="alert">{error}</p>;
  if (!data) return <p>Loading…</p>;
  const open = data.tickets.filter((t: any) => !["Resolved", "Closed"].includes(t.status)).length;
  return (
    <div className="space-y-4">
      <p className="text-xl">{data.customers.length} customers, {data.tickets.length} tickets, {open} open</p>
      <div className="panel h-60">
        <ResponsiveContainer><BarChart data={data.sentiment}><XAxis dataKey="name" stroke="#aaa" /><YAxis allowDecimals={false} stroke="#aaa" /><Tooltip contentStyle={{ background: "#111630" }} /><Bar dataKey="count" fill="#8b6cf6" /></BarChart></ResponsiveContainer>
      </div>
      <h2 className="text-2xl font-semibold">Customer memory</h2>
      <select className="field max-w-sm" value={id} onChange={e => setId(e.target.value)}>
        <option value="">Choose a customer</option>
        {data.customers.map((c: any) => <option key={c.id} value={c.id}>{c.name}</option>)}
      </select>
      {id && <Memory key={id} id={id} />}
    </div>
  );
}

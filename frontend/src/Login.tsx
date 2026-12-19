import { type FormEvent, useState } from "react";
import { api } from "./api";

export default function Login({ done }: { done: () => void }) {
  const [isNew, setNew] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault(); setBusy(true); setError("");
    try {
      const body = Object.fromEntries(new FormData(e.currentTarget));
      const { token } = await api(isNew ? "/auth/register" : "/auth/login", body);
      sessionStorage.setItem("token", token); done();
    } catch (x) { setError((x as Error).message); }
    setBusy(false);
  }
  return (
    <form onSubmit={submit} className="mx-auto max-w-sm space-y-3 p-6 pt-24">
      <h1 className="text-4xl font-extrabold">Your customer never has to repeat their story.</h1>
      {isNew && <input className="field" name="name" placeholder="Name" required />}
      <input className="field" name="email" type="email" placeholder="Email" required />
      <input className="field" name="password" type="password" placeholder="Password" minLength={isNew ? 8 : 1} required />
      {error && <p role="alert" className="text-rose-300">{error}</p>}
      <button className="btn w-full" disabled={busy}>{isNew ? "Create account" : "Log in"}</button>
      <button type="button" className="text-violet-300" onClick={() => setNew(!isNew)}>{isNew ? "I have an account" : "Create an account"}</button>
    </form>
  );
}

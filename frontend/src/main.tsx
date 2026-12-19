<<<<<<< HEAD
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import './index.css'
import App from './App.tsx'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
)
=======
import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, NavLink, Navigate, Route, Routes } from "react-router-dom";
import { api } from "./api";
import Login from "./Login";
import Chat from "./Chat";
import { Records, Admin } from "./Pages";
import "./index.css";

type User = { id: string; name: string; role: string };

function App() {
  const [user, setUser] = useState<User | null>(null);
  const load = () => api<User>("/auth/me").then(setUser).catch(() => sessionStorage.clear());
  useEffect(() => { if (sessionStorage.getItem("token")) load(); }, []);
  if (!user) return <Login done={load} />;
  const admin = user.role === "admin";
  const links = admin ? [["/", "Overview and memory"]] : [["/", "Support chat"], ["/records", "Orders and tickets"]];
  return (
    <BrowserRouter>
      <div className="min-h-screen md:flex">
        <nav className="flex gap-4 p-4 md:w-56 md:flex-col md:bg-[#0d1126]">
          <strong className="text-xl">MEMORA AI</strong>
          {links.map(([to, label]) => <NavLink key={to} to={to} end className={({ isActive }) => isActive ? "text-violet-300" : "text-white/60"}>{label}</NavLink>)}
          <button className="text-left text-white/60" onClick={() => { sessionStorage.clear(); setUser(null); }}>Log out {user.name}</button>
        </nav>
        <main className="min-w-0 flex-1 p-4">
          <Routes>
            <Route path="/" element={admin ? <Admin /> : <Chat />} />
            {!admin && <Route path="/records" element={<Records />} />}
            <Route path="*" element={<Navigate to="/" />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764

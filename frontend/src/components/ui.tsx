import type { ReactNode } from 'react'

export function PageHeading({ eyebrow, title, action }: { eyebrow?: string; title: string; action?: ReactNode }) {
  return <div className="page-heading"><div>{eyebrow && <p>{eyebrow}</p>}<h1>{title}</h1></div>{action}</div>
}

export function ErrorNotice({ message }: { message: string }) {
  return <div className="error-banner" role="alert">{message}</div>
}

export function EmptyState({ children }: { children: ReactNode }) {
  return <div className="empty-state">{children}</div>
}

export function ListState({ loading, error, empty, item }: { loading: boolean; error: string; empty: string; item: string }) {
  if (loading) return <div className="loading" role="status">Loading {item}...</div>
  if (error) return <ErrorNotice message={error} />
  return <EmptyState>{empty}</EmptyState>
}

export function Metric({ label, value, change }: { label: string; value: ReactNode; change: string }) {
  return <section className="metric-card"><p>{label}</p><div><strong>{value}</strong><span>{change}</span></div></section>
}

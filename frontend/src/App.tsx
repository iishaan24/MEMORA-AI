import { useEffect, useRef, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import {
  BarChart3,
  Bot,
  ChevronRight,
  LayoutDashboard,
  LogOut,
  Menu,
  MessageSquareText,
  PackageSearch,
  Search,
  Settings,
  ShoppingBag,
  TicketCheck,
  Users,
  X,
} from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import axios from 'axios'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { EmptyState, ErrorNotice, ListState, Metric, PageHeading } from './components/ui'
import { useApiResource } from './hooks/useApiResource'
import { api, getApiErrorMessage } from './services/api'
import './App.css'

type User = { id: string; external_id: string; name: string; email: string; role: string }
type Page = 'dashboard' | 'chat' | 'customers' | 'memory' | 'tickets' | 'orders' | 'products' | 'analytics' | 'settings'
const customerPages: Page[] = ['chat', 'tickets', 'orders', 'products']

function App() {
  const navigate = useNavigate()
  const location = useLocation()
  const [user, setUser] = useState<User | null>(null)
  const [checkingSession, setCheckingSession] = useState(true)
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [searchText, setSearchText] = useState('')
  const [searchResults, setSearchResults] = useState<any[]>([])
  const [searchError, setSearchError] = useState('')
  const [toast, setToast] = useState<{text:string; kind:'success'|'error'} | null>(null)
  const [loggingOut, setLoggingOut] = useState(false)
  const route = location.pathname.slice(1) || 'dashboard'
  const page = (['dashboard', 'chat', 'customers', 'memory', 'tickets', 'orders', 'products', 'analytics', 'settings'].includes(route) ? route : 'dashboard') as Page

  useEffect(() => {
    // Remove tokens left by the previous browser build; authentication now uses an HttpOnly cookie.
    localStorage.removeItem('memora_token')
    const controller = new AbortController()
    api.get('/api/auth/me', {signal: controller.signal}).then(response => {
      if (!controller.signal.aborted) setUser(response.data)
    }).catch(() => {}).finally(() => {
      if (!controller.signal.aborted) setCheckingSession(false)
    })
    return () => controller.abort()
  }, [])

  useEffect(() => {
    const expired = () => {
      setUser(null)
      setToast({text:'Your session expired. Please sign in again.',kind:'error'})
    }
    window.addEventListener('memora:expired', expired)
    return () => window.removeEventListener('memora:expired', expired)
  }, [])

  useEffect(() => {
    if (user?.role === 'customer' && !customerPages.includes(page)) navigate('/chat', { replace: true })
  }, [page, navigate, user])

  useEffect(() => {
    if (!toast) return
    const timeout = window.setTimeout(() => setToast(null), 4500)
    return () => window.clearTimeout(timeout)
  }, [toast])

  useEffect(() => {
    if (!user || searchText.trim().length < 2) return
    const controller = new AbortController()
    const timer = window.setTimeout(() => {
      api.get('/api/search', { params: { q: searchText }, signal: controller.signal })
        .then(response => { setSearchResults(response.data); setSearchError('') })
        .catch((error: unknown) => {
          if (!controller.signal.aborted) { setSearchResults([]); setSearchError(getApiErrorMessage(error)) }
        })
    }, 250)
    return () => { window.clearTimeout(timer); controller.abort() }
  }, [searchText, user])

  const notify = (text: string, kind: 'success'|'error' = 'success') => setToast({text,kind})
  const toastElement = toast && <div className={`toast ${toast.kind}`} role={toast.kind === 'error' ? 'alert' : 'status'}>{toast.text}<button aria-label="Dismiss notification" onClick={() => setToast(null)}><X size={16}/></button></div>
  if (checkingSession) return <div className="session-loading" role="status"><span className="spinner"/>Loading workspace...</div>
  if (!user) {
    return <><AuthScreen onAuthenticated={(nextUser) => {
      setUser(nextUser)
      navigate(nextUser.role === 'customer' ? '/chat' : '/')
      notify('Signed in successfully.')
    }} />{toastElement}</>
  }

  const goToPage = (nextPage: Page) => navigate(nextPage === 'dashboard' ? '/' : `/${nextPage}`)

  const allNavigation = [
    { id: 'dashboard' as Page, label: 'Overview', icon: LayoutDashboard },
    { id: 'chat' as Page, label: 'Support chat', icon: MessageSquareText },
    { id: 'customers' as Page, label: 'Customers', icon: Users },
    { id: 'memory' as Page, label: 'Memory explorer', icon: Bot },
    { id: 'tickets' as Page, label: 'Tickets', icon: TicketCheck },
    { id: 'orders' as Page, label: 'Orders', icon: ShoppingBag },
    { id: 'products' as Page, label: 'Products', icon: PackageSearch },
    { id: 'analytics' as Page, label: 'Analytics', icon: BarChart3 },
  ]
  const navigation = user.role === 'customer'
    ? allNavigation.filter((item) => customerPages.includes(item.id))
    : allNavigation
  const visiblePage = user.role === 'customer' && !customerPages.includes(page) ? 'chat' : page

  const logout = async () => {
    if (loggingOut) return
    setLoggingOut(true)
    try {
      await api.post('/api/auth/logout')
      setUser(null); setSearchText(''); setSearchResults([]); setSearchError('')
      setSidebarOpen(false); navigate('/')
      notify('Signed out successfully.')
    } catch (error) { notify(getApiErrorMessage(error), 'error') }
    finally { setLoggingOut(false) }
  }

  return (
    <div className="app-shell">
      <aside className={`sidebar ${sidebarOpen ? 'open' : ''}`}>
        <div className="brand">
          <div className="brand-mark"><Bot size={20} /></div>
          <div><strong>MEMORA</strong><span>AI</span></div>
          <button className="icon-button sidebar-close" onClick={() => setSidebarOpen(false)} aria-label="Close navigation"><X size={18} /></button>
        </div>
        <nav id="primary-navigation" aria-label="Primary navigation">
          <p className="nav-label">Workspace</p>
          {navigation.map((item) => (
            <button key={item.id} className={visiblePage === item.id ? 'nav-item active' : 'nav-item'} aria-current={visiblePage === item.id ? 'page' : undefined} onClick={() => { goToPage(item.id); setSidebarOpen(false) }}>
              <item.icon size={18} /><span>{item.label}</span>
            </button>
          ))}
          {user.role !== 'customer' && <>
            <p className="nav-label">System</p>
            <button className={page === 'settings' ? 'nav-item active' : 'nav-item'} aria-current={page === 'settings' ? 'page' : undefined} onClick={() => { goToPage('settings'); setSidebarOpen(false) }}>
              <Settings size={18} /><span>Settings</span>
            </button>
          </>}
        </nav>
        <div className="sidebar-user">
          <div className="avatar">{user.name.split(' ').map((part) => part[0]).join('').slice(0, 2)}</div>
          <div className="user-meta"><strong>{user.name}</strong><span>{user.role.replace('_', ' ')}</span></div>
          <button className="icon-button" onClick={logout} disabled={loggingOut} title="Log out"><LogOut size={17} /></button>
        </div>
      </aside>
      {sidebarOpen && <button className="backdrop" type="button" aria-label="Close navigation" onClick={() => setSidebarOpen(false)} />}
      <main>
        <header className="topbar">
          <button className="icon-button menu-button" onClick={() => setSidebarOpen(true)} aria-label="Open navigation" aria-expanded={sidebarOpen} aria-controls="primary-navigation"><Menu size={20} /></button>
          <div className="search-box"><Search size={17} aria-hidden="true" /><input aria-label="Search customers, tickets, and orders" value={searchText} onChange={(event) => { setSearchText(event.target.value); setSearchResults([]); setSearchError('') }} maxLength={100} placeholder="Search customers, tickets, orders..." />
            {(searchResults.length > 0 || searchError) && <div className="search-results" role="status">{searchError ? <p>{searchError}</p> : searchResults.map((item) => <button key={`${item.page}-${item.id}`} onClick={() => { goToPage(item.page); setSearchText(''); setSearchResults([]) }}><strong>{item.label}</strong><span>{item.page} · {item.detail}</span></button>)}</div>}
          </div>
          <div className="top-avatar">{user.name[0]}</div>
        </header>
        <div className="content">
          {visiblePage === 'dashboard' && <Dashboard />}
          {visiblePage === 'chat' && <Chat user={user} notify={notify} />}
          {visiblePage === 'customers' && <Customers />}
          {visiblePage === 'memory' && <MemoryExplorer />}
          {visiblePage === 'tickets' && <Tickets />}
          {visiblePage === 'orders' && <Orders />}
          {visiblePage === 'products' && <Products />}
          {visiblePage === 'analytics' && <Analytics />}
          {visiblePage === 'settings' && <SettingsPage />}
        </div>
      </main>
      {toastElement}
    </div>
  )
}

function AuthScreen({ onAuthenticated }: { onAuthenticated: (user: User) => void }) {
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [name, setName] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const submit = async (event: React.FormEvent) => {
    event.preventDefault()
    if (loading) return
    if (mode === 'register' && !name.trim()) { setError('Please enter your full name.'); return }
    if (new TextEncoder().encode(password).length > 72) { setError('Password must be at most 72 bytes.'); return }
    setLoading(true)
    setError('')
    try {
      const path = mode === 'login' ? '/api/auth/login' : '/api/auth/register'
      const body = mode === 'login' ? { email, password } : { name: name.trim(), email: email.trim(), password }
      const response = await api.post(path, body)
      onAuthenticated(response.data.customer)
    } catch (err: unknown) {
      if (axios.isAxiosError(err) && !err.response) {
        setError('Cannot reach the API. Check that the backend is running and accessible from this address.')
      } else {
        const detail = axios.isAxiosError(err) ? err.response?.data?.detail : undefined
        setError(typeof detail === 'string' ? detail : 'Unable to authenticate')
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-brand"><div className="brand-mark"><Bot size={24} /></div><strong>MEMORA <span>AI</span></strong></div>
      <div className="auth-layout"><section className="auth-intro"><div className="brand-mark"><Bot size={30}/></div><h2>Support that remembers.</h2><p>MEMORA AI connects customer history, support tickets and order context for a fictional fashion brand.</p></section><div className="auth-card">
        <div className="auth-icon"><Bot size={28} /></div>
        <h1>{mode === 'login' ? 'Welcome back' : 'Create your account'}</h1>
        <p>{mode === 'login' ? 'Sign in to your StyleSphere workspace.' : 'Start using MEMORA AI.'}</p>
        {error && <div className="error-banner" role="alert">{error}</div>}
        <form onSubmit={submit}>
          {mode === 'register' && <label>Full name<input autoComplete="name" maxLength={80} value={name} onChange={(event) => setName(event.target.value)} required /></label>}
          <label>Email address<input type="email" maxLength={254} autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} required /></label>
          <label>Password<input type="password" autoComplete={mode === 'login' ? 'current-password' : 'new-password'} value={password} onChange={(event) => setPassword(event.target.value)} required minLength={8} maxLength={72} /></label>
          <button className="primary-button" disabled={loading}>{loading ? <><span className="spinner"/>Please wait...</> : mode === 'login' ? 'Sign in' : 'Create account'}</button>
        </form>
        <button className="text-button" type="button" onClick={() => { setError(''); setMode(mode === 'login' ? 'register' : 'login') }}>
          {mode === 'login' ? 'New here? Create an account' : 'Already registered? Sign in'}
        </button>
      </div></div>
    </div>
  )
}

function Dashboard() {
  const [today] = useState(() => new Date())
  const { data, loading, error, updatedAt } = useApiResource<any>('/api/admin/analytics', null, 15000)
  const sentiment = data?.sentiment ? Object.entries(data.sentiment).map(([name, value]) => ({ name, value })) : []
  const ticketVolume = data?.ticket_volume?.map((row: any) => ({n: new Date(`${row.date}T00:00:00`).toLocaleDateString(undefined, { weekday: 'short' }), v: row.count})) || []
  return <>
    <PageHeading eyebrow={today.toLocaleDateString(undefined, { weekday: 'long', month: 'long', day: 'numeric' })} title="Good morning, Admin" action={<span className="refresh-label">{updatedAt ? `Updated ${new Date(updatedAt).toLocaleTimeString([], {hour:'2-digit',minute:'2-digit',second:'2-digit'})} · Auto-refresh 15s` : 'Loading metrics…'}</span>} />
    {error && <ErrorNotice message={error} />}
    <div className="metric-grid">
      <Metric label="Total customers" value={data?.total_customers ?? '—'} change="All time" />
      <Metric label="Open tickets" value={data?.open_tickets ?? '—'} change="Current" />
      <Metric label="Resolved tickets" value={data?.resolved_tickets ?? '—'} change="All time" />
      <Metric label="Memory records" value={data?.memory_records ?? '—'} change="Stored" />
    </div>
    <div className="dashboard-grid">
      <section className="panel"><div className="panel-header"><div><h2>Support volume</h2><p>Tickets created over time</p></div><span className="range-label">Last 7 days</span></div>
        <div className="chart">{loading ? <div className="loading" role="status">Loading support volume...</div> : ticketVolume.length ? <ResponsiveContainer width="100%" height="100%"><LineChart data={ticketVolume}><CartesianGrid stroke="#edf0ed" vertical={false}/><XAxis dataKey="n" axisLine={false} tickLine={false}/><YAxis axisLine={false} tickLine={false}/><Tooltip/><Line type="monotone" dataKey="v" stroke="#109c48" strokeWidth={2}/></LineChart></ResponsiveContainer> : <EmptyState>No support volume to display yet.</EmptyState>}</div>
      </section>
      <section className="panel"><div className="panel-header"><div><h2>Customer sentiment</h2><p>Real-time classifications</p></div></div>
        <div className="chart">{loading ? <div className="loading" role="status">Loading sentiment...</div> : sentiment.length ? <ResponsiveContainer width="100%" height="100%"><BarChart data={sentiment}><CartesianGrid stroke="#edf0ed" vertical={false}/><XAxis dataKey="name" axisLine={false} tickLine={false}/><YAxis axisLine={false} tickLine={false}/><Tooltip/><Bar dataKey="value" fill="#109c48" radius={[4,4,0,0]}/></BarChart></ResponsiveContainer> : <EmptyState>No sentiment records to display yet.</EmptyState>}</div>
      </section>
    </div>
  </>
}

function Chat({ user, notify }: { user: User; notify: (message:string, kind?:'success'|'error') => void }) {
  const [messages, setMessages] = useState<{ sender: string; content: string }[]>([
    { sender: 'assistant', content: `Hello ${user.name.split(' ')[0]}! I’m MEMORA. How can I help you today?` },
  ])
  const [input, setInput] = useState('')
  const [conversationId, setConversationId] = useState<string | undefined>()
  const [memory, setMemory] = useState<any[]>([])
  const [memoryError, setMemoryError] = useState('')
  const [typing, setTyping] = useState(false)
  const [actions, setActions] = useState<any[]>([])
  const [actionError, setActionError] = useState('')
  const [historyLoading, setHistoryLoading] = useState(true)
  const [confirming, setConfirming] = useState<string | null>(null)
  const submitting = useRef(false)
  const retry = useRef<{text:string; key:string} | null>(null)
  useEffect(() => {
    let active = true
    Promise.all([api.get('/api/messages'), api.get('/api/actions')]).then(([history, pending]) => {
      if (!active) return
      setMessages(items => [...items.slice(0, 1), ...history.data.map((m: any) => ({sender: m.role === 'user' ? 'customer' : 'assistant', content: m.text}))])
      setActions(pending.data.filter((a: any) => a.status === 'awaiting_confirmation'))
    }).catch(() => { if (active) setActionError('Unable to load saved conversation.') }).finally(() => {if (active) setHistoryLoading(false)})
    return () => { active = false }
  }, [user.id])
  const confirmAction = async (id: string) => {
    if (confirming) return
    setConfirming(id)
    try {
      const result = await api.post(`/api/actions/${id}/confirm`)
      setActions(items => items.filter(a => a.id !== id))
      setMessages(items => [...items, {sender: 'assistant', content: 'Exchange requested. It is not yet completed.'}])
      setActionError(result.data.memory_error || '')
      notify('Exchange requested successfully.')
    } catch (error) { setActionError(getApiErrorMessage(error)); notify(getApiErrorMessage(error), 'error') }
    finally { setConfirming(null) }
  }

  const send = async (event: React.FormEvent) => {
    event.preventDefault()
    if (!input.trim() || input.trim().length > 2000 || submitting.current || historyLoading) return
    submitting.current = true
    const text = input.trim()
    const key = retry.current?.text === text ? retry.current.key : (globalThis.crypto?.randomUUID?.() || `msg-${Date.now()}-${Math.random().toString(36).slice(2)}`)
    const isRetry = retry.current?.text === text
    retry.current = {text,key}
    if (!isRetry) setMessages((items) => [...items, { sender: 'customer', content: text }])
    setInput('')
    setTyping(true)
    try {
      const response = await api.post('/api/chat', { message: text, conversation_id: conversationId }, { headers: {'Idempotency-Key':key} })
      retry.current = null
      setConversationId(response.data.conversation_id)
      setMemory(response.data.memory_retrieved || [])
      setMemoryError(response.data.memory_error || '')
      setMessages((items) => [...items, { sender: 'assistant', content: response.data.answer }])
      try {
        const pending = await api.get('/api/actions')
        setActions(pending.data.filter((a: any) => a.status === 'awaiting_confirmation'))
      } catch { notify('Unable to refresh pending actions.', 'error') }
    } catch (err: any) {
      setInput(text)
      notify(getApiErrorMessage(err) + ' You can retry the message.', 'error')
    } finally {
      submitting.current = false
      setTyping(false)
    }
  }

  return <>
    <PageHeading eyebrow="Customer support" title="Live conversation" />
    <div className="chat-layout">
      <section className="chat-panel">
        <div className="chat-header"><div className="status-dot" /><div><strong>MEMORA AI</strong><span>Customer support agent</span></div></div>
        <div className="messages" role="log" aria-live="polite" aria-label="Conversation messages">{historyLoading && <div className="loading" role="status"><span className="spinner"/>Loading conversation…</div>}{messages.map((message, index) => <div key={index} className={`message ${message.sender}`}>{message.sender === 'assistant'
          ? <div className="markdown"><ReactMarkdown remarkPlugins={[remarkGfm]}>{message.content}</ReactMarkdown></div>
          : <span>{message.content}</span>}</div>)}{typing && <div className="message assistant" role="status"><span className="typing">MEMORA is responding...</span></div>}</div>
        {actionError && <ErrorNotice message={actionError} />}
        {actions.map(a => <div className="pending-action" key={a.id}>Exchange order {a.order_id} to size {a.new_size} <button className="send-button" onClick={() => confirmAction(a.id)} disabled={!!confirming}>{confirming === a.id ? "Confirming..." : "Confirm exchange"}</button></div>)}
        <form className="chat-compose" onSubmit={send}><input aria-label="Message to customer support" value={input} onChange={(event) => setInput(event.target.value)} placeholder="Type a message..." maxLength={2000} disabled={historyLoading} /><button className="send-button" disabled={typing || historyLoading || !input.trim()}>Send</button></form>
      </section>
      <aside className="context-panel"><h3>Context retrieved</h3>{memoryError && <ErrorNotice message={memoryError} />}{memory.length ? memory.map((item, index) => <div className="memory-card" key={index}><span>{item.type}</span><p>{item.text}</p></div>) : <div className="empty-context"><Bot size={24}/><p>Relevant memories will appear here.</p></div>}</aside>
    </div>
  </>
}

function Customers() {
  const { data: rows, loading, error } = useApiResource<any[]>('/api/customers', [])
  return <>
    <PageHeading eyebrow="Customer directory" title="Customers" />
    <section className="table-panel">
      {loading || error || !rows.length ? <ListState loading={loading} error={error} empty="No customers found." item="customers" /> : <table><thead><tr><th>Customer</th><th>ID</th><th>Email</th><th>Memory bank</th><th>Status</th></tr></thead><tbody>{rows.map((row) => <tr key={row.id}><td><div className="table-person"><div className="avatar small">{row.name[0]}</div><strong>{row.name}</strong></div></td><td>{row.external_id}</td><td>{row.email}</td><td><code>{row.hindsight_bank_id || 'Not created'}</code></td><td><span className={`status-pill ${row.active ? 'resolved' : 'inactive'}`}>{row.active ? 'Active' : 'Inactive'}</span></td></tr>)}</tbody></table>}
    </section>
  </>
}

function MemoryExplorer() {
  const { data: customers, loading: customersLoading, error: customersError } = useApiResource<any[]>('/api/customers', [])
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const selected = customers.find(customer => customer.id === selectedId) || customers.find(customer => customer.external_id === 'CUST-1024') || customers[0]
  return <>
    <PageHeading eyebrow="Long-term memory" title="Customer memory explorer" />
    <div className="memory-layout">
      <aside className="customer-list"><h3>Customers</h3>{customersLoading || customersError || !customers.length ? <ListState loading={customersLoading} error={customersError} empty="No customers found." item="customers" /> : customers.map((customer) => <button key={customer.id} className={selected?.id === customer.id ? 'customer-row active' : 'customer-row'} aria-pressed={selected?.id === customer.id} onClick={() => setSelectedId(customer.id)}><div className="avatar small">{customer.name[0]}</div><div><strong>{customer.name}</strong><span>{customer.external_id}</span></div><ChevronRight size={16}/></button>)}</aside>
      {selected ? <MemoryDetails key={selected.id} selected={selected} /> : <section className="memory-main"><EmptyState>Select a customer.</EmptyState></section>}
    </div>
  </>
}

function MemoryDetails({selected}: {selected:any}) {
  const timelineResult = useApiResource<any[]>(`/api/customers/${selected.id}/timeline`, [])
  const memoryResult = useApiResource<any>(`/api/customers/${selected.id}/memory`, null)
  const timeline = timelineResult.data
  const memory = [...(memoryResult.data?.local_records || []), ...(memoryResult.data?.memories || []).map((content: string, index: number) => ({ id: 'cloud-' + index, category: 'Hindsight', content, source: 'Hindsight Cloud' }))]
  const detailsLoading = timelineResult.loading || memoryResult.loading
  const detailsError = timelineResult.error || memoryResult.error || memoryResult.data?.memory_error || ''
  return <section className="memory-main">
        {selected && <div className="profile-banner"><div className="avatar">{selected.name[0]}</div><div><h2>{selected.name}</h2><p>{selected.external_id} · {selected.email}</p></div><span className="status-pill pending">Bank mapped</span></div>}
        {detailsError && <ErrorNotice message={detailsError} />}
        {detailsLoading ? <div className="loading" role="status">Loading customer memory...</div> : <div className="memory-columns">
          <div><h3>Memory timeline</h3><div className="timeline">{timeline.length ? timeline.map((item, index) => <div className="timeline-item" key={index}><div className={`timeline-dot ${item.source === 'Hindsight' ? 'green' : ''}`} /><div><span>{new Date(item.date).toLocaleDateString()} · {item.source}</span><p>{item.text}</p></div></div>) : <EmptyState>No timeline events available.</EmptyState>}</div></div>
          <div><h3>Stored memories</h3>{memory.length ? memory.map((item) => <div className="memory-card" key={item.id}><span>{item.category}</span><p>{item.content}</p><small>{item.source}</small></div>) : <EmptyState>No memories found for this customer.</EmptyState>}</div>
        </div>}
  </section>
}

function Tickets() {
  const { data: rows, loading, error } = useApiResource<any[]>('/api/tickets', [])
  return <>
    <PageHeading eyebrow="Support operations" title="Tickets" />
    <section className="table-panel">{loading || error || !rows.length ? <ListState loading={loading} error={error} empty="No tickets found." item="tickets" /> : <table><thead><tr><th>Ticket</th><th>Subject</th><th>Category</th><th>Priority</th><th>Status</th><th>Updated</th></tr></thead><tbody>{rows.map((row) => <tr key={row.id}><td><strong>{row.external_id}</strong></td><td>{row.subject}</td><td>{row.issue_category}</td><td>{row.priority}</td><td><span className={`status-pill ${row.status === 'Resolved' ? 'resolved' : row.status === 'Escalated' ? 'escalated' : 'pending'}`}>{row.status}</span></td><td>{new Date(row.updated_at).toLocaleDateString()}</td></tr>)}</tbody></table>}</section>
  </>
}

function Orders() {
  const { data: rows, loading, error } = useApiResource<any[]>('/api/orders', [])
  return <>
    <PageHeading eyebrow="Commerce" title="Orders" />
    <section className="table-panel">{loading || error || !rows.length ? <ListState loading={loading} error={error} empty="No orders found." item="orders" /> : <table><thead><tr><th>Order</th><th>Customer</th><th>Size</th><th>Color</th><th>Payment</th><th>Shipping</th><th>Total</th></tr></thead><tbody>{rows.map((row) => <tr key={row.id}><td><strong>{row.external_id}</strong></td><td>{row.customer_id.slice(0, 8)}</td><td>{row.selected_size}</td><td>{row.selected_color}</td><td><span className="status-pill resolved">{row.payment_status}</span></td><td>{row.shipping_status}</td><td>${Number(row.order_total || 0).toFixed(2)}</td></tr>)}</tbody></table>}</section>
  </>
}

function Products() {
  const { data: rows, loading, error } = useApiResource<any[]>('/api/products', [])
  return <>
    <PageHeading eyebrow="StyleSphere catalog" title="Products" />
    {loading || error || !rows.length ? <ListState loading={loading} error={error} empty="No products found." item="products" /> : <div className="product-grid">{rows.map((product) => <article className="product-card" key={product.id}><div className="product-image">{product.image_url ? <img src={product.image_url} alt={product.name} loading="lazy" /> : <span>No image available</span>}</div><div><span className="product-category">{product.category}</span><h3>{product.name}</h3><p>${product.price.toFixed(2)} · {product.inventory_quantity} in stock</p></div></article>)}</div>}
  </>
}

function Analytics() {
  const { data: rows, loading, error } = useApiResource<any[]>('/api/admin/sentiment', [])
  const chartData = rows.slice(0, 12).map((row, index) => ({ name: `#${index + 1}`, value: row.urgency === 'high' ? 3 : row.urgency === 'elevated' ? 2 : 1 }))
  return <>
    <PageHeading eyebrow="Intelligence" title="Analytics" />
    {error && <ErrorNotice message={error} />}
    <div className="dashboard-grid">
      <section className="panel"><div className="panel-header"><div><h2>Sentiment trend</h2><p>Recent observations</p></div></div><div className="chart">{loading ? <div className="loading" role="status">Loading sentiment...</div> : chartData.length ? <ResponsiveContainer width="100%" height="100%"><LineChart data={chartData}><CartesianGrid stroke="#edf0ed" vertical={false}/><XAxis dataKey="name" axisLine={false} tickLine={false}/><YAxis domain={[1,3]} ticks={[1,2,3]} tickFormatter={(v) => (v === 1 ? "Standard" : v === 2 ? "Elevated" : "High")} axisLine={false} tickLine={false}/><Tooltip/><Line dot={{r:5, fill:"#109c48"}} type="monotone" dataKey="value" stroke="#109c48" strokeWidth={2}/></LineChart></ResponsiveContainer> : <EmptyState>No sentiment observations yet.</EmptyState>}</div></section>
      <section className="panel"><div className="panel-header"><h2>Recent sentiment records</h2></div><div className="record-list">{loading ? <div className="loading" role="status">Loading records...</div> : rows.length ? rows.slice(0, 8).map((row, index) => <div className="record-row" key={index}><span className={`status-dot ${row.sentiment === 'Frustrated' || row.sentiment === 'Angry' ? 'red' : ''}`} /><div className="sentiment-detail"><span className={row.sentiment === "Frustrated" || row.sentiment === "Angry" ? "sentiment-badge negative" : "sentiment-badge"}>{row.sentiment}</span><p>Intent</p><strong>{row.intent}</strong><p>Urgency</p><strong>{row.urgency.charAt(0).toUpperCase()+row.urgency.slice(1)}</strong></div></div>) : <EmptyState>No sentiment records yet.</EmptyState>}</div></section>
    </div>
  </>
}

function SettingsPage() {
  return <>
    <PageHeading eyebrow="Workspace" title="Settings" />
    <section className="settings-panel"><h2>MEMORA AI configuration</h2><div className="setting-row"><div><strong>Groq model</strong><p>Configured through GROQ_MODEL</p></div><code>openai/gpt-oss-120b</code></div><div className="setting-row"><div><strong>Hindsight Cloud</strong><p>Customer memory bank integration</p></div><span className="status-pill pending">Credential dependent</span></div><div className="setting-row"><div><strong>Database</strong><p>PostgreSQL in production, SQLite for local setup</p></div><code>DATABASE_URL</code></div></section>
  </>
}

export default App

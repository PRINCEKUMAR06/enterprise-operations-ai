import { FormEvent, useCallback, useEffect, useState } from 'react';
import { api, Proposal, User, WorkItem } from './api';

type Session = { token: string; user: User };

export default function App() {
  const [session, setSession] = useState<Session | null>(() => {
    const raw = sessionStorage.getItem('forgeops-session');
    if (!raw) return null;
    try {
      const parsed = JSON.parse(raw) as Session;
      return parsed && typeof parsed.token === 'string' && parsed.user ? parsed : null;
    } catch {
      sessionStorage.removeItem('forgeops-session');
      return null;
    }
  });
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [items, setItems] = useState<WorkItem[]>([]);
  const [proposals, setProposals] = useState<Proposal[]>([]);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [severity, setSeverity] = useState('medium');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const refresh = useCallback(async (token: string) => {
    const [nextItems, nextProposals] = await Promise.all([api.items(token), api.proposals(token)]);
    setItems(nextItems);
    setProposals(nextProposals);
  }, []);

  useEffect(() => {
    if (session) refresh(session.token).catch((e: Error) => setError(e.message));
  }, [session, refresh]);

  async function signIn(event: FormEvent) {
    event.preventDefault(); setBusy(true); setError('');
    try {
      const result = await api.login(email, password);
      const next = { token: result.access_token, user: result.user };
      sessionStorage.setItem('forgeops-session', JSON.stringify(next));
      setSession(next); setPassword('');
    } catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }

  async function createItem(event: FormEvent) {
    event.preventDefault(); if (!session) return;
    setBusy(true); setError('');
    try {
      await api.createItem(session.token, { title, description, severity });
      setTitle(''); setDescription(''); setSeverity('medium');
      await refresh(session.token);
    } catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }

  async function propose(itemId: number) {
    if (!session) return;
    setBusy(true); setError('');
    try { await api.propose(session.token, itemId); await refresh(session.token); }
    catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }

  async function decide(id: number, decision: 'approved' | 'rejected') {
    if (!session) return;
    setBusy(true); setError('');
    try { await api.decide(session.token, id, decision); await refresh(session.token); }
    catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }

  function signOut() { sessionStorage.removeItem('forgeops-session'); setSession(null); setItems([]); setProposals([]); }

  if (!session) return <main className="login-shell"><section className="login-card"><div className="eyebrow">ENGINEERING TECHNOLOGY</div><h1>ForgeOps</h1><p className="muted">An operations workspace with human-reviewed AI triage.</p><form onSubmit={signIn} className="stack"><label>Email<input type="email" autoComplete="username" value={email} onChange={e => setEmail(e.target.value)} required /></label><label>Password<input type="password" autoComplete="current-password" value={password} onChange={e => setPassword(e.target.value)} required /></label><button disabled={busy}>{busy ? 'Signing in…' : 'Sign in'}</button></form>{error && <p role="alert" className="error">{error}</p>}<p className="small muted">Create an administrator with the backend CLI before first sign-in.</p></section></main>;

  return <main className="app-shell"><header className="topbar"><div><div className="eyebrow">ENTERPRISE TECHNOLOGY SERVICES</div><h1>ForgeOps <span>Workspace</span></h1></div><div className="account"><span>{session.user.email} · {session.user.role}</span><button className="secondary" onClick={signOut}>Sign out</button></div></header>
    {error && <p role="alert" className="error banner">{error}</p>}
    <section className="metrics-grid"><article className="metric"><span>Open work items</span><strong>{items.filter(i => i.status === 'open').length}</strong></article><article className="metric"><span>AI proposals</span><strong>{proposals.length}</strong></article><article className="metric"><span>Awaiting review</span><strong>{proposals.filter(p => p.status === 'pending').length}</strong></article></section>
    <div className="content-grid"><section className="panel"><div className="section-heading"><div><div className="eyebrow">OPERATIONS</div><h2>Work items</h2></div></div>
      {(session.user.role === 'admin' || session.user.role === 'engineer') && <form onSubmit={createItem} className="create-form"><label>Title<input value={title} onChange={e => setTitle(e.target.value)} minLength={4} maxLength={160} required /></label><label>Description<textarea value={description} onChange={e => setDescription(e.target.value)} minLength={8} maxLength={4000} rows={3} required /></label><label>Severity<select value={severity} onChange={e => setSeverity(e.target.value)}><option value="low">Low</option><option value="medium">Medium</option><option value="high">High</option><option value="critical">Critical</option></select></label><button disabled={busy}>Create work item</button></form>}
      <div className="item-list">{items.map(item => <article className="item" key={item.id}><div className="item-head"><strong>#{item.id} · {item.title}</strong><span className={`severity ${item.severity}`}>{item.severity}</span></div><p>{item.description}</p><div className="item-footer"><span>{item.status} · {new Date(item.created_at).toLocaleString()}</span>{(session.user.role === 'admin' || session.user.role === 'engineer') && <button className="secondary" disabled={busy} onClick={() => propose(item.id)}>Draft AI triage</button>}</div></article>)}{items.length === 0 && <p className="muted">No work items yet.</p>}</div>
    </section>
    <section className="panel"><div className="section-heading"><div><div className="eyebrow">HUMAN IN THE LOOP</div><h2>AI proposals</h2></div></div><div className="proposal-list">{proposals.map(p => <article className="proposal" key={p.id}><div className="item-head"><strong>{p.summary}</strong><span className={`status ${p.status}`}>{p.status}</span></div><p>{p.rationale}</p><div className="suggestion"><span>Suggested next step</span><strong>{p.suggested_action}</strong></div>{p.status === 'pending' && session.user.role === 'admin' && <div className="actions"><button disabled={busy} onClick={() => decide(p.id, 'approved')}>Approve</button><button className="danger" disabled={busy} onClick={() => decide(p.id, 'rejected')}>Reject</button></div>}</article>)}{proposals.length === 0 && <p className="muted">No proposals have been drafted.</p>}</div></section></div>
    <footer>AI suggestions are advisory. Approval records a decision only; this prototype does not execute infrastructure changes.</footer>
  </main>;
}

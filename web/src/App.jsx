import React, { lazy, Suspense, useEffect, useState } from 'react';
import {
  Activity,
  BrainCircuit,
  CheckCircle2,
  Coins,
  Database,
  Leaf,
  ListOrdered,
  MapPin,
  Navigation,
  PlusCircle,
  RefreshCw,
  Route,
  ShieldCheck,
  Sparkles,
  Truck,
  XCircle,
} from 'lucide-react';
import { checkHealth } from './services/api';
import authService from './services/authService';
import ReportWaste from './pages/resident/ReportWaste';
import MyReports from './pages/resident/MyReports';
import Rewards from './pages/resident/Rewards';
import NotificationBell from './components/notifications/NotificationBell';
import { Button } from './components/ui/Button';
import { Card, CardContent } from './components/ui/Card';
import { Input } from './components/ui/Input';
import { Modal } from './components/ui/Modal';
import ThemeToggle from './components/ui/ThemeToggle';

const AdminLayout = lazy(() => import('./layouts/AdminLayout'));
const WorkerPortal = lazy(() => import('./pages/worker/WorkerPortal'));
const RecyclerPortal = lazy(() => import('./pages/recycler/RecyclerPortal'));

const features = [
  {
    icon: BrainCircuit,
    title: 'AI waste classification',
    description: 'Capture waste evidence and receive an explainable category assessment for faster municipal triage.',
  },
  {
    icon: Route,
    title: 'Optimized collection routes',
    description: 'Coordinate stops, capacity, and travel time with an efficient route plan for field teams.',
  },
  {
    icon: Navigation,
    title: 'Live fleet visibility',
    description: 'Monitor assigned vehicles and location updates from a calm, real-time operations view.',
  },
  {
    icon: Coins,
    title: 'Transparent rewards',
    description: 'Track verified collections and EcoPoints through a clear resident rewards ledger.',
  },
];

const steps = [
  { number: '01', title: 'Report', description: 'Add a photo, category, and location for waste that needs attention.' },
  { number: '02', title: 'Verify', description: 'Municipal teams review reports and dispatch the right collection resources.' },
  { number: '03', title: 'Resolve', description: 'Workers confirm collection and residents can track progress and rewards.' },
];

export default function App() {
  const [theme, setTheme] = useState(() => localStorage.getItem('ecotrace_theme') === 'dark' ? 'dark' : 'light');
  const [activeTab, setActiveTab] = useState('report');
  const [healthData, setHealthData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [currentUser, setCurrentUser] = useState(authService.getStoredUser());
  const [authLoading, setAuthLoading] = useState(false);
  const [authMode, setAuthMode] = useState(null);
  const [authError, setAuthError] = useState('');
  const [authMessage, setAuthMessage] = useState('');
  const [authForm, setAuthForm] = useState({ full_name: '', email: '', password: '', phone: '' });

  useEffect(() => {
    document.documentElement.classList.toggle('dark', theme === 'dark');
    localStorage.setItem('ecotrace_theme', theme);
  }, [theme]);

  useEffect(() => {
    if (authService.isAuthenticated()) {
      authService.getCurrentUser()
        .then((user) => setCurrentUser(user))
        .catch(() => {
          authService.logout();
          setCurrentUser(null);
        });
    }
  }, []);

  const fetchHealth = async () => {
    setLoading(true);
    setError(null);
    try {
      setHealthData(await checkHealth());
    } catch (err) {
      setError(err.message || 'Failed to connect to backend server');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHealth();
  }, []);

  const switchAccount = async (email) => {
    const password = window.prompt(`Enter the password for ${email}`);
    if (!password) return;
    setAuthLoading(true);
    try {
      const data = await authService.login(email, password);
      setCurrentUser(data.user);
    } catch (err) {
      alert('Login failed: ' + (err.response?.data?.message || err.message));
    } finally {
      setAuthLoading(false);
    }
  };

  const openAuth = (mode) => {
    setAuthMode(mode);
    setAuthError('');
    setAuthMessage('');
    setAuthForm({ full_name: '', email: '', password: '', phone: '' });
  };

  const submitAuth = async (event) => {
    event.preventDefault();
    setAuthLoading(true);
    setAuthError('');
    setAuthMessage('');
    try {
      if (authMode === 'register') {
        await authService.register(
          authForm.full_name,
          authForm.email,
          authForm.password,
          authForm.phone,
        );
        setAuthMode('login');
        setAuthMessage('Account created. Sign in with your new credentials.');
      } else {
        const data = await authService.login(authForm.email, authForm.password);
        setCurrentUser(data.user);
        setAuthMode(null);
      }
    } catch (err) {
      setAuthError(err.response?.data?.message || err.message || 'Authentication failed.');
    } finally {
      setAuthLoading(false);
    }
  };

  if (currentUser?.role === 'admin') {
    return (
      <Suspense fallback={<div className="min-h-screen bg-neutral-50 p-8 text-center text-sm text-neutral-500 dark:bg-neutral-950">Loading municipal console…</div>}>
        <AdminLayout
          user={currentUser}
          theme={theme}
          onToggleTheme={() => setTheme((current) => current === 'dark' ? 'light' : 'dark')}
          onLogout={() => {
            setCurrentUser(null);
            setActiveTab('report');
          }}
          onSwitchRole={switchAccount}
        />
      </Suspense>
    );
  }

  if (currentUser?.role === 'worker') {
    return (
      <Suspense fallback={<div className="min-h-screen bg-neutral-950 p-8 text-center text-sm text-neutral-400">Loading field worker console…</div>}>
        <WorkerPortal
          user={currentUser}
          theme={theme}
          onToggleTheme={() => setTheme((current) => current === 'dark' ? 'light' : 'dark')}
        />
      </Suspense>
    );
  }

  if (currentUser?.role === 'recycler') {
    return (
      <Suspense fallback={<div className="min-h-screen bg-neutral-950 p-8 text-center text-sm text-neutral-400">Loading recycling hub console…</div>}>
        <RecyclerPortal
          user={currentUser}
          theme={theme}
          onToggleTheme={() => setTheme((current) => current === 'dark' ? 'light' : 'dark')}
        />
      </Suspense>
    );
  }

  const residentNavigation = [
    { id: 'report', label: 'Report waste', icon: PlusCircle },
    { id: 'my-reports', label: 'My reports', icon: ListOrdered },
    { id: 'rewards', label: 'Rewards', icon: Coins },
    { id: 'system', label: 'System health', icon: Activity },
  ];

  return (
    <div className="min-h-screen bg-slate-100 text-slate-700 dark:bg-neutral-950 dark:text-neutral-200">
      <header className="sticky top-0 z-40 border-b border-stone-200/90 bg-[#fbfcf8]/95 backdrop-blur-xl dark:border-neutral-800 dark:bg-neutral-950/95">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
          <button type="button" onClick={() => setActiveTab('report')} className="flex items-center gap-3 text-left" aria-label="EcoTrace home">
            <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#12302e] text-[#f6c85f] shadow-[0_8px_24px_-12px_rgba(18,48,46,0.8)]">
              <Leaf className="h-5 w-5" />
            </span>
            <span>
              <span className="block text-lg font-bold tracking-tight text-[#173b37] dark:text-neutral-100">EcoTrace</span>
              <span className="block text-[9px] font-bold uppercase tracking-[0.18em] text-stone-400">Civic operations</span>
            </span>
          </button>

          {currentUser ? (
            <div className="flex items-center gap-2">
              <ThemeToggle theme={theme} onToggle={() => setTheme((current) => current === 'dark' ? 'light' : 'dark')} />
              <NotificationBell darkMode={theme === 'dark'} />
              <div className="hidden text-right sm:block">
                <p className="text-xs font-semibold text-neutral-900 dark:text-neutral-100">{currentUser.full_name}</p>
                <p className="text-[10px] capitalize text-neutral-500">{currentUser.role}</p>
              </div>
              <Button variant="outline" size="sm" onClick={() => {
                authService.logout();
                setCurrentUser(null);
              }}>Sign out</Button>
            </div>
          ) : (
            <div className="flex items-center gap-2">
              <ThemeToggle theme={theme} onToggle={() => setTheme((current) => current === 'dark' ? 'light' : 'dark')} />
              <Button variant="ghost" size="sm" onClick={() => openAuth('login')}>Login</Button>
              <Button size="sm" onClick={() => openAuth('register')}>Register</Button>
            </div>
          )}
        </div>
      </header>

      {!currentUser ? (
        <main className="public-landing">
          <section className="relative isolate overflow-hidden bg-[#0b2421] text-white">
            <div className="absolute inset-0 opacity-40 [background-image:linear-gradient(rgba(255,255,255,.035)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,.035)_1px,transparent_1px)] [background-size:48px_48px]" />
            <div className="absolute -right-24 top-[-18rem] h-[38rem] w-[38rem] rounded-full border border-teal-300/10 bg-teal-400/[0.06] blur-[1px]" />
            <div className="absolute right-[18%] bottom-[-20rem] h-[34rem] w-[34rem] rounded-full bg-amber-300/[0.07] blur-3xl" />

            <div className="relative mx-auto grid max-w-7xl items-center gap-12 px-4 py-16 sm:px-6 lg:min-h-[620px] lg:grid-cols-[1.08fr_.92fr] lg:px-8 lg:py-20">
              <div className="max-w-3xl">
                <div className="inline-flex items-center gap-2 border-l-2 border-[#f6c85f] pl-3 text-[11px] font-bold uppercase tracking-[0.22em] text-teal-200">
                  Mumbai waste intelligence network
                </div>
                <h1 className="mt-7 max-w-3xl text-[2.85rem] font-semibold leading-[1.02] tracking-[-0.055em] text-[#f7f8f3] sm:text-6xl lg:text-[4.6rem]">
                  Waste stays visible.
                  <span className="mt-1 block text-[#f6c85f]">Cities move faster.</span>
                </h1>
                <p className="mt-7 max-w-xl text-base leading-7 text-[#bed0cb] sm:text-lg">
                  Report, route, and resolve waste operations from one intelligent civic workspace built for every stakeholder.
                </p>
                <div className="mt-9 flex flex-wrap gap-3">
                  <button type="button" onClick={() => openAuth('register')} className="inline-flex h-12 items-center gap-2 rounded-full bg-[#f6c85f] px-6 text-sm font-bold text-[#173b37] shadow-[0_16px_40px_-16px_rgba(246,200,95,.75)] transition hover:-translate-y-0.5 hover:bg-[#ffd978]">
                    <PlusCircle className="h-4 w-4" />
                    Report waste
                  </button>
                  <button type="button" onClick={() => openAuth('login')} className="inline-flex h-12 items-center gap-2 rounded-full border border-white/15 bg-white/[0.06] px-6 text-sm font-bold text-white transition hover:border-white/30 hover:bg-white/[0.10]">
                    Open operations
                    <Navigation className="h-4 w-4" />
                  </button>
                </div>
                <div className="mt-10 flex flex-wrap items-center gap-x-8 gap-y-3 border-t border-white/10 pt-5">
                  {[
                    ['24/7', 'Live operations'],
                    ['4', 'Connected roles'],
                    ['1', 'Shared record'],
                  ].map(([value, label]) => (
                    <div key={label} className="flex items-baseline gap-2">
                      <span className="text-xl font-semibold text-white">{value}</span>
                      <span className="text-[11px] text-[#93aaa4]">{label}</span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="relative mx-auto w-full max-w-[510px] lg:mx-0 lg:ml-auto">
                <div className="absolute -left-5 top-16 z-10 rounded-2xl border border-white/10 bg-[#f7f8f3] px-4 py-3 text-[#173b37] shadow-2xl">
                  <div className="flex items-center gap-3">
                    <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#e8efe7]"><CheckCircle2 className="h-4 w-4 text-[#0d9488]" /></span>
                    <div>
                      <p className="text-[9px] font-bold uppercase tracking-wider text-stone-400">Collection</p>
                      <p className="text-xs font-bold">Task resolved</p>
                    </div>
                  </div>
                </div>

                <div className="overflow-hidden rounded-[28px] border border-white/10 bg-[#102d29]/90 shadow-[0_35px_80px_-35px_rgba(0,0,0,.8)] backdrop-blur-xl">
                  <div className="flex items-center justify-between border-b border-white/10 px-5 py-4">
                    <div>
                      <p className="text-[9px] font-bold uppercase tracking-[0.18em] text-teal-300">Live field view</p>
                      <p className="mt-1 text-sm font-semibold">Mumbai Collection Zone</p>
                    </div>
                    <div className="flex items-center gap-2 rounded-full bg-white/[0.07] px-3 py-1.5 text-[10px] font-semibold text-[#cfe0da]">
                      <span className="h-1.5 w-1.5 rounded-full bg-[#f6c85f] shadow-[0_0_10px_#f6c85f]" />
                      12 active
                    </div>
                  </div>

                  <div className="relative h-[330px] overflow-hidden bg-[#dfe8df]">
                    <div className="absolute inset-0 opacity-70 [background-image:linear-gradient(32deg,transparent_47%,rgba(42,82,72,.13)_48%,rgba(42,82,72,.13)_52%,transparent_53%),linear-gradient(-28deg,transparent_47%,rgba(42,82,72,.10)_48%,rgba(42,82,72,.10)_52%,transparent_53%)] [background-size:90px_70px,110px_85px]" />
                    <svg className="absolute inset-0 h-full w-full" viewBox="0 0 510 330" fill="none" aria-hidden="true">
                      <path d="M-20 255 C90 220 130 180 220 195 C320 212 360 110 530 72" stroke="#0d9488" strokeWidth="7" strokeLinecap="round" />
                      <path d="M-20 255 C90 220 130 180 220 195 C320 212 360 110 530 72" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeDasharray="7 10" />
                      <path d="M75 330 C110 235 170 145 260 85 C325 42 395 34 450 -10" stroke="#94b9aa" strokeWidth="3" strokeLinecap="round" strokeDasharray="5 9" />
                    </svg>
                    {[
                      ['left-[14%] top-[72%]', '#0d9488', '1'],
                      ['left-[43%] top-[55%]', '#f59e0b', '2'],
                      ['left-[70%] top-[27%]', '#d97706', '3'],
                      ['left-[82%] top-[17%]', '#173b37', 'HQ'],
                    ].map(([position, color, label]) => (
                      <div key={label} className={`absolute ${position}`}>
                        <span className="flex h-9 min-w-9 items-center justify-center rounded-full border-[3px] border-white px-2 text-[9px] font-black text-white shadow-lg" style={{ backgroundColor: color }}>{label}</span>
                      </div>
                    ))}
                    <div className="absolute bottom-4 left-4 right-4 flex items-center justify-between rounded-2xl border border-white/70 bg-white/90 px-4 py-3 text-[#173b37] shadow-xl backdrop-blur">
                      <div>
                        <p className="text-[9px] font-bold uppercase tracking-wider text-stone-400">Current route</p>
                        <p className="mt-0.5 text-xs font-bold">Santacruz · 8 stops remaining</p>
                      </div>
                      <div className="text-right">
                        <p className="text-lg font-bold text-[#0d9488]">42%</p>
                        <p className="text-[9px] text-stone-400">capacity</p>
                      </div>
                    </div>
                  </div>
                </div>

                <div className="absolute -bottom-5 right-5 z-10 rounded-2xl border border-white/10 bg-[#173b37] px-4 py-3 text-white shadow-2xl">
                  <p className="text-[9px] font-bold uppercase tracking-wider text-teal-300">Verified today</p>
                  <p className="mt-1 text-xl font-semibold">1,284 <span className="text-xs font-normal text-[#bed0cb]">collections</span></p>
                </div>
              </div>
            </div>
          </section>

          <section className="bg-[#fbfcf8] px-4 py-20 dark:bg-neutral-950 sm:px-6 lg:px-8">
            <div className="mx-auto max-w-7xl">
              <div className="grid items-end gap-6 md:grid-cols-[1fr_420px]">
                <div>
                  <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-[#0d9488]">Built for the full waste lifecycle</p>
                  <h2 className="mt-3 max-w-xl text-4xl font-semibold tracking-[-0.04em] text-[#173b37] dark:text-neutral-100">Every role.<br />One clear operating picture.</h2>
                </div>
                <p className="pb-1 text-sm leading-7 text-stone-500 dark:text-neutral-400">Replace disconnected calls and spreadsheets with one evidence-backed flow from report to verified outcome.</p>
              </div>
              <div className="mt-12 grid overflow-hidden rounded-[24px] border border-stone-200 bg-white dark:border-neutral-800 dark:bg-neutral-900 sm:grid-cols-2 lg:grid-cols-4">
                {features.map(({ icon: Icon, title, description }, index) => (
                  <article key={title} className={`relative p-6 lg:p-7 ${index > 0 ? 'border-t border-stone-200 dark:border-neutral-800 sm:border-l sm:border-t-0' : ''} ${index === 2 ? 'sm:border-l-0 sm:border-t lg:border-l lg:border-t-0' : ''}`}>
                    <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[#edf3ea] text-[#0f766e] dark:bg-neutral-800 dark:text-primary-300">
                      <Icon className="h-5 w-5" />
                    </div>
                    <p className="mt-8 text-[10px] font-bold uppercase tracking-[0.16em] text-stone-400">0{index + 1}</p>
                    <h3 className="mt-2 text-base font-bold text-[#173b37] dark:text-neutral-100">{title}</h3>
                    <p className="mt-3 text-xs leading-5 text-stone-500 dark:text-neutral-400">{description}</p>
                  </article>
                ))}
              </div>
            </div>
          </section>

          <section className="border-y border-stone-200 bg-[#eef2e9] dark:border-neutral-800 dark:bg-neutral-900/60">
            <div className="mx-auto max-w-7xl px-4 py-20 sm:px-6 lg:px-8">
              <div className="flex flex-col justify-between gap-4 md:flex-row md:items-end">
                <div>
                  <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-[#0d9488]">How it works</p>
                  <h2 className="mt-3 text-4xl font-semibold tracking-[-0.04em] text-[#173b37] dark:text-neutral-100">From report to resolution.</h2>
                </div>
                <button type="button" onClick={() => openAuth('login')} className="text-sm font-bold text-[#0f766e] hover:text-[#173b37] dark:text-primary-300 dark:hover:text-white">Explore the workspace →</button>
              </div>
              <div className="mt-12 grid gap-px overflow-hidden rounded-[24px] border border-stone-200 bg-stone-200 dark:border-neutral-800 dark:bg-neutral-800 md:grid-cols-3">
                {steps.map((step, index) => (
                  <div key={step.number} className="relative min-h-56 bg-white p-7 dark:bg-neutral-900">
                    <span className="flex h-9 w-9 items-center justify-center rounded-full border border-[#b8cbbf] text-xs font-bold text-[#0f766e] dark:border-neutral-600 dark:text-primary-300">{step.number}</span>
                    <h3 className="mt-10 text-xl font-bold text-[#173b37] dark:text-neutral-100">{step.title}</h3>
                    <p className="mt-3 max-w-xs text-sm leading-6 text-stone-500 dark:text-neutral-400">{step.description}</p>
                    {index < steps.length - 1 && <div className="absolute right-0 top-1/2 hidden h-px w-6 translate-x-1/2 bg-[#cbd5c7] dark:bg-neutral-700 md:block" />}
                  </div>
                ))}
              </div>
            </div>
          </section>
        </main>
      ) : (
        <main className="resident-workspace mx-auto w-full max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
          <nav className="mb-6 flex overflow-x-auto rounded-xl border border-neutral-200 bg-white p-1 dark:border-neutral-800 dark:bg-neutral-900" aria-label="Resident sections">
            {residentNavigation.map(({ id, label, icon: Icon }) => (
              <button
                key={id}
                type="button"
                onClick={() => setActiveTab(id)}
                className={`flex min-w-max items-center gap-2 rounded-lg px-3 py-2 text-xs font-semibold transition ${activeTab === id ? 'bg-primary-600 text-white' : 'text-neutral-600 hover:bg-neutral-100 dark:text-neutral-300 dark:hover:bg-neutral-800'}`}
              >
                <Icon className="h-4 w-4" />
                {label}
              </button>
            ))}
          </nav>

          {activeTab === 'report' && <ReportWaste onViewReports={() => setActiveTab('my-reports')} />}
          {activeTab === 'my-reports' && <MyReports onNewReportClick={() => setActiveTab('report')} />}
          {activeTab === 'rewards' && <Rewards />}
          {activeTab === 'system' && (
            <Card>
              <CardContent>
                <div className="flex items-center justify-between gap-4 border-b border-neutral-100 pb-4 dark:border-neutral-800">
                  <div className="flex items-center gap-2">
                    <Database className="h-5 w-5 text-primary-600" />
                    <h2 className="font-semibold text-neutral-900 dark:text-neutral-100">System health</h2>
                  </div>
                  <Button variant="outline" size="sm" onClick={fetchHealth} loading={loading}>Check API</Button>
                </div>
                {loading ? (
                  <p className="py-8 text-center text-xs text-neutral-500">Connecting to API diagnostics...</p>
                ) : error ? (
                  <p className="mt-4 flex items-center gap-2 rounded-lg bg-danger-50 p-4 text-xs text-danger-700 dark:bg-danger-500/10 dark:text-danger-500"><XCircle className="h-4 w-4" />{error}</p>
                ) : (
                  <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                    <div className="rounded-lg bg-neutral-50 p-4 dark:bg-neutral-950"><p className="text-[10px] uppercase text-neutral-400">REST API</p><p className="mt-1 text-sm font-semibold text-primary-700 dark:text-primary-300">{healthData?.message || healthData?.error}</p></div>
                    <div className="rounded-lg bg-neutral-50 p-4 dark:bg-neutral-950"><p className="text-[10px] uppercase text-neutral-400">Database</p><p className="mt-1 text-sm font-semibold">{healthData?.database?.status}</p></div>
                    <div className="rounded-lg bg-neutral-50 p-4 dark:bg-neutral-950"><p className="text-[10px] uppercase text-neutral-400">Features</p><p className="mt-1 text-sm font-semibold">Waste reporting & AI</p></div>
                    <div className="rounded-lg bg-neutral-50 p-4 dark:bg-neutral-950"><p className="text-[10px] uppercase text-neutral-400">System time</p><p className="mt-1 text-sm font-semibold">{healthData?.timestamp ? new Date(healthData.timestamp).toLocaleString() : 'N/A'}</p></div>
                  </div>
                )}
              </CardContent>
            </Card>
          )}
        </main>
      )}

      <footer className="border-t border-slate-300/80 bg-slate-100 py-5 text-center text-xs text-slate-500 dark:border-neutral-800 dark:bg-neutral-950 dark:text-neutral-400">
        EcoTrace · Civic waste management infrastructure
      </footer>

      <Modal
        open={Boolean(authMode)}
        onClose={() => setAuthMode(null)}
        title={authMode === 'register' ? 'Create a resident account' : 'Sign in to EcoTrace'}
        description={authMode === 'register' ? 'Use your details to start reporting and tracking waste collections.' : 'Access your reports, notifications, and rewards.'}
        footer={<p className="text-xs text-neutral-500">Your credentials are sent directly to the EcoTrace backend.</p>}
      >
        <form onSubmit={submitAuth} className="space-y-4">
          {authError && <p role="alert" className="rounded-lg bg-danger-50 p-3 text-xs text-danger-700 dark:bg-danger-500/10 dark:text-danger-500">{authError}</p>}
          {authMessage && <p role="status" className="rounded-lg bg-success-50 p-3 text-xs text-success-700 dark:bg-success-500/10 dark:text-success-500">{authMessage}</p>}
          {authMode === 'register' && (
            <Input label="Full name" name="full_name" value={authForm.full_name} onChange={(event) => setAuthForm((current) => ({ ...current, full_name: event.target.value }))} required autoComplete="name" />
          )}
          <Input label="Email" name="email" type="email" value={authForm.email} onChange={(event) => setAuthForm((current) => ({ ...current, email: event.target.value }))} required autoComplete="email" />
          <Input label="Password" name="password" type="password" value={authForm.password} onChange={(event) => setAuthForm((current) => ({ ...current, password: event.target.value }))} required autoComplete={authMode === 'register' ? 'new-password' : 'current-password'} />
          {authMode === 'register' && (
            <Input label="Phone (optional)" name="phone" value={authForm.phone} onChange={(event) => setAuthForm((current) => ({ ...current, phone: event.target.value }))} autoComplete="tel" />
          )}
          <Button type="submit" loading={authLoading} className="w-full">{authMode === 'register' ? 'Create account' : 'Sign in'}</Button>
          <button type="button" onClick={() => openAuth(authMode === 'register' ? 'login' : 'register')} className="w-full text-xs font-semibold text-primary-700 hover:underline dark:text-primary-300">
            {authMode === 'register' ? 'Already have an account? Sign in' : 'New to EcoTrace? Create an account'}
          </button>
        </form>
      </Modal>
    </div>
  );
}

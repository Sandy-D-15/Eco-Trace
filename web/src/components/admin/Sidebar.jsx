import React, { useState } from 'react';
import {
  Activity,
  AlertTriangle,
  BarChart3,
  Bell,
  BrainCircuit,
  CarFront,
  ChevronLeft,
  ChevronRight,
  FileText,
  LayoutDashboard,
  Navigation,
  Radio,
  Recycle,
  Route,
  Settings,
  Trash2,
  Truck,
  Users,
  X,
} from 'lucide-react';

const navigation = [
  { id: 'overview', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'tracking', label: 'Live Map', icon: Navigation },
  { id: 'vehicles', label: 'Vehicles', icon: CarFront },
  { id: 'routes', label: 'Routes', icon: Route },
  { id: 'collection', label: 'Collections', icon: Truck },
  { id: 'reports', label: 'Bins & Reports', icon: Trash2 },
  { id: 'duplicates', label: 'Complaints', icon: AlertTriangle },
  { id: 'centres', label: 'Recycling Centres', icon: Recycle },
  { id: 'workers', label: 'Workforce', icon: Users },
  { id: 'analytics', label: 'Analytics', icon: BarChart3 },
  { id: 'hotspots', label: 'Alerts & Hotspots', icon: Bell },
  { id: 'activity', label: 'Reports & Logs', icon: FileText },
  { id: 'qrcodes', label: 'IoT & QR Sensors', icon: Radio },
  { id: 'settings', label: 'Settings', icon: Settings },
];

export default function Sidebar({ activePage, onNavigate, open, onClose }) {
  const [collapsed, setCollapsed] = useState(false);

  return (
    <>
      {open && <button type="button" aria-label="Close navigation" onClick={onClose} className="fixed inset-0 z-30 bg-neutral-950/50 lg:hidden" />}
      <aside className={`fixed inset-y-0 left-0 z-40 flex flex-col border-r border-teal-950/40 bg-[#12302e] text-stone-300 transition-all duration-200 dark:border-neutral-800 dark:bg-[#11150f] lg:static lg:translate-x-0 ${open ? 'translate-x-0' : '-translate-x-full'} ${collapsed ? 'lg:w-20' : 'lg:w-64'} w-64`}>
        <div className="flex h-16 items-center justify-between border-b border-white/10 px-4">
          <div className="flex min-w-0 items-center gap-3">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-amber-400 text-teal-950 shadow-card">
              <Recycle className="h-5 w-5" />
            </div>
            {!collapsed && (
              <div className="min-w-0">
                <p className="truncate text-sm font-bold text-white">EcoTrace</p>
                <p className="truncate text-[10px] text-slate-400">Civic operations</p>
              </div>
            )}
          </div>
          <button type="button" onClick={onClose} className="rounded-lg p-2 text-neutral-500 hover:bg-neutral-100 dark:hover:bg-neutral-800 lg:hidden" aria-label="Close menu">
            <X className="h-4 w-4" />
          </button>
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4" aria-label="Admin navigation">
          {!collapsed && <p className="px-2 pb-2 text-[10px] font-semibold uppercase tracking-wider text-slate-500">Workspace</p>}
          {navigation.map(({ id, label, icon: Icon }) => {
            const isCurrent = activePage === id;
            return (
              <button
                key={id}
                type="button"
                aria-current={isCurrent ? 'page' : undefined}
                title={collapsed ? label : undefined}
                onClick={() => {
                  onNavigate(id);
                  onClose();
                }}
                className={`flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left text-xs font-semibold transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-teal-300 ${isCurrent ? 'bg-teal-400/15 text-white ring-1 ring-inset ring-teal-300/25' : 'text-stone-400 hover:bg-white/5 hover:text-white'}`}
              >
                <Icon className={`h-4 w-4 shrink-0 ${isCurrent ? 'text-teal-300' : ''}`} />
                {!collapsed && <span className="flex-1">{label}</span>}
                {isCurrent && !collapsed && <span className="h-1.5 w-1.5 rounded-full bg-amber-300 shadow-[0_0_10px_rgba(252,211,77,0.8)]" />}
              </button>
            );
          })}
        </nav>

        <div className="border-t border-slate-800 p-3">
          {!collapsed && (
            <div className="mb-3 rounded-lg border border-slate-800 bg-slate-900 p-3">
              <div className="flex items-center gap-2 text-xs font-semibold text-slate-100">
                <BrainCircuit className="h-4 w-4 text-cyan-300" />
                System status
              </div>
              <p className="mt-1 text-[10px] text-slate-400">Core services operational</p>
            </div>
          )}
          <button
            type="button"
            onClick={() => setCollapsed((current) => !current)}
            className="hidden w-full items-center justify-center rounded-lg border border-slate-800 p-2 text-slate-400 hover:bg-slate-900 hover:text-white lg:flex"
            aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
          </button>
        </div>
      </aside>
    </>
  );
}

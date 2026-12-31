import React from 'react';
import { AlertCircle, Recycle } from 'lucide-react';
import { Card } from '../../components/ui/Card';
import ThemeToggle from '../../components/ui/ThemeToggle';

export default function RecyclerPortal({ user, theme, onToggleTheme }) {
  return (
    <div className="recycler-portal min-h-screen bg-slate-950 px-4 py-6 text-slate-100">
      <div className="mx-auto max-w-3xl space-y-5">
        <header className="flex items-center justify-between border-b border-slate-800 pb-4">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-blue-400">Recycler console</p>
            <h1 className="mt-1 text-2xl font-bold text-white">{user?.full_name || 'Recycler'}</h1>
          </div>
          <ThemeToggle theme={theme} onToggle={onToggleTheme} />
        </header>

        <Card role="alert" className="border-warning-500/40 bg-warning-950/40 p-6">
          <div className="flex items-start gap-3">
            <AlertCircle className="h-5 w-5 shrink-0 text-amber-400" />
            <div>
              <h2 className="font-semibold text-white">Recycler backend integration unavailable</h2>
              <p className="mt-1 text-sm text-slate-300">
                No recycler API exists in the Flask application, so transfer and weighbridge data cannot be loaded safely.
                This page intentionally does not show simulated records or claim that actions were saved.
              </p>
            </div>
          </div>
        </Card>

        <div className="flex items-center gap-2 text-xs text-slate-500">
          <Recycle className="h-4 w-4" />
          <span>Backend integration required before recycler operations can be enabled.</span>
        </div>
      </div>
    </div>
  );
}

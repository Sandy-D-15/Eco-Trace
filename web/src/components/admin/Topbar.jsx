import React, { useState } from 'react';
import { ChevronDown, LogOut, Menu, Search } from 'lucide-react';
import NotificationBell from '../notifications/NotificationBell';
import { Button } from '../ui/Button';
import { Input } from '../ui/Input';
import ThemeToggle from '../ui/ThemeToggle';

export default function Topbar({ title, user, onMenu, onSearch, onLogout, onSwitchRole, theme, onToggleTheme }) {
  const [search, setSearch] = useState('');

  const submitSearch = (event) => {
    event.preventDefault();
    const query = search.trim();
    if (query) onSearch(query);
  };

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center justify-between gap-3 border-b border-stone-200 bg-[#fdfcf9]/95 px-4 backdrop-blur dark:border-neutral-800 dark:bg-neutral-950/95 sm:px-6">
      <div className="flex min-w-0 items-center gap-3">
        <button
          type="button"
          onClick={onMenu}
          className="rounded-lg p-2 text-neutral-600 hover:bg-neutral-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary-500 dark:text-neutral-300 dark:hover:bg-neutral-800 lg:hidden"
          aria-label="Open navigation"
        >
          <Menu className="h-5 w-5" />
        </button>
        <div className="min-w-0">
          <p className="text-[10px] font-semibold uppercase tracking-wider text-primary-700 dark:text-primary-400">Municipal operations</p>
          <h1 className="truncate text-sm font-semibold text-neutral-900 dark:text-neutral-100 sm:text-base">{title}</h1>
        </div>
      </div>

      <form onSubmit={submitSearch} className="relative hidden max-w-md flex-1 md:block">
        <Input
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Search reports"
          aria-label="Search reports"
          className="h-9 bg-neutral-50 pl-9 dark:bg-neutral-900"
        />
        <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-neutral-400" />
      </form>

      <div className="flex shrink-0 items-center gap-2">
        <ThemeToggle theme={theme} onToggle={onToggleTheme} />
        <NotificationBell darkMode={theme === 'dark'} />

        <details className="relative">
          <summary className="flex cursor-pointer list-none items-center gap-2 rounded-lg border border-neutral-200 bg-white px-2 py-1.5 text-neutral-700 hover:bg-neutral-50 dark:border-neutral-800 dark:bg-neutral-900 dark:text-neutral-200 dark:hover:bg-neutral-800">
            <span className="flex h-7 w-7 items-center justify-center rounded-md bg-primary-100 text-xs font-bold text-primary-800 dark:bg-primary-500/20 dark:text-primary-300">
              {(user?.full_name || 'A').slice(0, 1).toUpperCase()}
            </span>
            <span className="hidden text-left lg:block">
              <span className="block max-w-36 truncate text-xs font-semibold">{user?.full_name || 'Municipal Admin'}</span>
              <span className="block text-[10px] text-neutral-500 dark:text-neutral-400">Administrator</span>
            </span>
            <ChevronDown className="h-3.5 w-3.5 text-neutral-400" />
          </summary>
          <div className="absolute right-0 mt-2 w-56 rounded-xl border border-neutral-200 bg-white p-2 shadow-elevated dark:border-neutral-800 dark:bg-neutral-900">
            <div className="border-b border-neutral-100 px-2 py-2 dark:border-neutral-800">
              <p className="text-xs font-semibold text-neutral-900 dark:text-neutral-100">{user?.full_name || 'Municipal Admin'}</p>
              <p className="truncate text-[10px] text-neutral-500 dark:text-neutral-400">{user?.email}</p>
            </div>
            <label className="mt-2 block px-2 pb-1 text-[10px] font-semibold uppercase tracking-wide text-neutral-400">Switch account</label>
            <select
              value={user?.email || 'admin@ecotrace.org'}
              onChange={(event) => onSwitchRole && onSwitchRole(event.target.value)}
              className="w-full rounded-lg border border-neutral-200 bg-neutral-50 px-2 py-2 text-xs text-neutral-700 outline-none focus:border-primary-500 dark:border-neutral-700 dark:bg-neutral-950 dark:text-neutral-200"
              aria-label="Switch account"
            >
              <option value="admin@ecotrace.org">Municipal Admin</option>
              <option value="rahul.resident@gmail.com">Rahul (Resident)</option>
              <option value="sunil.worker@ecotrace.org">Sunil (Worker)</option>
              <option value="greenearth.recycle@ecotrace.org">GreenEarth (Recycler)</option>
            </select>
            <Button variant="ghost" size="sm" onClick={onLogout} className="mt-2 w-full justify-start text-danger-700 dark:text-danger-500">
              <LogOut className="h-4 w-4" />
              Sign out
            </Button>
          </div>
        </details>
      </div>
    </header>
  );
}

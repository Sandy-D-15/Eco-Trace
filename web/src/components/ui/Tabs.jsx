import React, { createContext, useContext } from 'react';

const TabsContext = createContext(null);

export function Tabs({ value, onValueChange, children, className = '' }) {
  return <TabsContext.Provider value={{ value, onValueChange }}><div className={className}>{children}</div></TabsContext.Provider>;
}

export function TabList({ children, className = '' }) {
  return <div role="tablist" className={`flex overflow-x-auto rounded-lg border border-neutral-200 bg-neutral-50 p-1 dark:border-neutral-800 dark:bg-neutral-950 ${className}`}>{children}</div>;
}

export function Tab({ value, children, className = '' }) {
  const context = useContext(TabsContext);
  const active = context.value === value;
  return (
    <button
      type="button"
      role="tab"
      aria-selected={active}
      onClick={() => context.onValueChange(value)}
      className={`whitespace-nowrap rounded-md px-3 py-2 text-xs font-semibold transition ${active ? 'bg-white text-primary-700 shadow-sm dark:bg-neutral-800 dark:text-primary-300' : 'text-neutral-500 hover:text-neutral-800 dark:text-neutral-400'} ${className}`}
    >
      {children}
    </button>
  );
}

export function TabPanel({ value, children, className = '' }) {
  const context = useContext(TabsContext);
  return context.value === value ? <div role="tabpanel" className={className}>{children}</div> : null;
}

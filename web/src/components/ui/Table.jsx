import React from 'react';

export function Table({ children, className = '' }) {
  return (
    <div className="w-full overflow-x-auto rounded-xl border border-neutral-200 dark:border-neutral-800">
      <table className={`min-w-full border-collapse text-left text-sm ${className}`}>{children}</table>
    </div>
  );
}

export function TableHead({ children }) {
  return <thead className="bg-neutral-50 text-xs uppercase tracking-wide text-neutral-500 dark:bg-neutral-950 dark:text-neutral-400">{children}</thead>;
}

export function TableBody({ children }) {
  return <tbody className="divide-y divide-neutral-100 dark:divide-neutral-800">{children}</tbody>;
}

export function TableRow({ children, className = '' }) {
  return <tr className={`hover:bg-neutral-50 dark:hover:bg-neutral-800/50 ${className}`}>{children}</tr>;
}

export function TableHeader({ children, className = '' }) {
  return <th scope="col" className={`whitespace-nowrap px-4 py-3 font-semibold ${className}`}>{children}</th>;
}

export function TableCell({ children, className = '' }) {
  return <td className={`px-4 py-3 text-neutral-700 dark:text-neutral-300 ${className}`}>{children}</td>;
}

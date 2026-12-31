import React from 'react';

export function Card({ children, className = '', ...props }) {
  return <div className={`rounded-2xl border border-stone-200/90 bg-white shadow-card dark:border-neutral-800 dark:bg-neutral-900 ${className}`} {...props}>{children}</div>;
}

export function CardHeader({ children, className = '' }) {
  return <div className={`border-b border-neutral-100 p-5 dark:border-neutral-800 ${className}`}>{children}</div>;
}

export function CardTitle({ children, className = '' }) {
  return <h2 className={`text-base font-semibold text-neutral-900 dark:text-neutral-100 ${className}`}>{children}</h2>;
}

export function CardDescription({ children, className = '' }) {
  return <p className={`mt-1 text-sm text-neutral-500 dark:text-neutral-400 ${className}`}>{children}</p>;
}

export function CardContent({ children, className = '' }) {
  return <div className={`p-5 ${className}`}>{children}</div>;
}

export function CardFooter({ children, className = '' }) {
  return <div className={`border-t border-neutral-100 p-5 dark:border-neutral-800 ${className}`}>{children}</div>;
}

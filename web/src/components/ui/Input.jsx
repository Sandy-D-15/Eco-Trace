import React, { forwardRef } from 'react';

export const Input = forwardRef(function Input({ label, error, hint, className = '', id, ...props }, ref) {
  const inputId = id || props.name;
  return (
    <label htmlFor={inputId} className="block">
      {label && <span className="mb-1.5 block text-xs font-semibold text-neutral-700 dark:text-neutral-300">{label}</span>}
      <input
        ref={ref}
        id={inputId}
        className={`h-10 w-full rounded-lg border border-neutral-300 bg-white px-3 text-sm text-neutral-900 outline-none transition placeholder:text-neutral-400 focus:border-primary-500 focus:ring-2 focus:ring-primary-500/20 dark:border-neutral-700 dark:bg-neutral-950 dark:text-neutral-100 ${error ? 'border-danger-500 focus:border-danger-500 focus:ring-danger-500/20' : ''} ${className}`}
        {...props}
      />
      {error ? <span className="mt-1 block text-xs text-danger-700 dark:text-danger-500">{error}</span> : hint ? <span className="mt-1 block text-xs text-neutral-500">{hint}</span> : null}
    </label>
  );
});

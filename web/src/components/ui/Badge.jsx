import React from 'react';

const tones = {
  neutral: 'bg-neutral-100 text-neutral-700 dark:bg-neutral-800 dark:text-neutral-300',
  success: 'bg-success-50 text-success-700 dark:bg-success-500/10 dark:text-success-500',
  warning: 'bg-warning-50 text-warning-700 dark:bg-warning-500/10 dark:text-warning-500',
  danger: 'bg-danger-50 text-danger-700 dark:bg-danger-500/10 dark:text-danger-500',
  info: 'bg-info-50 text-info-700 dark:bg-info-500/10 dark:text-info-500',
};

export function Badge({ children, tone = 'neutral', className = '' }) {
  return <span className={`inline-flex items-center rounded-full px-2 py-1 text-[10px] font-semibold ${tones[tone]} ${className}`}>{children}</span>;
}

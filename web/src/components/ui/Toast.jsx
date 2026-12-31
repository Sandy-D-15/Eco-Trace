import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { CheckCircle2, Info, TriangleAlert, X, XCircle } from 'lucide-react';

const ToastContext = createContext(null);
const icons = { success: CheckCircle2, warning: TriangleAlert, danger: XCircle, info: Info };
const tones = {
  success: 'border-success-500/30 bg-success-50 text-success-700 dark:bg-success-500/10 dark:text-success-500',
  warning: 'border-warning-500/30 bg-warning-50 text-warning-700 dark:bg-warning-500/10 dark:text-warning-500',
  danger: 'border-danger-500/30 bg-danger-50 text-danger-700 dark:bg-danger-500/10 dark:text-danger-500',
  info: 'border-info-500/30 bg-info-50 text-info-700 dark:bg-info-500/10 dark:text-info-500',
};

function ToastItem({ toast, onDismiss }) {
  const Icon = icons[toast.type] || icons.info;
  useEffect(() => {
    const timer = window.setTimeout(() => onDismiss(toast.id), 4500);
    return () => window.clearTimeout(timer);
  }, [toast.id, onDismiss]);
  return (
    <div role="status" className={`flex w-full max-w-sm items-start gap-3 rounded-xl border p-4 shadow-elevated ${tones[toast.type] || tones.info}`}>
      <Icon className="mt-0.5 h-4 w-4 shrink-0" />
      <div className="min-w-0 flex-1"><p className="text-sm font-semibold">{toast.title}</p>{toast.message && <p className="mt-0.5 text-xs opacity-80">{toast.message}</p>}</div>
      <button type="button" onClick={() => onDismiss(toast.id)} className="rounded p-1 hover:bg-black/5" aria-label="Dismiss notification"><X className="h-4 w-4" /></button>
    </div>
  );
}

export function ToastProvider({ children }) {
  const [toasts, setToasts] = useState([]);
  const dismiss = useCallback((id) => setToasts((current) => current.filter((toast) => toast.id !== id)), []);
  const toast = useCallback((options) => {
    const id = `${Date.now()}-${Math.random()}`;
    setToasts((current) => [...current, { id, type: 'info', ...options }]);
  }, []);
  const value = useMemo(() => ({ toast }), [toast]);
  return (
    <ToastContext.Provider value={value}>
      {children}
      <div className="fixed bottom-4 right-4 z-[120] flex w-[calc(100%-2rem)] max-w-sm flex-col gap-2">
        {toasts.map((item) => <ToastItem key={item.id} toast={item} onDismiss={dismiss} />)}
      </div>
    </ToastContext.Provider>
  );
}

export function useToast() {
  const context = useContext(ToastContext);
  if (!context) throw new Error('useToast must be used within ToastProvider');
  return context;
}

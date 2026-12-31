import React, { useEffect, useState } from 'react';
import { ArrowLeft, Check, CircleCheck, LoaderCircle, X } from 'lucide-react';
import duplicateService from '../../services/duplicateService';
import ComparisonView from '../../components/duplicates/ComparisonView';

const reviewActions = [
  { status: 'Confirmed Duplicate', label: 'Confirm duplicate', icon: Check, style: 'bg-rose-700 hover:bg-rose-800' },
  { status: 'Not Duplicate', label: 'Mark not duplicate', icon: X, style: 'bg-slate-700 hover:bg-slate-800' },
  { status: 'Resolved', label: 'Resolve review', icon: CircleCheck, style: 'bg-emerald-700 hover:bg-emerald-800' },
];

export default function DuplicateReportDetails({ matchId, onBack, onReviewed }) {
  const [match, setMatch] = useState(null);
  const [loading, setLoading] = useState(true);
  const [savingStatus, setSavingStatus] = useState('');
  const [error, setError] = useState('');

  const loadMatch = async () => {
    setLoading(true);
    setError('');
    try {
      setMatch(await duplicateService.getMatchDetails(matchId));
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Unable to load duplicate match details.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadMatch();
  }, [matchId]);

  const review = async (status) => {
    const confirmed = window.confirm(`Are you sure you want to set this match to "${status}"?`);
    if (!confirmed) return;

    setSavingStatus(status);
    setError('');
    try {
      const updated = await duplicateService.reviewMatch(matchId, status);
      setMatch(updated);
      onReviewed?.();
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Unable to save the review.');
    } finally {
      setSavingStatus('');
    }
  };

  return (
    <div className="space-y-5">
      <button
        type="button"
        onClick={onBack}
        className="inline-flex items-center gap-2 text-sm font-semibold text-slate-600 hover:text-emerald-800"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to duplicate reports
      </button>

      {error && (
        <div role="alert" className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
          {error}
        </div>
      )}
      {loading ? (
        <div className="flex items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white p-12 text-sm text-slate-500">
          <LoaderCircle className="h-4 w-4 animate-spin" /> Loading comparison…
        </div>
      ) : match ? (
        <>
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-emerald-700">Municipal review</p>
              <h1 className="mt-1 text-xl font-bold text-slate-900">Compare reported waste</h1>
              <p className="mt-1 text-sm text-slate-500">Review both reports before recording a decision.</p>
            </div>
            <span className="rounded-full border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700">
              {match.review_status}
            </span>
          </div>

          <ComparisonView match={match} />

          <div className="flex flex-wrap gap-2 rounded-xl border border-slate-200 bg-white p-4">
            {reviewActions.map(({ status, label, icon: Icon, style }) => (
              <button
                key={status}
                type="button"
                disabled={Boolean(savingStatus)}
                onClick={() => review(status)}
                className={`inline-flex items-center gap-2 rounded-lg px-3 py-2 text-xs font-semibold text-white disabled:cursor-not-allowed disabled:opacity-60 ${style}`}
              >
                {savingStatus === status
                  ? <LoaderCircle className="h-4 w-4 animate-spin" />
                  : <Icon className="h-4 w-4" />}
                {label}
              </button>
            ))}
          </div>
        </>
      ) : null}
    </div>
  );
}

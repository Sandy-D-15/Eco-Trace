import React, { useState, useEffect } from 'react';
import rewardService from '../../services/rewardService';
import {
  Award,
  Coins,
  Sparkles,
  TrendingUp,
  ShieldCheck,
  CheckCircle2,
  Clock,
  AlertCircle,
  RefreshCw,
  Gift,
  ArrowUpRight,
  Info,
  Calendar,
  FileText
} from 'lucide-react';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import { EmptyState } from '../../components/ui/EmptyState';
import { Skeleton } from '../../components/ui/Skeleton';
import { useToast } from '../../components/ui/Toast';

export default function Rewards() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const { toast } = useToast();

  const fetchSummary = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await rewardService.getResidentSummary();
      setData(res);
      if (data) toast({ type: 'success', title: 'Rewards ledger refreshed' });
    } catch (err) {
      const message = err.response?.data?.message || 'Failed to load reward points balance.';
      setError(message);
      toast({ type: 'danger', title: 'Rewards unavailable', message });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSummary();
  }, []);

  const account = data?.account;
  const transactions = data?.transactions || [];
  const tierProgress = data?.tier_progress;

  const getTierColor = (tier) => {
    switch (tier) {
      case 'Green Champion':
        return 'from-emerald-600 to-teal-800 text-emerald-100 border-emerald-400';
      case 'Gold':
        return 'from-amber-500 to-amber-700 text-amber-100 border-amber-300';
      case 'Silver':
        return 'from-slate-400 to-slate-600 text-slate-100 border-slate-300';
      default:
        return 'from-amber-700 to-amber-900 text-amber-100 border-amber-600';
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Header Banner */}
      <div className="bg-gradient-to-r from-forest-900 via-forest-950 to-emerald-950 text-white rounded-2xl p-6 sm:p-8 shadow-lg border border-forest-800 relative overflow-hidden">
        <div className="absolute right-0 top-0 translate-x-8 -translate-y-8 w-64 h-64 bg-emerald-500/10 rounded-full blur-3xl pointer-events-none" />
        <div className="relative z-10 flex flex-col md:flex-row md:items-center justify-between gap-6">
          <div className="space-y-2">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 text-xs font-semibold">
              <Sparkles className="w-3.5 h-3.5" />
              <span>EcoTrace Resident Rewards</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight">
              Turn Verified Cleanups into EcoPoints
            </h1>
            <p className="text-slate-300 text-sm max-w-xl leading-relaxed">
              Every verified waste report that is collected with on-site QR validation and photographic evidence earns you points towards green badges, recognition, and city perks.
            </p>
          </div>

          <Button
            onClick={fetchSummary}
            loading={loading}
            variant="outline"
            className="self-start md:self-auto border-primary-700 text-white"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
            <span>Refresh Ledger</span>
          </Button>
        </div>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-sm flex items-center justify-between">
          <div className="flex items-center gap-3">
            <AlertCircle className="w-5 h-5 text-rose-600 shrink-0" />
            <span>{error}</span>
          </div>
          <Button variant="outline" size="sm" onClick={fetchSummary}>Retry</Button>
        </div>
      )}

      {loading && !data ? (
        <Card className="p-6">
          <Skeleton className="h-40" />
          <div className="mt-4 grid gap-4 sm:grid-cols-3">{[1, 2, 3].map((item) => <Skeleton key={item} className="h-24" />)}</div>
        </Card>
      ) : (
        <>
          {/* Key Stat Cards */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-5">
            {/* Balance Card */}
            <div className="bg-gradient-to-br from-emerald-600 to-teal-700 text-white rounded-2xl p-6 shadow-md border border-emerald-500 relative">
              <div className="flex items-center justify-between mb-4">
                <span className="text-xs font-semibold tracking-wide uppercase text-emerald-100">Points Balance</span>
                <div className="p-2 bg-white/20 rounded-xl backdrop-blur-sm">
                  <Coins className="w-5 h-5 text-white" />
                </div>
              </div>
              <div className="text-3xl sm:text-4xl font-extrabold">{account?.points_balance ?? 0}</div>
              <p className="text-xs text-emerald-100 mt-2 font-medium">Available to redeem</p>
            </div>

            {/* Lifetime Earned Card */}
            <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-200">
              <div className="flex items-center justify-between mb-4">
                <span className="text-xs font-semibold tracking-wide uppercase text-slate-500">Lifetime Earned</span>
                <div className="p-2 bg-emerald-50 rounded-xl text-emerald-600">
                  <TrendingUp className="w-5 h-5" />
                </div>
              </div>
              <div className="text-3xl font-extrabold text-slate-900">{account?.total_points_earned ?? 0}</div>
              <p className="text-xs text-slate-500 mt-2 font-medium">Total points credited</p>
            </div>

            {/* Tier Status Card */}
            <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-200">
              <div className="flex items-center justify-between mb-4">
                <span className="text-xs font-semibold tracking-wide uppercase text-slate-500">Resident Tier</span>
                <div className="p-2 bg-amber-50 rounded-xl text-amber-600">
                  <Award className="w-5 h-5" />
                </div>
              </div>
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-lg bg-gradient-to-r from-amber-500 to-amber-700 text-white font-bold text-sm">
                <span>{account?.tier || 'Bronze'}</span>
              </div>
              <div className="mt-3">
                <div className="text-[11px] text-slate-500 flex justify-between mb-1">
                  <span>Tier Progress</span>
                  {tierProgress?.points_to_next_tier > 0 ? (
                    <span className="font-semibold text-emerald-700">{tierProgress.points_to_next_tier} pts to next tier</span>
                  ) : (
                    <span className="font-semibold text-emerald-700">Top Tier Achieved!</span>
                  )}
                </div>
                <div className="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
                  <div
                    className="bg-emerald-500 h-full rounded-full transition-all duration-500"
                    style={{
                      width: `${Math.min(100, Math.max(10, ((account?.total_points_earned || 0) % 500) / 5))}%`
                    }}
                  />
                </div>
              </div>
            </div>

            {/* Verified Reports Card */}
            <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-200">
              <div className="flex items-center justify-between mb-4">
                <span className="text-xs font-semibold tracking-wide uppercase text-slate-500">Audit Status</span>
                <div className="p-2 bg-teal-50 rounded-xl text-teal-600">
                  <ShieldCheck className="w-5 h-5" />
                </div>
              </div>
              <div className="text-xl font-bold text-slate-900 flex items-center gap-2">
                <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                <span>Verified Ledger</span>
              </div>
              <p className="text-xs text-slate-500 mt-2 font-medium">Idempotent blockchain-grade ledger</p>
            </div>
          </div>

          {/* Workflow & Reward Rules Section */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* How It Works */}
            <div className="lg:col-span-2 bg-white rounded-2xl p-6 shadow-sm border border-slate-200 space-y-4">
              <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
                <Info className="w-4 h-4 text-emerald-600" />
                <span>How Reward Points are Earned</span>
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
                <div className="p-4 rounded-xl bg-slate-50 border border-slate-100 space-y-2">
                  <div className="w-7 h-7 rounded-lg bg-emerald-100 text-emerald-800 flex items-center justify-center font-bold">1</div>
                  <div className="font-semibold text-slate-800">Submit Valid Report</div>
                  <p className="text-slate-500 leading-relaxed">Report waste with clear photo and accurate location. AI classifies and assigns priority.</p>
                </div>

                <div className="p-4 rounded-xl bg-slate-50 border border-slate-100 space-y-2">
                  <div className="w-7 h-7 rounded-lg bg-blue-100 text-blue-800 flex items-center justify-center font-bold">2</div>
                  <div className="font-semibold text-slate-800">QR-Verified Arrival</div>
                  <p className="text-slate-500 leading-relaxed">Dispatched collection worker scans on-site QR code verifying arrival at the exact coordinates.</p>
                </div>

                <div className="p-4 rounded-xl bg-slate-50 border border-slate-100 space-y-2">
                  <div className="w-7 h-7 rounded-lg bg-teal-100 text-teal-800 flex items-center justify-center font-bold">3</div>
                  <div className="font-semibold text-slate-800">Evidence & Credit</div>
                  <p className="text-slate-500 leading-relaxed">Before/after cleanup evidence is uploaded. Report marks Resolved and points are instantly credited.</p>
                </div>
              </div>
            </div>

            {/* Configurable Point System */}
            <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-200 space-y-4">
              <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
                <Gift className="w-4 h-4 text-emerald-600" />
                <span>Points Distribution</span>
              </h2>
              <ul className="text-xs space-y-2.5 text-slate-600">
                <li className="flex justify-between items-center py-1 border-b border-slate-100">
                  <span className="font-medium">E-Waste / Hazardous</span>
                  <span className="font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">75 pts</span>
                </li>
                <li className="flex justify-between items-center py-1 border-b border-slate-100">
                  <span className="font-medium">Metal / Scrap</span>
                  <span className="font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">60 pts</span>
                </li>
                <li className="flex justify-between items-center py-1 border-b border-slate-100">
                  <span className="font-medium">Plastic / Bottles</span>
                  <span className="font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">50 pts</span>
                </li>
                <li className="flex justify-between items-center py-1 border-b border-slate-100">
                  <span className="font-medium">Glass / Paper / Organic</span>
                  <span className="font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">25-40 pts</span>
                </li>
                <li className="flex justify-between items-center py-1">
                  <span className="font-medium">Critical Priority Bonus</span>
                  <span className="font-bold text-amber-700 bg-amber-50 px-2 py-0.5 rounded">+25 pts</span>
                </li>
              </ul>
            </div>
          </div>

          {/* Ledger Transaction History */}
          <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-200 space-y-5">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-bold text-slate-900">Transaction History</h2>
                <p className="text-xs text-slate-500">Itemized audit ledger of every credit and redemption.</p>
              </div>
              <span className="text-xs px-2.5 py-1 bg-slate-100 text-slate-600 rounded-lg font-medium">
                {transactions.length} record(s)
              </span>
            </div>

            {transactions.length === 0 ? (
              <EmptyState icon={Coins} title="No reward transactions yet" description="Verified collections will appear here once points are credited." />
            ) : (
              <div className="divide-y divide-slate-100 overflow-hidden">
                {transactions.map((tx) => (
                  <div key={tx.id} className="py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 hover:bg-slate-50/50 px-2 rounded-xl transition">
                    <div className="flex items-start gap-3">
                      <div className="p-2 rounded-xl bg-emerald-50 text-emerald-600 shrink-0 mt-0.5">
                        <ArrowUpRight className="w-4 h-4" />
                      </div>
                      <div className="space-y-1">
                        <div className="text-xs sm:text-sm font-semibold text-slate-900 leading-snug">
                          {tx.description}
                        </div>
                        <div className="flex flex-wrap items-center gap-2 text-[11px] text-slate-500">
                          <span className="flex items-center gap-1 font-mono text-[10px] bg-slate-100 px-2 py-0.5 rounded text-slate-600">
                            <FileText className="w-3 h-3" />
                            {tx.reference_key}
                          </span>
                          <span className="flex items-center gap-1">
                            <Calendar className="w-3 h-3" />
                            {new Date(tx.created_at).toLocaleString()}
                          </span>
                        </div>
                      </div>
                    </div>

                    <div className="text-right sm:shrink-0 pl-11 sm:pl-0">
                      <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-extrabold bg-emerald-100 text-emerald-800">
                        +{tx.points} pts
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}


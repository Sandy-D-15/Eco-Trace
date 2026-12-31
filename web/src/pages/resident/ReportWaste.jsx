import React from 'react';
import ReportForm from '../../components/reports/ReportForm';
import { BrainCircuit, MapPin, ShieldCheck, Sparkles } from 'lucide-react';
import { Card } from '../../components/ui/Card';

export default function ReportWaste({ onViewReports }) {
  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Intro banner */}
      <Card className="relative overflow-hidden border-primary-800/70 bg-civic-gradient p-6 text-white shadow-elevated sm:p-8">
        <div className="absolute -right-24 -top-24 h-64 w-64 rounded-full bg-accent-400/25 blur-3xl" />
        <div className="absolute -bottom-28 left-1/3 h-64 w-64 rounded-full bg-primary-500/20 blur-3xl" />
        <div className="relative grid gap-8 lg:grid-cols-[1fr_18rem] lg:items-end">
          <div className="max-w-2xl space-y-3">
            <span className="inline-flex items-center rounded-full border border-cyan-300/20 bg-white/10 px-3 py-1 text-xs font-semibold text-cyan-100 backdrop-blur-sm">
              <Sparkles className="mr-1.5 h-3.5 w-3.5 text-cyan-300" />
              AI-assisted citizen reporting
            </span>
            <h1 className="text-3xl font-bold tracking-tight text-white sm:text-4xl">
              Report waste. <span className="text-civic-gradient">Improve your city.</span>
            </h1>
            <p className="max-w-xl text-sm leading-6 text-slate-200 sm:text-base">
              Add a photo, precise location, and waste details. EcoTrace connects your report to the right municipal response.
            </p>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div className="rounded-xl border border-white/10 bg-white/10 p-3 backdrop-blur-sm">
              <ShieldCheck className="h-4 w-4 text-cyan-300" />
              <p className="mt-2 text-[10px] uppercase tracking-wide text-slate-300">Verified flow</p>
              <p className="mt-0.5 text-xs font-semibold text-white">Secure submission</p>
            </div>
            <div className="rounded-xl border border-white/10 bg-white/10 p-3 backdrop-blur-sm">
              <MapPin className="h-4 w-4 text-teal-300" />
              <p className="mt-2 text-[10px] uppercase tracking-wide text-slate-300">Geo-tagged</p>
              <p className="mt-0.5 text-xs font-semibold text-white">Precise location</p>
            </div>
          </div>
        </div>

        <div className="relative mt-7 grid grid-cols-1 gap-2 border-t border-white/10 pt-5 sm:grid-cols-3">
          <div className="flex items-center gap-2 rounded-lg bg-white/5 px-3 py-2 text-xs text-slate-200">
            <span className="flex h-6 w-6 items-center justify-center rounded-md bg-cyan-400/20 font-bold text-cyan-200">1</span>
            Capture evidence
          </div>
          <div className="flex items-center gap-2 rounded-lg bg-white/5 px-3 py-2 text-xs text-slate-200">
            <span className="flex h-6 w-6 items-center justify-center rounded-md bg-primary-400/20 font-bold text-blue-200">2</span>
            Add location
          </div>
          <div className="flex items-center gap-2 rounded-lg bg-white/5 px-3 py-2 text-xs text-slate-200">
            <span className="flex h-6 w-6 items-center justify-center rounded-md bg-teal-400/20 font-bold text-teal-200">3</span>
            <BrainCircuit className="h-4 w-4 text-teal-300" />
            AI inspect & dispatch
          </div>
        </div>
      </Card>

      {/* Main Report Form */}
      <ReportForm onViewReports={onViewReports} />
    </div>
  );
}

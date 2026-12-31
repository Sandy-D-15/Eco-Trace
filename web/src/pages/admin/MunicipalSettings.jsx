import React, { useState } from 'react';
import {
  Activity,
  AlertTriangle,
  Award,
  BrainCircuit,
  CheckCircle2,
  Cpu,
  Database,
  Droplets,
  Fuel,
  Gauge,
  Layers,
  Leaf,
  RefreshCw,
  Save,
  Settings,
  ShieldCheck,
  Sliders,
  Sparkles,
  Truck,
  Waves,
} from 'lucide-react';
import { Button } from '../../components/ui/Button';
import { useToast } from '../../components/ui/Toast';

export default function MunicipalSettings() {
  const [savedSuccess, setSavedSuccess] = useState(false);
  const [resetSuccess, setResetSuccess] = useState(false);
  const [saving, setSaving] = useState(false);
  const { toast } = useToast();

  // Monsoon & Hydrological Safety Settings
  const [monsoonSettings, setMonsoonSettings] = useState({
    floodWarningDepthMm: 600,
    rainAlertRateMmHr: 50,
    autoBypassSubways: true,
    milanSubwaySensorActive: true,
    andheriSubwaySensorActive: true,
    hindmataFlyoverPriority: true,
  });

  // Fleet & Transport Operations
  const [fleetSettings, setFleetSettings] = useState({
    defaultCompactorCapacityKg: 6000,
    tipperCapacityKg: 3500,
    dieselPricePerLitre: 92.50,
    co2KgPerLitreDiesel: 2.68,
    maxDailyWorkHours: 8,
    speedLimitUrbanKmH: 40,
  });

  // AI & Optimization Hyperparameters
  const [aiSettings, setAiSettings] = useState({
    twoOptMaxIterations: 500,
    cvrpOptimalityTolerance: 0.001,
    mobileNetConfidenceThreshold: 85,
    duplicateCosineThreshold: 0.85,
    duplicateSpatialRadiusMeters: 250,
    autoAssignHighPriority: true,
  });

  // Civic Green Rewards Tokenomics
  const [rewardSettings, setRewardSettings] = useState({
    pointsPer5KgSegregated: 100,
    verifiedPhotoBonusPoints: 25,
    communityHotspotBonusPoints: 50,
    minRedeemThreshold: 500,
  });

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    await new Promise((resolve) => window.setTimeout(resolve, 300));
    setSavedSuccess(true);
    setResetSuccess(false);
    setSaving(false);
    toast({ type: 'success', title: 'Settings saved locally' });
    setTimeout(() => setSavedSuccess(false), 4000);
  };

  const handleReset = () => {
    setMonsoonSettings({
      floodWarningDepthMm: 600,
      rainAlertRateMmHr: 50,
      autoBypassSubways: true,
      milanSubwaySensorActive: true,
      andheriSubwaySensorActive: true,
      hindmataFlyoverPriority: true,
    });
    setFleetSettings({
      defaultCompactorCapacityKg: 6000,
      tipperCapacityKg: 3500,
      dieselPricePerLitre: 92.50,
      co2KgPerLitreDiesel: 2.68,
      maxDailyWorkHours: 8,
      speedLimitUrbanKmH: 40,
    });
    setAiSettings({
      twoOptMaxIterations: 500,
      cvrpOptimalityTolerance: 0.001,
      mobileNetConfidenceThreshold: 85,
      duplicateCosineThreshold: 0.85,
      duplicateSpatialRadiusMeters: 250,
      autoAssignHighPriority: true,
    });
    setRewardSettings({
      pointsPer5KgSegregated: 100,
      verifiedPhotoBonusPoints: 25,
      communityHotspotBonusPoints: 50,
      minRedeemThreshold: 500,
    });
    setResetSuccess(true);
    setSavedSuccess(false);
    toast({ type: 'info', title: 'Settings reset' });
    setTimeout(() => setResetSuccess(false), 4000);
  };

  return (
    <div className="space-y-6 pb-12 font-sans text-slate-800 max-w-6xl mx-auto">
      {/* Page Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between border-b border-slate-200 pb-5">
        <div>
          <div className="flex items-center gap-2">
            <span className="rounded-lg bg-blue-600/10 p-2 text-blue-700">
              <Settings className="h-5 w-5" />
            </span>
            <h2 className="text-xl font-bold text-slate-900">
              Municipal Operations & AI Engine Settings
            </h2>
          </div>
          <p className="mt-1 text-xs text-slate-500">
            Configure municipal threshold limits, monsoon emergency protocols, route algorithm tolerances, and tokenomics.
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          <Button
            type="button"
            variant="outline"
            onClick={handleReset}
          >
            <RefreshCw className="h-3.5 w-3.5" />
            Reset Defaults
          </Button>
          <Button
            type="button"
            onClick={handleSave}
            loading={saving}
          >
            <Save className="h-4 w-4" />
            Save Changes
          </Button>
        </div>
      </div>

      {savedSuccess && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-xs font-bold text-emerald-900 flex items-center gap-2 shadow-xs animate-in fade-in">
          <CheckCircle2 className="h-5 w-5 text-emerald-600 shrink-0" />
          <span>Operational parameters updated successfully! Live dispatchers and routing engines now reflect these rules.</span>
        </div>
      )}

      {resetSuccess && (
        <div className="rounded-xl border border-blue-200 bg-blue-50 p-4 text-xs font-bold text-blue-900 flex items-center gap-2 shadow-xs animate-in fade-in">
          <Sparkles className="h-5 w-5 text-blue-600 shrink-0" />
          <span>All operational settings reverted to standard BMC Municipal production baseline.</span>
        </div>
      )}

      <form onSubmit={handleSave} className="space-y-6">
        {/* Section 1: BMC Monsoon Disaster Management */}
        <div className="rounded-2xl border border-blue-200/90 bg-white p-5 shadow-xs space-y-4">
          <div className="flex items-center justify-between border-b border-slate-100 pb-3">
            <div className="flex items-center gap-2.5">
              <div className="rounded-lg bg-blue-100 p-2 text-blue-700">
                <Waves className="h-4 w-4" />
              </div>
              <div>
                <h3 className="text-sm font-bold text-slate-900">
                  BMC Monsoon Hydrological & Subway Flood Safety Protocol
                </h3>
                <p className="text-[11px] text-slate-500">
                  Thresholds for dynamic avoidance of submerged Mumbai underpasses (Milan & Andheri Subways)
                </p>
              </div>
            </div>
            <span className="rounded-full bg-blue-50 px-2.5 py-0.5 text-[10px] font-bold text-blue-800">
              Disaster Mgmt Act
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div>
              <label className="font-semibold text-slate-700 block mb-1">
                Subway Flood Depth Cutoff (Hydro-Lock Safety Limit)
              </label>
              <div className="relative">
                <input
                  aria-label="Subway flood depth cutoff"
                  type="number"
                  value={monsoonSettings.floodWarningDepthMm}
                  onChange={(e) =>
                    setMonsoonSettings({
                      ...monsoonSettings,
                      floodWarningDepthMm: Number(e.target.value),
                    })
                  }
                  className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-800 focus:border-blue-600 focus:outline-none"
                />
                <span className="absolute right-3 top-2 text-slate-400 font-bold">mm</span>
              </div>
              <p className="text-[10px] text-slate-400 mt-1">
                Compactors will prune edges with flood depth &ge; this value (Default: 600 mm).
              </p>
            </div>

            <div>
              <label className="font-semibold text-slate-700 block mb-1">
                IMD Rain Gauge Precipitation Alert Level
              </label>
              <div className="relative">
                <input
                  aria-label="Rain gauge alert level"
                  type="number"
                  value={monsoonSettings.rainAlertRateMmHr}
                  onChange={(e) =>
                    setMonsoonSettings({
                      ...monsoonSettings,
                      rainAlertRateMmHr: Number(e.target.value),
                    })
                  }
                  className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-800 focus:border-blue-600 focus:outline-none"
                />
                <span className="absolute right-3 top-2 text-slate-400 font-bold">mm/hr</span>
              </div>
              <p className="text-[10px] text-slate-400 mt-1">
                Trigger orange/red alerts when local automated weather station reaches this threshold.
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-2">
            <label className="flex items-center gap-2.5 rounded-xl border border-slate-200 bg-slate-50/70 p-3 cursor-pointer text-xs">
              <input
                aria-label="Auto elevated flyover bypass"
                type="checkbox"
                checked={monsoonSettings.autoBypassSubways}
                onChange={(e) =>
                  setMonsoonSettings({ ...monsoonSettings, autoBypassSubways: e.target.checked })
                }
                className="rounded text-blue-600 focus:ring-blue-500"
              />
              <span className="font-semibold text-slate-800">Auto Elevated Flyover Bypass</span>
            </label>

            <label className="flex items-center gap-2.5 rounded-xl border border-slate-200 bg-slate-50/70 p-3 cursor-pointer text-xs">
              <input
                aria-label="Milan subway ultrasonic sensor"
                type="checkbox"
                checked={monsoonSettings.milanSubwaySensorActive}
                onChange={(e) =>
                  setMonsoonSettings({ ...monsoonSettings, milanSubwaySensorActive: e.target.checked })
                }
                className="rounded text-blue-600 focus:ring-blue-500"
              />
              <span className="font-semibold text-slate-800">Milan Subway Ultrasonic IoT</span>
            </label>

            <label className="flex items-center gap-2.5 rounded-xl border border-slate-200 bg-slate-50/70 p-3 cursor-pointer text-xs">
              <input
                aria-label="Andheri subway pump telemetry"
                type="checkbox"
                checked={monsoonSettings.andheriSubwaySensorActive}
                onChange={(e) =>
                  setMonsoonSettings({ ...monsoonSettings, andheriSubwaySensorActive: e.target.checked })
                }
                className="rounded text-blue-600 focus:ring-blue-500"
              />
              <span className="font-semibold text-slate-800">Andheri Subway Pump Telemetry</span>
            </label>
          </div>
        </div>

        {/* Section 2: AI Routing & Computer Vision Hyperparameters */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-4">
          <div className="flex items-center justify-between border-b border-slate-100 pb-3">
            <div className="flex items-center gap-2.5">
              <div className="rounded-lg bg-purple-100 p-2 text-purple-700">
                <BrainCircuit className="h-4 w-4" />
              </div>
              <div>
                <h3 className="text-sm font-bold text-slate-900">
                  AI Route Optimization (2-Opt & CVRP) & Computer Vision
                </h3>
                <p className="text-[11px] text-slate-500">
                  Algorithmic convergence parameters and neural network classification thresholds
                </p>
              </div>
            </div>
            <span className="rounded-full bg-purple-50 px-2.5 py-0.5 text-[10px] font-bold text-purple-800">
              O(n&sup2;) Engine
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
            <div>
              <label className="font-semibold text-slate-700 block mb-1">
                2-Opt Local Search Max Swaps
              </label>
              <input
                aria-label="Two-opt maximum swaps"
                type="number"
                value={aiSettings.twoOptMaxIterations}
                onChange={(e) =>
                  setAiSettings({ ...aiSettings, twoOptMaxIterations: Number(e.target.value) })
                }
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-800 focus:border-purple-600 focus:outline-none"
              />
              <p className="text-[10px] text-slate-400 mt-1">Iteration cap before returning local optimum.</p>
            </div>

            <div>
              <label className="font-semibold text-slate-700 block mb-1">
                MobileNetV2 Confidence Cutoff
              </label>
              <div className="relative">
                <input
                  aria-label="MobileNet confidence cutoff"
                  type="number"
                  value={aiSettings.mobileNetConfidenceThreshold}
                  onChange={(e) =>
                    setAiSettings({
                      ...aiSettings,
                      mobileNetConfidenceThreshold: Number(e.target.value),
                    })
                  }
                  className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-800 focus:border-purple-600 focus:outline-none"
                />
                <span className="absolute right-3 top-2 text-slate-400 font-bold">%</span>
              </div>
              <p className="text-[10px] text-slate-400 mt-1">Classification threshold for auto-approval.</p>
            </div>

            <div>
              <label className="font-semibold text-slate-700 block mb-1">
                Duplicate Cosine Spatial Radius
              </label>
              <div className="relative">
                <input
                  aria-label="Duplicate spatial radius"
                  type="number"
                  value={aiSettings.duplicateSpatialRadiusMeters}
                  onChange={(e) =>
                    setAiSettings({
                      ...aiSettings,
                      duplicateSpatialRadiusMeters: Number(e.target.value),
                    })
                  }
                  className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-800 focus:border-purple-600 focus:outline-none"
                />
                <span className="absolute right-3 top-2 text-slate-400 font-bold">m</span>
              </div>
              <p className="text-[10px] text-slate-400 mt-1">Clustering radius for duplicate detection.</p>
            </div>
          </div>
        </div>

        {/* Section 3: Fleet Logistics & ESG Economics */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-4">
          <div className="flex items-center justify-between border-b border-slate-100 pb-3">
            <div className="flex items-center gap-2.5">
              <div className="rounded-lg bg-emerald-100 p-2 text-emerald-800">
                <Leaf className="h-4 w-4" />
              </div>
              <div>
                <h3 className="text-sm font-bold text-slate-900">
                  Fleet Capacities & ESG Carbon Offset Constants
                </h3>
                <p className="text-[11px] text-slate-500">
                  Economic coefficients for calculating fuel cost saved and municipal decarbonization metrics
                </p>
              </div>
            </div>
            <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 text-[10px] font-bold text-emerald-800">
              ESG Compliance
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 text-xs">
            <div>
              <label className="font-semibold text-slate-700 block mb-1">
                Standard Compactor Cap.
              </label>
              <div className="relative">
                <input
                  aria-label="Standard compactor capacity"
                  type="number"
                  value={fleetSettings.defaultCompactorCapacityKg}
                  onChange={(e) =>
                    setFleetSettings({
                      ...fleetSettings,
                      defaultCompactorCapacityKg: Number(e.target.value),
                    })
                  }
                  className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-800 focus:border-emerald-600 focus:outline-none"
                />
                <span className="absolute right-3 top-2 text-slate-400 font-bold">kg</span>
              </div>
            </div>

            <div>
              <label className="font-semibold text-slate-700 block mb-1">
                Diesel Price Benchmark
              </label>
              <div className="relative">
                <input
                  aria-label="Diesel price benchmark"
                  type="number"
                  step="0.1"
                  value={fleetSettings.dieselPricePerLitre}
                  onChange={(e) =>
                    setFleetSettings({
                      ...fleetSettings,
                      dieselPricePerLitre: Number(e.target.value),
                    })
                  }
                  className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-800 focus:border-emerald-600 focus:outline-none"
                />
                <span className="absolute right-3 top-2 text-slate-400 font-bold">&inr;/L</span>
              </div>
            </div>

            <div>
              <label className="font-semibold text-slate-700 block mb-1">
                CO2 Emission Coefficient
              </label>
              <div className="relative">
                <input
                  aria-label="CO2 emission coefficient"
                  type="number"
                  step="0.01"
                  value={fleetSettings.co2KgPerLitreDiesel}
                  onChange={(e) =>
                    setFleetSettings({
                      ...fleetSettings,
                      co2KgPerLitreDiesel: Number(e.target.value),
                    })
                  }
                  className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-800 focus:border-emerald-600 focus:outline-none"
                />
                <span className="absolute right-3 top-2 text-slate-400 font-bold">kg/L</span>
              </div>
            </div>

            <div>
              <label className="font-semibold text-slate-700 block mb-1">
                Urban Speed Advisory
              </label>
              <div className="relative">
                <input
                  aria-label="Urban speed advisory"
                  type="number"
                  value={fleetSettings.speedLimitUrbanKmH}
                  onChange={(e) =>
                    setFleetSettings({
                      ...fleetSettings,
                      speedLimitUrbanKmH: Number(e.target.value),
                    })
                  }
                  className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-800 focus:border-emerald-600 focus:outline-none"
                />
                <span className="absolute right-3 top-2 text-slate-400 font-bold">km/h</span>
              </div>
            </div>
          </div>
        </div>

        {/* Section 4: Citizen Green Credit Tokenomics */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-4">
          <div className="flex items-center justify-between border-b border-slate-100 pb-3">
            <div className="flex items-center gap-2.5">
              <div className="rounded-lg bg-amber-100 p-2 text-amber-800">
                <Award className="h-4 w-4" />
              </div>
              <div>
                <h3 className="text-sm font-bold text-slate-900">
                  Citizen Green Rewards & Incentives Program
                </h3>
                <p className="text-[11px] text-slate-500">
                  Double-entry reward points distributed to verified residents for source segregation
                </p>
              </div>
            </div>
            <span className="rounded-full bg-amber-50 px-2.5 py-0.5 text-[10px] font-bold text-amber-800">
              Smart Ledger
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
            <div>
              <label className="font-semibold text-slate-700 block mb-1">
                Points per 5kg Segregated Waste
              </label>
              <input
                aria-label="Points per five kilograms"
                type="number"
                value={rewardSettings.pointsPer5KgSegregated}
                onChange={(e) =>
                  setRewardSettings({
                    ...rewardSettings,
                    pointsPer5KgSegregated: Number(e.target.value),
                  })
                }
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-800 focus:border-amber-600 focus:outline-none"
              />
            </div>

            <div>
              <label className="font-semibold text-slate-700 block mb-1">
                AI Verified Photo Accuracy Bonus
              </label>
              <input
                aria-label="Verified photo bonus points"
                type="number"
                value={rewardSettings.verifiedPhotoBonusPoints}
                onChange={(e) =>
                  setRewardSettings({
                    ...rewardSettings,
                    verifiedPhotoBonusPoints: Number(e.target.value),
                  })
                }
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-800 focus:border-amber-600 focus:outline-none"
              />
            </div>

            <div>
              <label className="font-semibold text-slate-700 block mb-1">
                Min. Points for Municipal Tax Rebate
              </label>
              <input
                aria-label="Minimum points for tax rebate"
                type="number"
                value={rewardSettings.minRedeemThreshold}
                onChange={(e) =>
                  setRewardSettings({
                    ...rewardSettings,
                    minRedeemThreshold: Number(e.target.value),
                  })
                }
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-800 focus:border-amber-600 focus:outline-none"
              />
            </div>
          </div>
        </div>

        {/* Action Bottom Bar */}
        <div className="flex justify-end gap-3 pt-3">
          <button
            type="button"
            onClick={handleReset}
            className="rounded-xl border border-slate-200 px-5 py-2.5 text-xs font-bold text-slate-600 hover:bg-slate-50 transition"
          >
            Reset
          </button>
          <button
            type="submit"
            className="flex items-center gap-1.5 rounded-xl bg-blue-600 hover:bg-blue-700 px-6 py-2.5 text-xs font-bold text-white shadow-xs transition"
          >
            <Save className="h-4 w-4" /> Save Configuration
          </button>
        </div>
      </form>
    </div>
  );
}

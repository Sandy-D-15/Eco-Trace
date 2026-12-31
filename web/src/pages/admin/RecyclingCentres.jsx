import React, { useState } from 'react';
import {
  Building2,
  CheckCircle2,
  Clock,
  ExternalLink,
  Filter,
  Layers,
  MapPin,
  Phone,
  Printer,
  Recycle,
  Search,
  Send,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  Truck,
  User,
  X,
} from 'lucide-react';
import { Button } from '../../components/ui/Button';
import { EmptyState } from '../../components/ui/EmptyState';
import { Modal } from '../../components/ui/Modal';
import { useToast } from '../../components/ui/Toast';

const RECYCLING_FACILITIES = [
  {
    id: 'mrf-01',
    code: 'MRF-KURLA-01',
    name: 'GreenEarth Polymers & Circular Plastics Hub',
    zone: 'Ward L (Kurla West)',
    address: 'Plot 42, Kurla Industrial Estate, LBS Marg, Kurla West, Mumbai 400070',
    coordinates: [19.0688, 72.8856],
    type: 'Plastic & Polymer Upcycling Plant',
    materials: ['PET Bottles', 'HDPE Containers', 'LDPE Films', 'Rigid Plastics'],
    dailyCapacityTonnes: 30,
    currentIntakeTonnes: 24.6,
    operatingHours: '06:00 AM – 10:00 PM',
    supervisor: 'Dr. Ananya Sharma',
    phone: '+91 98201 44812',
    status: 'Operational',
    recoveryRatePercent: 92.4,
    badgeColor: 'bg-emerald-100 text-emerald-800 border-emerald-200',
  },
  {
    id: 'mrf-02',
    code: 'MRF-MAHIM-02',
    name: 'Mahim Circular Economy E-Waste & Metal Extractor',
    zone: 'Ward G-North (Mahim / Dharavi)',
    address: 'Survey 112, Sion-Bandra Link Road, Mahim East, Mumbai 400017',
    coordinates: [19.0410, 72.8480],
    type: 'Metals & Electronic Waste Recovery Facility',
    materials: ['Aluminium Cans', 'Scrap Metal', 'Printed Circuit Boards', 'Batteries'],
    dailyCapacityTonnes: 18,
    currentIntakeTonnes: 12.2,
    operatingHours: '07:00 AM – 09:00 PM',
    supervisor: 'Tariq Shaikh',
    phone: '+91 97690 33190',
    status: 'Operational',
    recoveryRatePercent: 88.5,
    badgeColor: 'bg-blue-100 text-blue-800 border-blue-200',
  },
  {
    id: 'mrf-03',
    code: 'MRF-BANDRA-03',
    name: 'Bandra West Decentralized Biomass & Compost Unit',
    zone: 'Ward H-West (Bandra)',
    address: 'Near Bandra Reclamation Bus Depot, K.C. Road, Bandra West, Mumbai 400050',
    coordinates: [19.0512, 72.8290],
    type: 'Aerobic Composting & Biomethanation Unit',
    materials: ['Organic Food Scraps', 'Market Vegetable Waste', 'Horticultural Trimmings'],
    dailyCapacityTonnes: 20,
    currentIntakeTonnes: 18.2,
    operatingHours: '24 Hours (Continuous Aerobic Digestion)',
    supervisor: 'Priya Nadar',
    phone: '+91 98334 22019',
    status: 'High Demand',
    recoveryRatePercent: 96.0,
    badgeColor: 'bg-amber-100 text-amber-800 border-amber-200',
  },
  {
    id: 'mrf-04',
    code: 'MRF-KANJUR-04',
    name: 'Kanjurmarg Engineered Material Recovery Hub',
    zone: 'Ward S (Kanjurmarg East)',
    address: 'Eastern Express Highway Sector, Kanjurmarg East, Mumbai 400042',
    coordinates: [19.1320, 72.9350],
    type: 'High-Volume Semi-Automated Optical Sorting MRF',
    materials: ['Corrugated Cardboard', 'Glass Cullet', 'Paper Pulp', 'Multi-Layer Packets'],
    dailyCapacityTonnes: 75,
    currentIntakeTonnes: 55.4,
    operatingHours: '05:00 AM – 11:00 PM',
    supervisor: 'Vikas Sawant (BMC Chief Chemist)',
    phone: '+91 98199 55021',
    status: 'Operational',
    recoveryRatePercent: 91.0,
    badgeColor: 'bg-purple-100 text-purple-800 border-purple-200',
  },
];

export default function RecyclingCentres() {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedMaterial, setSelectedMaterial] = useState('all');
  const [selectedFacility, setSelectedFacility] = useState(null);
  const [transferModalOpen, setTransferModalOpen] = useState(false);
  const [transferPayloadKg, setTransferPayloadKg] = useState('2500');
  const [transferVehicle, setTransferVehicle] = useState('VH-102 (Compactor Truck)');
  const [transferSuccessMsg, setTransferSuccessMsg] = useState('');
  const [transferError, setTransferError] = useState('');
  const { toast } = useToast();

  const filteredFacilities = RECYCLING_FACILITIES.filter((f) => {
    const matchesSearch =
      f.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      f.zone.toLowerCase().includes(searchTerm.toLowerCase()) ||
      f.address.toLowerCase().includes(searchTerm.toLowerCase()) ||
      f.code.toLowerCase().includes(searchTerm.toLowerCase());

    const matchesMaterial =
      selectedMaterial === 'all' ||
      f.materials.some((m) => m.toLowerCase().includes(selectedMaterial.toLowerCase()));

    return matchesSearch && matchesMaterial;
  });

  const handleScheduleTransfer = (e) => {
    e.preventDefault();
    if (!transferPayloadKg || Number(transferPayloadKg) <= 0) {
      setTransferError('Enter a positive payload weight.');
      toast({ type: 'danger', title: 'Invalid transfer', message: 'Enter a positive payload weight.' });
      return;
    }
    setTransferSuccessMsg(
      `Dispatched bulk transfer of ${transferPayloadKg} kg to ${selectedFacility.name}! Scheduled on ${transferVehicle}.`
    );
    setTransferModalOpen(false);
    setTransferError('');
    toast({ type: 'success', title: 'Transfer scheduled' });
    setTimeout(() => setTransferSuccessMsg(''), 7000);
  };

  return (
    <div className="space-y-6 pb-12 font-sans text-slate-800 max-w-6xl mx-auto">
      {/* Page Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between border-b border-slate-200 pb-5">
        <div>
          <div className="flex items-center gap-2">
            <span className="rounded-lg bg-emerald-600/10 p-2 text-emerald-800">
              <Recycle className="h-5 w-5" />
            </span>
            <h2 className="text-xl font-bold text-slate-900">
              Municipal Recycling Centres & Material Recovery Facilities (MRF)
            </h2>
          </div>
          <p className="mt-1 text-xs text-slate-500">
            Authorized recycling processors diverting segregated waste from Deonar landfill into the circular economy.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-3 py-1.5 text-xs font-bold text-emerald-900 flex items-center gap-1.5 shadow-2xs">
            <ShieldCheck className="h-4 w-4 text-emerald-700" />
            <span>BMC Circular Economy Tier-1</span>
          </div>
        </div>
      </div>

      {transferSuccessMsg && (
        <div className="rounded-xl border border-emerald-300 bg-emerald-50 p-4 text-xs font-bold text-emerald-900 flex items-center gap-2 shadow-xs animate-in fade-in">
          <CheckCircle2 className="h-5 w-5 text-emerald-600 shrink-0" />
          <span>{transferSuccessMsg}</span>
        </div>
      )}

      {filteredFacilities.length === 0 && <EmptyState title="No recycling centres found" description="Adjust your search or material filter." />}

      {/* KPI Overview Strip */}
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
          <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">
            Authorized Processing MRFs
          </span>
          <div className="mt-1 text-2xl font-black text-slate-900">4 Plants</div>
          <div className="text-[11px] font-semibold text-emerald-700 mt-0.5">100% Operational Status</div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
          <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">
            Daily Processing Capacity
          </span>
          <div className="mt-1 text-2xl font-black text-slate-900">143 T/day</div>
          <div className="text-[11px] text-slate-500 mt-0.5">Across Greater Mumbai Wards</div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
          <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">
            Today's Diverted Intake
          </span>
          <div className="mt-1 text-2xl font-black text-emerald-800">110.4 T</div>
          <div className="text-[11px] font-bold text-emerald-700 mt-0.5">77.2% Capacity Load</div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
          <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">
            Avg Circular Recovery Rate
          </span>
          <div className="mt-1 text-2xl font-black text-blue-700">92.0%</div>
          <div className="text-[11px] font-semibold text-blue-800 mt-0.5">Diverted from Landfill</div>
        </div>
      </div>

      {/* Search & Material Filter Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-200 bg-white p-3.5 shadow-xs text-xs">
        <div className="relative flex-1 min-w-[240px]">
          <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            aria-label="Search recycling centres"
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search by facility name, ward, address, or code..."
            className="w-full rounded-xl border border-slate-200 py-2 pl-9 pr-3 text-xs outline-none focus:border-emerald-600 focus:bg-slate-50/50"
          />
        </div>

        <div className="flex items-center gap-2">
          <Filter className="h-4 w-4 text-slate-400" />
          <span className="font-bold text-slate-600">Material Stream:</span>
          <select
            aria-label="Filter recycling materials"
            value={selectedMaterial}
            onChange={(e) => setSelectedMaterial(e.target.value)}
            className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 font-semibold text-slate-700 outline-none cursor-pointer"
          >
            <option value="all">All Waste Streams</option>
            <option value="plastic">Plastics & Polymers</option>
            <option value="metal">Scrap Metal & Cans</option>
            <option value="organic">Organic Compost & Biomass</option>
            <option value="paper">Cardboard & Paper</option>
            <option value="electronic">E-Waste & Batteries</option>
          </select>
        </div>
      </div>

      {/* Facility Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {filteredFacilities.map((f) => {
          const loadPercent = Math.round((f.currentIntakeTonnes / f.dailyCapacityTonnes) * 100);
          return (
            <div
              key={f.id}
              className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs hover:border-emerald-300 hover:shadow-md transition space-y-4 flex flex-col justify-between"
            >
              <div className="space-y-3">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-400">
                      {f.code} &bull; {f.zone}
                    </span>
                    <h3 className="text-base font-bold text-slate-900 mt-0.5">{f.name}</h3>
                    <div className="text-[11px] text-slate-500 flex items-center gap-1 mt-1">
                      <MapPin className="h-3.5 w-3.5 text-slate-400 shrink-0" />
                      <span>{f.address}</span>
                    </div>
                  </div>

                  <span
                    className={`rounded-full border px-2.5 py-0.5 text-[10px] font-bold shrink-0 ${f.badgeColor}`}
                  >
                    {f.status}
                  </span>
                </div>

                {/* Capacity Progress Bar */}
                <div className="rounded-xl bg-slate-50 border border-slate-100 p-3 space-y-1.5">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-semibold text-slate-600">Daily Intake Load:</span>
                    <span className="font-bold text-slate-900">
                      {f.currentIntakeTonnes} T / {f.dailyCapacityTonnes} T ({loadPercent}%)
                    </span>
                  </div>
                  <div className="h-2 w-full rounded-full bg-slate-200 overflow-hidden">
                    <div
                      className={`h-full rounded-full transition-all duration-500 ${
                        loadPercent > 85
                          ? 'bg-amber-500'
                          : loadPercent > 70
                          ? 'bg-blue-600'
                          : 'bg-emerald-600'
                      }`}
                      style={{ width: `${Math.min(loadPercent, 100)}%` }}
                    />
                  </div>
                </div>

                {/* Accepted Material Badges */}
                <div className="space-y-1.5">
                  <div className="text-[10px] font-bold uppercase tracking-wider text-slate-400">
                    Accepted Sorted Materials:
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {f.materials.map((m, idx) => (
                      <span
                        key={idx}
                        className="rounded-lg bg-emerald-50 border border-emerald-200/80 px-2 py-0.5 text-[10px] font-bold text-emerald-800"
                      >
                        {m}
                      </span>
                    ))}
                  </div>
                </div>

                {/* Supervisor & Contact */}
                <div className="grid grid-cols-2 gap-2 text-[11px] pt-1 text-slate-600 border-t border-slate-100">
                  <div className="flex items-center gap-1.5">
                    <User className="h-3.5 w-3.5 text-slate-400 shrink-0" />
                    <span className="font-semibold text-slate-800">{f.supervisor}</span>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <Phone className="h-3.5 w-3.5 text-slate-400 shrink-0" />
                    <span>{f.phone}</span>
                  </div>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex items-center gap-2 pt-2 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => {
                    setSelectedFacility(f);
                    setTransferModalOpen(true);
                  }}
                  className="flex-1 flex items-center justify-center gap-1.5 rounded-xl bg-emerald-700 hover:bg-emerald-800 py-2 text-xs font-bold text-white shadow-2xs transition cursor-pointer"
                >
                  <Send className="h-3.5 w-3.5" />
                  Dispatch Bulk Transfer
                </button>
              </div>
            </div>
          );
        })}
      </div>

      {/* Bulk Transfer Dispatch Modal */}
      {transferModalOpen && selectedFacility && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4 backdrop-blur-sm">
          <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-2xl border border-slate-200 text-slate-800">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div className="flex items-center gap-2">
                <Truck className="h-5 w-5 text-emerald-700" />
                <h3 className="text-base font-bold text-slate-900">Dispatch Bulk Transfer</h3>
              </div>
              <button
                type="button"
                onClick={() => setTransferModalOpen(false)}
                className="text-slate-400 hover:text-slate-600"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <form onSubmit={handleScheduleTransfer} className="mt-4 space-y-4 text-xs">
              <div className="rounded-xl bg-slate-50 p-3 text-slate-700 border border-slate-100">
                <div className="font-bold text-slate-900 text-sm">{selectedFacility.name}</div>
                <div className="text-[11px] text-slate-500">{selectedFacility.address}</div>
                <div className="mt-1 text-[11px] font-bold text-emerald-800">
                  Target Facility Capacity: {selectedFacility.dailyCapacityTonnes} T/day
                </div>
              </div>

              <div>
                <label className="font-semibold text-slate-700 block mb-1">Select Transfer Vehicle</label>
                <select
                  aria-label="Transfer vehicle"
                  value={transferVehicle}
                  onChange={(e) => setTransferVehicle(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-emerald-600 focus:outline-none"
                >
                  <option value="VH-102 (Compactor Truck 6T)">VH-102 (Tata Compactor Truck 6T)</option>
                  <option value="VH-103 (Medium Tipper 3.5T)">VH-103 (Medium Tipper 3.5T)</option>
                  <option value="VH-106 (Eicher Compactor 5T)">VH-106 (Eicher Pro Compactor 5T)</option>
                  <option value="MH-01-ET-2026 (Heavy Trailer 12T)">MH-01-ET-2026 (Heavy Transfer Trailer 12T)</option>
                </select>
              </div>

              <div>
                <label className="font-semibold text-slate-700 block mb-1">Payload Weight for Recycling</label>
                <div className="relative">
                  <input
                    aria-label="Transfer payload weight"
                    type="number"
                    value={transferPayloadKg}
                    onChange={(e) => setTransferPayloadKg(e.target.value)}
                    className="w-full rounded-xl border border-slate-200 p-2.5 text-xs font-bold text-slate-900 focus:border-emerald-600 focus:outline-none"
                  />
                  <span className="absolute right-3 top-2.5 text-slate-400 font-bold">kg</span>
                </div>
              </div>

              <div className="rounded-lg bg-emerald-50 p-2.5 text-[11px] text-emerald-900">
                <strong>ESG Impact:</strong> Transferring {transferPayloadKg} kg will save approx.{' '}
                {((Number(transferPayloadKg) / 1000) * 1.8).toFixed(1)} Tonnes of landfill emissions.
              </div>

              <div className="flex justify-end gap-2 pt-3 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setTransferModalOpen(false)}
                  className="rounded-xl border border-slate-200 px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="flex items-center gap-1.5 rounded-xl bg-emerald-700 hover:bg-emerald-800 px-5 py-2 text-xs font-bold text-white shadow-xs"
                >
                  <CheckCircle2 className="h-4 w-4" /> Confirm Transfer
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

import React, { useState } from 'react';
import { MapPin, Navigation, Compass, AlertCircle, CheckCircle2 } from 'lucide-react';

export default function LocationPicker({
  latitude,
  longitude,
  address,
  onLocationChange,
}) {
  const [gpsLoading, setGpsLoading] = useState(false);
  const [gpsError, setGpsError] = useState(null);

  // Request browser geolocation with user permission
  const handleCaptureGps = () => {
    if (!navigator.geolocation) {
      setGpsError('Geolocation is not supported by your browser.');
      return;
    }

    setGpsLoading(true);
    setGpsError(null);

    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setGpsLoading(false);
        const lat = parseFloat(pos.coords.latitude.toFixed(6));
        const lng = parseFloat(pos.coords.longitude.toFixed(6));
        onLocationChange({
          latitude: lat,
          longitude: lng,
          address: address || `GPS Location (${lat}, ${lng})`,
        });
      },
      (err) => {
        setGpsLoading(false);
        setGpsError(err.message || 'Unable to access your current location.');
      },
      { timeout: 10000, enableHighAccuracy: true }
    );
  };

  // Demonstration shortcut coordinates around Mumbai for evaluation
  const demoLocations = [
    { name: 'Andheri West (SV Road)', lat: 19.1136, lng: 72.8697 },
    { name: 'Bandra Kurla Complex (BKC)', lat: 19.0657, lng: 72.8687 },
    { name: 'Dadar Station Market', lat: 19.0178, lng: 72.8478 },
  ];

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <label className="block text-xs font-semibold text-slate-700 tracking-wide uppercase">
          Incident Location <span className="text-red-500">*</span>
        </label>
        <button
          type="button"
          onClick={handleCaptureGps}
          disabled={gpsLoading}
          className="inline-flex items-center space-x-1.5 text-xs font-semibold px-2.5 py-1 rounded-lg bg-emerald-50 text-emerald-700 hover:bg-emerald-100 border border-emerald-200 transition"
        >
          <Navigation className={`w-3.5 h-3.5 ${gpsLoading ? 'animate-spin' : ''}`} />
          <span>{gpsLoading ? 'Detecting GPS...' : 'Use Current GPS'}</span>
        </button>
      </div>

      {gpsError && (
        <div className="flex items-center space-x-1.5 p-2.5 bg-amber-50 border border-amber-200 rounded-lg text-xs text-amber-800">
          <AlertCircle className="w-4 h-4 flex-shrink-0 text-amber-600" />
          <span>{gpsError} You can enter coordinates or select a demo point below.</span>
        </div>
      )}

      {/* Lat / Long Coordinates Input */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div>
          <label className="block text-[11px] font-medium text-slate-500 mb-1">
            Latitude (-90 to 90)
          </label>
          <div className="relative">
            <input
              aria-label="Latitude"
              type="number"
              step="any"
              value={latitude ?? ''}
              onChange={(e) =>
                onLocationChange({
                  latitude: parseFloat(e.target.value) || 0,
                  longitude,
                  address,
                })
              }
              placeholder="e.g. 19.1136"
              required
              className="w-full text-xs px-3 py-2 border border-slate-300 rounded-lg focus:ring-1 focus:ring-emerald-500 focus:border-emerald-500 bg-white"
            />
            <Compass className="w-4 h-4 text-slate-400 absolute right-2.5 top-2.5 pointer-events-none" />
          </div>
        </div>

        <div>
          <label className="block text-[11px] font-medium text-slate-500 mb-1">
            Longitude (-180 to 180)
          </label>
          <div className="relative">
            <input
              aria-label="Longitude"
              type="number"
              step="any"
              value={longitude ?? ''}
              onChange={(e) =>
                onLocationChange({
                  latitude,
                  longitude: parseFloat(e.target.value) || 0,
                  address,
                })
              }
              placeholder="e.g. 72.8697"
              required
              className="w-full text-xs px-3 py-2 border border-slate-300 rounded-lg focus:ring-1 focus:ring-emerald-500 focus:border-emerald-500 bg-white"
            />
            <Compass className="w-4 h-4 text-slate-400 absolute right-2.5 top-2.5 pointer-events-none" />
          </div>
        </div>
      </div>

      {/* Address / Landmark */}
      <div>
        <label className="block text-[11px] font-medium text-slate-500 mb-1">
          Street Address / Landmark
        </label>
        <div className="relative">
          <input
            aria-label="Location address"
            type="text"
            value={address ?? ''}
            onChange={(e) =>
              onLocationChange({
                latitude,
                longitude,
                address: e.target.value,
              })
            }
            placeholder="e.g. Near Bus Stand, SV Road, Andheri West"
            className="w-full text-xs pl-8 pr-3 py-2 border border-slate-300 rounded-lg focus:ring-1 focus:ring-emerald-500 focus:border-emerald-500 bg-white"
          />
          <MapPin className="w-4 h-4 text-slate-400 absolute left-2.5 top-2.5 pointer-events-none" />
        </div>
      </div>

      {/* Quick Demonstration Points */}
      <div className="pt-1">
        <span className="text-[11px] font-medium text-slate-400 block mb-1.5">
          Or pick an evaluation demo location:
        </span>
        <div className="flex flex-wrap gap-1.5">
          {demoLocations.map((loc) => {
            const isSelected = latitude === loc.lat && longitude === loc.lng;
            return (
              <button
                key={loc.name}
                type="button"
                onClick={() =>
                  onLocationChange({
                    latitude: loc.lat,
                    longitude: loc.lng,
                    address: loc.name,
                  })
                }
                className={`text-[11px] px-2.5 py-1 rounded-md border transition flex items-center space-x-1 ${
                  isSelected
                    ? 'bg-emerald-600 text-white border-emerald-600 shadow-sm'
                    : 'bg-white text-slate-600 border-slate-200 hover:border-emerald-300'
                }`}
              >
                {isSelected && <CheckCircle2 className="w-3 h-3 mr-0.5" />}
                <span>{loc.name}</span>
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}


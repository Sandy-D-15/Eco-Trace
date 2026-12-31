import { useEffect, useState } from 'react';
import authService from '../services/authService';
import trackingService from '../services/trackingService';

export function useFleetLiveData(setRoutesState) {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [retryKey, setRetryKey] = useState(0);
  const [fleetData, setFleetData] = useState([]);

  useEffect(() => {
    const token = authService.getToken();
    if (!token) {
      setLoading(false);
      setError('Authentication is required for live fleet updates.');
      return undefined;
    }

    let socket;
    try {
      socket = trackingService.connectTrackingSocket(token);
      socket.on('connect', () => socket.emit('authenticate', { token }));
      socket.on('vehicle_location_update', (data) => {
        if (!data?.latitude || !data?.longitude) return;
        setFleetData((current) => current.map((vehicle) => (
          vehicle.registration_number === data.vehicle_registration
            ? {
                ...vehicle,
                current_latitude: data.latitude,
                current_longitude: data.longitude,
                last_location_update: data.timestamp,
                status: data.status || vehicle.status,
              }
            : vehicle
        )));
        setRoutesState((current) => current.map((route) => (
          route.vehicleId === data.vehicle_registration || route.vehicleId === `VH-${data.vehicle_id}`
            ? { ...route, vehiclePosition: [data.latitude, data.longitude], speed: data.speed || route.speed }
            : route
        )));
      });
      socket.on('connect_error', () => setError('Live tracking connection failed.'));
    } catch (requestError) {
      setError(requestError.message || 'Live tracking connection failed.');
    }

    return () => {
      if (socket) socket.disconnect();
    };
  }, [setRoutesState]);

  useEffect(() => {
    let active = true;
    const load = async () => {
      setLoading(true);
      setError('');
      try {
        const fleet = await trackingService.getLiveFleet();
        if (active) setFleetData(fleet);
        if (active) setError('');
      } catch (requestError) {
        if (active) setError(requestError.response?.data?.message || requestError.message || 'Live fleet data could not be loaded.');
      } finally {
        if (active) setLoading(false);
      }
    };
    load();
    return () => {
      active = false;
    };
  }, [retryKey]);

  return { loading, error, fleetData, retry: () => setRetryKey((current) => current + 1) };
}

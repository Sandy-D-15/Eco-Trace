import { useCallback, useEffect, useState } from 'react';
import operationsService from '../services/operationsService';
import routeService from '../services/routeService';

export function useRoutePlanningData({ selectedVehicleId, setSelectedVehicleId, setSelectedTaskIds }) {
  const [vehicles, setVehicles] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [workers, setWorkers] = useState([]);
  const [savedRoutes, setSavedRoutes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadData = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [vehicleList, taskList, workerList, routesList] = await Promise.all([
        operationsService.getVehicles({ status: 'all', per_page: 50 }),
        operationsService.getCollections({ status: 'all', per_page: 100 }),
        operationsService.getAvailableWorkers(),
        routeService.listRoutes(),
      ]);
      const vehicleItems = Array.isArray(vehicleList) ? vehicleList : vehicleList?.vehicles || [];
      const allTasks = Array.isArray(taskList) ? taskList : taskList?.requests || taskList?.collections || [];
      const eligible = allTasks.filter((task) => !task.status || ['Pending Assignment', 'Queued', 'Scheduled', 'Assigned'].includes(task.status));
      setVehicles(vehicleItems);
      setTasks(eligible);
      setWorkers(Array.isArray(workerList) ? workerList : workerList?.workers || []);
      setSavedRoutes(Array.isArray(routesList) ? routesList : routesList?.routes || []);
      if (vehicleItems.length > 0 && !selectedVehicleId) setSelectedVehicleId(vehicleItems[0].id);
      if (eligible.length > 0) setSelectedTaskIds((current) => current.length === 0 ? eligible.map((task) => task.id) : current);
    } catch (requestError) {
      setError(requestError.response?.data?.message || requestError.message || 'Failed to load route planning prerequisites.');
    } finally {
      setLoading(false);
    }
  }, [selectedVehicleId, setSelectedTaskIds, setSelectedVehicleId]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  return { vehicles, tasks, workers, savedRoutes, loading, error, setError, loadData };
}

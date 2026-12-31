import React, { lazy, Suspense, useState } from 'react';
import { ChevronRight } from 'lucide-react';
import Sidebar from '../components/admin/Sidebar';
import Topbar from '../components/admin/Topbar';
import authService from '../services/authService';

const AdminDashboard = lazy(() => import('../pages/admin/AdminDashboard'));
const ReportsManagement = lazy(() => import('../pages/admin/ReportsManagement'));
const DuplicateReports = lazy(() => import('../pages/admin/DuplicateReports'));
const ReportMap = lazy(() => import('../pages/admin/ReportMap'));
const ActivityLogs = lazy(() => import('../pages/admin/ActivityLogs'));
const CollectionManagement = lazy(() => import('../pages/admin/CollectionManagement'));
const WorkerManagement = lazy(() => import('../pages/admin/WorkerManagement'));
const VehicleManagement = lazy(() => import('../pages/admin/VehicleManagement'));
const FleetTracking = lazy(() => import('../pages/admin/FleetTracking'));
const RouteOptimization = lazy(() => import('../pages/admin/RouteOptimization'));
const QrManagement = lazy(() => import('../pages/admin/QrManagement'));
const Analytics = lazy(() => import('../pages/admin/Analytics'));
const HotspotMap = lazy(() => import('../pages/admin/HotspotMap'));
const MunicipalSettings = lazy(() => import('../pages/admin/MunicipalSettings'));
const RecyclingCentres = lazy(() => import('../pages/admin/RecyclingCentres'));

const pageTitles = {
  overview: 'Municipal overview',
  reports: 'Waste report management',
  duplicates: 'Duplicate report review',
  map: 'Report location map',
  activity: 'Report activity log',
  collection: 'Collection management',
  workers: 'Workers',
  vehicles: 'Vehicles',
  tracking: 'Live fleet tracking',
  routes: 'Route optimization',
  qrcodes: 'QR code management & verification',
  centres: 'Recycling centres',
  analytics: 'Municipal waste analytics',
  hotspots: 'Waste hotspots & AI predictions',
  settings: 'Settings',
};

export default function AdminLayout({ user, onLogout, onSwitchRole, theme, onToggleTheme }) {
  const [activePage, setActivePage] = useState('overview');
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [reportSearch, setReportSearch] = useState('');
  const [selectedReportId, setSelectedReportId] = useState(null);

  const navigate = (page) => {
    setSelectedReportId(null);
    setActivePage(page);
  };

  const globalSearch = (query) => {
    setReportSearch(query);
    navigate('reports');
  };

  const content = () => {
    if (activePage === 'overview') {
      return (
        <AdminDashboard
          onNavigate={navigate}
          onViewReport={(id) => {
            setSelectedReportId(id);
            setActivePage('reports');
          }}
        />
      );
    }
    if (activePage === 'reports') {
      return (
        <ReportsManagement
          initialSearch={reportSearch}
          selectedReportId={selectedReportId}
          onViewReport={setSelectedReportId}
          onBack={() => setSelectedReportId(null)}
          onNavigate={navigate}
        />
      );
    }
    if (activePage === 'duplicates') return <DuplicateReports />;
    if (activePage === 'map') {
      return <ReportMap onViewReport={(id) => {
        setSelectedReportId(id);
        setActivePage('reports');
      }} />;
    }
    if (activePage === 'activity') return <ActivityLogs onViewReport={(id) => {
      setSelectedReportId(id);
      setActivePage('reports');
    }} />;
    if (activePage === 'collection') return <CollectionManagement />;
    if (activePage === 'workers') return <WorkerManagement />;
    if (activePage === 'vehicles') return <VehicleManagement />;
    if (activePage === 'tracking') return <FleetTracking user={user} onSwitchRole={onSwitchRole} />;
    if (activePage === 'routes') return <RouteOptimization />;
    if (activePage === 'qrcodes') return <QrManagement />;
    if (activePage === 'analytics') return <Analytics />;
    if (activePage === 'hotspots') return <HotspotMap />;
    if (activePage === 'centres') return <RecyclingCentres />;
    if (activePage === 'settings') return <MunicipalSettings />;
    return null;
  };

  const logout = () => {
    authService.logout();
    onLogout();
  };

  return (
    <div className="admin-workspace min-h-screen bg-[#f4f6f1] text-stone-700 dark:bg-[#0b1220] dark:text-neutral-200 lg:flex">
      <Sidebar
        activePage={activePage}
        onNavigate={navigate}
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />
      <div className="min-w-0 flex-1 flex flex-col">
        <Topbar
          title={pageTitles[activePage] || 'Municipal console'}
          user={user}
          onMenu={() => setSidebarOpen(true)}
          onSearch={globalSearch}
          onLogout={logout}
          onSwitchRole={onSwitchRole}
          theme={theme}
          onToggleTheme={onToggleTheme}
        />
        <main className={`mx-auto w-full flex-1 ${activePage === 'tracking' ? 'max-w-[1920px] px-3 py-3 sm:px-4 lg:px-5' : 'max-w-[1600px] px-4 py-6 sm:px-6 lg:px-8 lg:py-8'}`}>
          <nav aria-label="Breadcrumb" className="mb-5 flex items-center gap-1 text-xs text-neutral-500 dark:text-neutral-400">
            <button type="button" onClick={() => navigate('overview')} className="font-medium hover:text-primary-700 dark:hover:text-primary-300">Municipal operations</button>
            <ChevronRight className="h-3.5 w-3.5" />
            <span className="font-semibold text-neutral-800 dark:text-neutral-200">{pageTitles[activePage] || 'Municipal console'}</span>
          </nav>
          <Suspense fallback={<div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">Loading admin workspace…</div>}>
            {content()}
          </Suspense>
        </main>
        <footer className="border-t border-neutral-200 bg-white px-6 py-3 text-center text-[10px] text-neutral-500 dark:border-neutral-800 dark:bg-neutral-950 dark:text-neutral-400">
          EcoTrace municipal operations · Data shown from the report database
        </footer>
      </div>
    </div>
  );
}

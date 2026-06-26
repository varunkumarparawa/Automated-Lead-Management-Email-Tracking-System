import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { RefreshCw, LayoutDashboard, Loader2, AlertCircle } from 'lucide-react';
import StatsCards from './StatsCards';
import Charts from './Charts';
import LeadTable from './LeadTable';
import ActivityFeed from './ActivityFeed';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [leads, setLeads] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [refreshing, setRefreshing] = useState(false);

  const fetchData = async (isManual = false) => {
    if (isManual) setRefreshing(true);
    try {
      const [statsRes, leadsRes] = await Promise.all([
        axios.get(`${API_BASE}/api/dashboard`),
        axios.get(`${API_BASE}/api/leads`)
      ]);
      setStats(statsRes.data);
      setLeads(leadsRes.data);
      setError('');
    } catch (err) {
      console.error(err);
      setError('Unable to load dashboard data. Check backend connection.');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    fetchData();

    // Set up auto-polling every 8 seconds to reflect tracking events instantly!
    const interval = setInterval(() => {
      fetchData();
    }, 8000);

    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[400px] gap-3">
        <Loader2 className="animate-spin text-indigo-500" size={36} />
        <p className="text-slate-400 text-sm">Compiling dashboard analytics...</p>
      </div>
    );
  }

  if (error && !stats) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[400px] max-w-md mx-auto text-center gap-4">
        <div className="p-3 bg-red-500/10 border border-red-500/20 rounded-full text-red-400">
          <AlertCircle size={32} />
        </div>
        <div>
          <h3 className="text-lg font-bold text-white">Connection Error</h3>
          <p className="text-slate-400 text-sm mt-1">{error}</p>
        </div>
        <button
          onClick={() => { setLoading(true); fetchData(); }}
          className="px-5 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-sm font-semibold transition-colors cursor-pointer"
        >
          Try Reconnecting
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-fade-in pb-12">
      {/* Dashboard Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h2 className="text-2xl font-extrabold tracking-tight text-white flex items-center gap-2.5">
            <LayoutDashboard className="text-indigo-500" size={24} />
            <span>Analytics Control Center</span>
          </h2>
          <p className="text-slate-400 text-sm mt-1">
            Monitor incoming leads, categorization, and dispatch conversion.
          </p>
        </div>

        <button
          onClick={() => fetchData(true)}
          disabled={refreshing}
          className="inline-flex items-center gap-2 px-4 py-2 text-xs font-semibold text-slate-300 bg-slate-900 border border-slate-800 hover:border-slate-700 rounded-lg cursor-pointer transition-colors disabled:opacity-50"
        >
          <RefreshCw size={14} className={refreshing ? 'animate-spin' : ''} />
          <span>{refreshing ? 'Refreshing...' : 'Refresh'}</span>
        </button>
      </div>

      {/* Stats Cards Section */}
      {stats && <StatsCards stats={stats} />}

      {/* Chart Visualizations Section */}
      {stats && <Charts stats={stats} />}

      {/* Lead Grid details */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="xl:col-span-2">
          <LeadTable leads={leads} />
        </div>
        <div>
          {stats && <ActivityFeed activity={stats.recent_activity} />}
        </div>
      </div>
    </div>
  );
}

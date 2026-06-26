import React, { useState } from 'react';
import { Mail, BarChart3, Edit3, ShieldAlert } from 'lucide-react';
import Dashboard from './components/Dashboard';
import LeadForm from './components/LeadForm';

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard'); // 'dashboard' or 'form'

  return (
    <div className="min-h-screen bg-slate-950 flex flex-col">
      {/* Top Navigation Bar */}
      <header className="sticky top-0 z-50 bg-slate-950/80 backdrop-blur-md border-b border-slate-900 px-6 py-4">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          
          {/* Logo / Title */}
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-lg bg-gradient-to-tr from-indigo-600 to-violet-600 text-white shadow-lg shadow-indigo-500/30">
              <Mail size={18} />
            </div>
            <span className="text-lg font-black tracking-tight text-white">
              Lead<span className="text-indigo-500">Sphere</span>
            </span>
            <span className="hidden sm:inline-flex items-center px-2 py-0.5 rounded text-xxs font-semibold bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
              v1.0.0
            </span>
          </div>

          {/* Navigation Tabs */}
          <nav className="flex items-center bg-slate-900/60 p-1 rounded-xl border border-slate-800/80">
            <button
              onClick={() => setActiveTab('dashboard')}
              className={`flex items-center gap-2 px-4 py-2 text-xs font-bold rounded-lg transition-all duration-200 cursor-pointer ${
                activeTab === 'dashboard'
                  ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/10'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <BarChart3 size={14} />
              <span>Dashboard</span>
            </button>
            <button
              onClick={() => setActiveTab('form')}
              className={`flex items-center gap-2 px-4 py-2 text-xs font-bold rounded-lg transition-all duration-200 cursor-pointer ${
                activeTab === 'form'
                  ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/10'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <Edit3 size={14} />
              <span>Submit Lead</span>
            </button>
          </nav>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-6 pt-8 pb-12">
        {activeTab === 'dashboard' ? (
          <Dashboard />
        ) : (
          <div className="py-8">
            <LeadForm />
          </div>
        )}
      </main>

      {/* Page Footer */}
      <footer className="bg-slate-950 border-t border-slate-900 py-6 text-center text-xs text-slate-600">
        <div className="max-w-7xl mx-auto px-6 flex flex-col sm:flex-row items-center justify-between gap-4">
          <p>&copy; 2026 LeadSphere Tracking System. All rights reserved.</p>
          <div className="flex items-center gap-1.5 text-slate-500 hover:text-slate-400 cursor-pointer">
            <ShieldAlert size={12} />
            <span>Developer Sandbox / Local Environment</span>
          </div>
        </div>
      </footer>
    </div>
  );
}

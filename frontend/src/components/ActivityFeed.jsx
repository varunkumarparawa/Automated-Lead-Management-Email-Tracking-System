import React from 'react';
import { UserPlus, Send, MailOpen, MousePointerClick, Activity } from 'lucide-react';

export default function ActivityFeed({ activity }) {
  const getActivityIcon = (type) => {
    switch (type) {
      case 'lead_submission':
        return {
          icon: UserPlus,
          bgColor: 'bg-blue-500/10',
          textColor: 'text-blue-400',
          borderColor: 'border-blue-500/20'
        };
      case 'email_sent':
        return {
          icon: Send,
          bgColor: 'bg-violet-500/10',
          textColor: 'text-violet-400',
          borderColor: 'border-violet-500/20'
        };
      case 'email_opened':
        return {
          icon: MailOpen,
          bgColor: 'bg-emerald-500/10',
          textColor: 'text-emerald-400',
          borderColor: 'border-emerald-500/20'
        };
      case 'link_clicked':
        return {
          icon: MousePointerClick,
          bgColor: 'bg-rose-500/10',
          textColor: 'text-rose-400',
          borderColor: 'border-rose-500/20'
        };
      default:
        return {
          icon: Activity,
          bgColor: 'bg-slate-500/10',
          textColor: 'text-slate-400',
          borderColor: 'border-slate-500/20'
        };
    }
  };

  const formatTime = (isoStr) => {
    if (!isoStr) return '';
    const date = new Date(isoStr);
    
    // Relative time helper (very clean!)
    const diffMs = new Date() - date;
    const diffSec = Math.floor(diffMs / 1000);
    const diffMin = Math.floor(diffSec / 60);
    const diffHr = Math.floor(diffMin / 60);
    
    if (diffSec < 60) return 'Just now';
    if (diffMin < 60) return `${diffMin}m ago`;
    if (diffHr < 24) return `${diffHr}h ago`;
    
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  return (
    <div className="bg-slate-900/40 border border-slate-800/80 rounded-2xl p-6 shadow-xl h-full flex flex-col animate-fade-in">
      <div className="mb-6">
        <h3 className="text-lg font-bold text-white tracking-tight flex items-center gap-2">
          <span>Activity Log</span>
          <span className="w-2 h-2 rounded-full bg-indigo-500 animate-pulse" />
        </h3>
        <p className="text-slate-400 text-xs mt-0.5">Real-time trace of leads submission, email delivery, and user actions.</p>
      </div>

      {activity.length === 0 ? (
        <div className="flex-1 flex flex-col items-center justify-center py-8 text-center text-slate-500 text-sm border border-dashed border-slate-800/60 rounded-xl">
          <Activity className="text-slate-600 mb-2 animate-pulse-slow" size={24} />
          <span>Waiting for activity...</span>
        </div>
      ) : (
        <div className="flex-1 overflow-y-auto max-h-[460px] pr-2">
          <div className="relative border-l border-slate-800 ml-4 pl-6 space-y-6 py-2">
            {activity.map((item, idx) => {
              const config = getActivityIcon(item.type);
              const Icon = config.icon;
              return (
                <div key={item.id || idx} className="relative group">
                  {/* Marker Node */}
                  <div className={`absolute -left-[35px] top-0.5 p-1.5 rounded-full border ${config.bgColor} ${config.textColor} ${config.borderColor} transition-transform duration-300 group-hover:scale-110`}>
                    <Icon size={12} />
                  </div>
                  
                  <div className="flex flex-col">
                    <span className="text-sm font-semibold text-slate-200">
                      {item.description}
                    </span>
                    <span className="text-xs text-slate-500 mt-1">
                      {formatTime(item.timestamp)}
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}

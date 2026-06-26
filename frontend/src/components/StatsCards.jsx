import React from 'react';
import { Users, Send, MailOpen, MousePointerClick } from 'lucide-react';

export default function StatsCards({ stats }) {
  const cards = [
    {
      title: 'Total Leads',
      value: stats.total_leads,
      description: 'Acquired lead profiles',
      icon: Users,
      color: 'from-blue-600 to-indigo-600',
      textColor: 'text-blue-400',
      bgColor: 'bg-blue-500/10'
    },
    {
      title: 'Emails Sent',
      value: stats.total_emails_sent,
      description: 'Auto-responders dispatched',
      icon: Send,
      color: 'from-violet-600 to-purple-600',
      textColor: 'text-violet-400',
      bgColor: 'bg-violet-500/10'
    },
    {
      title: 'Emails Opened',
      value: stats.total_emails_opened,
      description: `Open Rate: ${stats.open_rate}%`,
      icon: MailOpen,
      color: 'from-emerald-600 to-teal-600',
      textColor: 'text-emerald-400',
      bgColor: 'bg-emerald-500/10',
      rate: stats.open_rate
    },
    {
      title: 'Link Clicks',
      value: stats.total_link_clicks,
      description: `Click-Through Rate: ${stats.click_rate}%`,
      icon: MousePointerClick,
      color: 'from-rose-600 to-pink-600',
      textColor: 'text-rose-400',
      bgColor: 'bg-rose-500/10',
      rate: stats.click_rate
    }
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 animate-fade-in">
      {cards.map((card, idx) => {
        const Icon = card.icon;
        return (
          <div
            key={idx}
            className="relative overflow-hidden bg-slate-900/50 border border-slate-800/80 rounded-2xl p-6 transition-all duration-300 hover:border-slate-700/80 hover:translate-y-[-2px] group"
          >
            {/* Top color border */}
            <div className={`absolute top-0 left-0 right-0 h-1.5 bg-gradient-to-r ${card.color}`} />
            
            <div className="flex items-center justify-between mb-4">
              <span className="text-slate-400 text-xs font-semibold uppercase tracking-wider">
                {card.title}
              </span>
              <div className={`p-2.5 rounded-xl ${card.bgColor} ${card.textColor} transition-colors group-hover:scale-110 duration-300`}>
                <Icon size={20} />
              </div>
            </div>

            <div className="flex items-baseline gap-2">
              <span className="text-3xl font-extrabold text-white tracking-tight">
                {card.value.toLocaleString()}
              </span>
            </div>

            <div className="mt-3 flex items-center justify-between">
              <span className="text-slate-400 text-xs font-medium">
                {card.description}
              </span>
              {card.rate !== undefined && (
                <div className="w-16 bg-slate-800 rounded-full h-1.5 overflow-hidden">
                  <div 
                    className={`h-full bg-gradient-to-r ${card.color}`}
                    style={{ width: `${Math.min(card.rate, 100)}%` }}
                  />
                </div>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}

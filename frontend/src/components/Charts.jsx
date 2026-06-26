import React from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  PointElement,
  LineElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';
import { Bar, Line, Pie } from 'react-chartjs-2';

// Register ChartJS modules
ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  PointElement,
  LineElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

export default function Charts({ stats }) {
  // ChartJS Grid / Options Defaults
  const commonOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'bottom',
        labels: {
          color: '#94a3b8',
          font: { family: 'Inter', size: 11 },
          padding: 15,
          usePointStyle: true,
          boxWidth: 8
        }
      },
      tooltip: {
        backgroundColor: '#1e293b',
        titleColor: '#f1f5f9',
        bodyColor: '#cbd5e1',
        borderColor: '#334155',
        borderWidth: 1,
        padding: 10,
        boxPadding: 4,
        bodyFont: { family: 'Inter' },
        titleFont: { family: 'Inter', weight: 'bold' }
      }
    },
    scales: {
      x: {
        grid: { color: 'rgba(51, 65, 85, 0.25)', drawBorder: false },
        ticks: { color: '#64748b', font: { family: 'Inter', size: 10 } }
      },
      y: {
        grid: { color: 'rgba(51, 65, 85, 0.25)', drawBorder: false },
        ticks: { color: '#64748b', font: { family: 'Inter', size: 10 }, precision: 0 }
      }
    }
  };

  // 1. Line Chart Data (Timeline stats)
  const timelineDates = stats.timeline_data.map(d => {
    // Format YYYY-MM-DD to Mon DD
    const [_, month, day] = d.date.split('-');
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    return `${months[parseInt(month) - 1]} ${day}`;
  });

  const lineData = {
    labels: timelineDates,
    datasets: [
      {
        label: 'Leads Ingested',
        data: stats.timeline_data.map(d => d.leads),
        borderColor: '#3b82f6',
        backgroundColor: 'rgba(59, 130, 246, 0.05)',
        tension: 0.35,
        fill: true,
        borderWidth: 2,
        pointBackgroundColor: '#3b82f6',
        pointHoverRadius: 6
      },
      {
        label: 'Emails Opened',
        data: stats.timeline_data.map(d => d.opens),
        borderColor: '#10b981',
        backgroundColor: 'rgba(16, 185, 129, 0.05)',
        tension: 0.35,
        fill: true,
        borderWidth: 2,
        pointBackgroundColor: '#10b981',
        pointHoverRadius: 6
      },
      {
        label: 'Link Clicks',
        data: stats.timeline_data.map(d => d.clicks),
        borderColor: '#f43f5e',
        backgroundColor: 'rgba(244, 63, 94, 0.05)',
        tension: 0.35,
        fill: true,
        borderWidth: 2,
        pointBackgroundColor: '#f43f5e',
        pointHoverRadius: 6
      }
    ]
  };

  // 2. Bar Chart Data (AI Categories)
  const categoryLabels = ["AI Automation", "Web Development", "Business Software", "Data Analytics", "General Inquiry"];
  const categoryDataValues = categoryLabels.map(label => stats.category_counts[label] || 0);

  const barData = {
    labels: categoryLabels,
    datasets: [
      {
        label: 'Leads Count',
        data: categoryDataValues,
        backgroundColor: [
          'rgba(99, 102, 241, 0.85)', // Indigo
          'rgba(59, 130, 246, 0.85)', // Blue
          'rgba(147, 51, 234, 0.85)', // Purple
          'rgba(236, 72, 153, 0.85)', // Pink
          'rgba(100, 116, 139, 0.85)' // Slate
        ],
        borderRadius: 6,
        borderWidth: 0,
        maxBarThickness: 32
      }
    ]
  };

  const barOptions = {
    ...commonOptions,
    plugins: {
      ...commonOptions.plugins,
      legend: { display: false } // Legend not needed for single-dataset bar
    }
  };

  // 3. Pie Chart Data (Engagement Funnel)
  const unopened = Math.max(0, stats.total_emails_sent - stats.total_emails_opened);
  const openedNoClick = Math.max(0, stats.total_emails_opened - stats.total_link_clicks);
  const clicked = stats.total_link_clicks;

  const pieData = {
    labels: ['Unopened', 'Opened (No Click)', 'Clicked Link'],
    datasets: [
      {
        data: [unopened, openedNoClick, clicked],
        backgroundColor: [
          'rgba(148, 163, 184, 0.7)',  // Slate
          'rgba(16, 185, 129, 0.8)',  // Emerald
          'rgba(244, 63, 94, 0.9)'    // Rose
        ],
        borderColor: 'rgba(15, 23, 42, 1)',
        borderWidth: 2
      }
    ]
  };

  const pieOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'right',
        labels: {
          color: '#94a3b8',
          font: { family: 'Inter', size: 11 },
          usePointStyle: true,
          boxWidth: 8
        }
      },
      tooltip: commonOptions.plugins.tooltip
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 animate-fade-in">
      {/* 1. Timeline Chart */}
      <div className="lg:col-span-2 bg-slate-900/40 border border-slate-800/80 rounded-2xl p-6 h-[340px] flex flex-col">
        <h3 className="text-sm font-semibold text-slate-200 mb-4 uppercase tracking-wider">
          Performance Timeline (Last 7 Days)
        </h3>
        <div className="flex-1 relative min-h-0">
          <Line data={lineData} options={commonOptions} />
        </div>
      </div>

      {/* 2. Engagement Funnel */}
      <div className="bg-slate-900/40 border border-slate-800/80 rounded-2xl p-6 h-[340px] flex flex-col">
        <h3 className="text-sm font-semibold text-slate-200 mb-4 uppercase tracking-wider">
          Email Engagement Funnel
        </h3>
        <div className="flex-1 relative min-h-0">
          {stats.total_emails_sent === 0 ? (
            <div className="h-full flex items-center justify-center text-slate-500 text-sm">
              No emails sent yet
            </div>
          ) : (
            <Pie data={pieData} options={pieOptions} />
          )}
        </div>
      </div>

      {/* 3. Category Breakdown */}
      <div className="lg:col-span-3 bg-slate-900/40 border border-slate-800/80 rounded-2xl p-6 h-[320px] flex flex-col">
        <h3 className="text-sm font-semibold text-slate-200 mb-4 uppercase tracking-wider">
          Lead Category Distribution (AI Categorization)
        </h3>
        <div className="flex-1 relative min-h-0">
          <Bar data={barData} options={barOptions} />
        </div>
      </div>
    </div>
  );
}

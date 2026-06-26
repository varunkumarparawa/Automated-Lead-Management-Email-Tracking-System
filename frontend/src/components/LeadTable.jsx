import React, { useState } from 'react';
import { Search, ChevronDown, ChevronUp, Calendar, Building, Mail, Phone, MessageSquare, Clipboard } from 'lucide-react';

export default function LeadTable({ leads }) {
  const [searchQuery, setSearchQuery] = useState('');
  const [expandedLeadId, setExpandedLeadId] = useState(null);

  const getCategoryColor = (category) => {
    switch (category) {
      case 'AI Automation':
        return 'bg-indigo-500/10 text-indigo-400 border-indigo-500/20';
      case 'Web Development':
        return 'bg-blue-500/10 text-blue-400 border-blue-500/20';
      case 'Business Software':
        return 'bg-purple-500/10 text-purple-400 border-purple-500/20';
      case 'Data Analytics':
        return 'bg-pink-500/10 text-pink-400 border-pink-500/20';
      default:
        return 'bg-slate-500/10 text-slate-400 border-slate-500/20';
    }
  };

  const filteredLeads = leads.filter(lead => {
    const query = searchQuery.toLowerCase();
    return (
      lead.full_name.toLowerCase().includes(query) ||
      lead.email.toLowerCase().includes(query) ||
      lead.phone.toLowerCase().includes(query) ||
      (lead.company && lead.company.toLowerCase().includes(query)) ||
      (lead.category && lead.category.toLowerCase().includes(query)) ||
      lead.requirement.toLowerCase().includes(query)
    );
  });

  const toggleExpand = (id) => {
    setExpandedLeadId(expandedLeadId === id ? null : id);
  };

  const formatDate = (isoStr) => {
    if (!isoStr) return '';
    const date = new Date(isoStr);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  return (
    <div className="bg-slate-900/40 border border-slate-800/80 rounded-2xl p-6 shadow-xl animate-fade-in">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-6">
        <div>
          <h3 className="text-lg font-bold text-white tracking-tight">Leads Registry</h3>
          <p className="text-slate-400 text-xs mt-0.5">List of all captured lead profiles, requirements, and AI categories.</p>
        </div>
        
        {/* Search Input */}
        <div className="relative max-w-sm w-full">
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-500">
            <Search size={16} />
          </div>
          <input
            type="text"
            placeholder="Search leads..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-9 pr-4 py-2 text-sm text-slate-100 placeholder-slate-600 focus:outline-none focus:border-indigo-500 transition-colors"
          />
        </div>
      </div>

      {filteredLeads.length === 0 ? (
        <div className="text-center py-12 border border-dashed border-slate-800/60 rounded-xl">
          <Clipboard className="mx-auto text-slate-600 mb-3" size={32} />
          <p className="text-slate-400 text-sm">No leads match your search criteria.</p>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-left">
            <thead>
              <tr className="border-b border-slate-800/80 text-xs font-semibold text-slate-400 uppercase tracking-wider">
                <th className="pb-3.5 pl-4">Full Name</th>
                <th className="pb-3.5">Company</th>
                <th className="pb-3.5">Contact Details</th>
                <th className="pb-3.5">AI Category</th>
                <th className="pb-3.5">Submitted</th>
                <th className="pb-3.5 pr-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/40 text-sm">
              {filteredLeads.map((lead) => {
                const isExpanded = expandedLeadId === lead.id;
                return (
                  <React.Fragment key={lead.id}>
                    <tr className="hover:bg-slate-800/20 transition-colors group">
                      <td className="py-4 pl-4 font-semibold text-white">
                        {lead.full_name}
                      </td>
                      <td className="py-4 text-slate-300">
                        {lead.company ? (
                          <div className="flex items-center gap-1.5">
                            <Building size={14} className="text-slate-500" />
                            <span>{lead.company}</span>
                          </div>
                        ) : (
                          <span className="text-slate-600 italic">None</span>
                        )}
                      </td>
                      <td className="py-4">
                        <div className="flex flex-col gap-0.5 text-xs text-slate-400">
                          <span className="flex items-center gap-1">
                            <Mail size={12} className="text-slate-500" /> {lead.email}
                          </span>
                          <span className="flex items-center gap-1">
                            <Phone size={12} className="text-slate-500" /> {lead.phone}
                          </span>
                        </div>
                      </td>
                      <td className="py-4">
                        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${getCategoryColor(lead.category)}`}>
                          {lead.category || 'General Inquiry'}
                        </span>
                      </td>
                      <td className="py-4 text-slate-400 text-xs">
                        <span className="flex items-center gap-1">
                          <Calendar size={12} className="text-slate-500" />
                          {formatDate(lead.created_at)}
                        </span>
                      </td>
                      <td className="py-4 pr-4 text-right">
                        <button
                          onClick={() => toggleExpand(lead.id)}
                          className="inline-flex items-center gap-1 px-3 py-1.5 text-xs font-semibold text-slate-300 bg-slate-800 hover:bg-slate-700/80 rounded-md transition-colors cursor-pointer"
                        >
                          <span>{isExpanded ? 'Hide Msg' : 'View Msg'}</span>
                          {isExpanded ? <ChevronUp size={12} /> : <ChevronDown size={12} />}
                        </button>
                      </td>
                    </tr>
                    
                    {/* Collapsible Requirement Detail Panel */}
                    {isExpanded && (
                      <tr>
                        <td colSpan={6} className="bg-slate-950/40 p-4 border-l-2 border-indigo-500">
                          <div className="flex gap-2">
                            <MessageSquare size={16} className="text-indigo-400 shrink-0 mt-0.5" />
                            <div className="flex-1">
                              <h4 className="text-xs font-semibold text-indigo-400 uppercase tracking-wider mb-1">Requirement Details</h4>
                              <p className="text-slate-300 text-sm whitespace-pre-wrap leading-relaxed">{lead.requirement}</p>
                            </div>
                          </div>
                        </td>
                      </tr>
                    )}
                  </React.Fragment>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

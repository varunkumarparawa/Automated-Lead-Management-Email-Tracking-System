import React, { useState } from 'react';
import axios from 'axios';
import { User, Mail, Phone, Building, MessageSquare, Loader2, CheckCircle2, AlertCircle } from 'lucide-react';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function LeadForm() {
  const [formData, setFormData] = useState({
    full_name: '',
    email: '',
    phone: '',
    company: '',
    requirement: ''
  });

  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState('');
  const [fieldErrors, setFieldErrors] = useState({});

  const validate = () => {
    const errors = {};
    if (!formData.full_name.trim()) errors.full_name = 'Full name is required';
    
    if (!formData.email.trim()) {
      errors.email = 'Email address is required';
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) {
      errors.email = 'Please enter a valid email address';
    }

    if (!formData.phone.trim()) {
      errors.phone = 'Phone number is required';
    } else {
      const cleaned = formData.phone.replace(/[\s\-()]+/g, '');
      if (!/^\+?[0-9]{7,15}$/.test(cleaned)) {
        errors.phone = 'Phone number must be between 7 and 15 digits';
      }
    }

    if (!formData.requirement.trim()) errors.requirement = 'Requirement message is required';

    setFieldErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
    // Clear errors as user types
    if (fieldErrors[name]) {
      setFieldErrors(prev => ({ ...prev, [name]: '' }));
    }
    if (error) setError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;

    setLoading(true);
    setError('');

    try {
      await axios.post(`${API_BASE}/api/leads`, formData);
      setSuccess(true);
      setFormData({
        full_name: '',
        email: '',
        phone: '',
        company: '',
        requirement: ''
      });
    } catch (err) {
      console.error(err);
      if (err.response && err.response.data && err.response.data.detail) {
        if (Array.isArray(err.response.data.detail)) {
          // Pydantic validation errors
          const errorsMap = {};
          err.response.data.detail.forEach(e => {
            const field = e.loc[e.loc.length - 1];
            errorsMap[field] = e.msg;
          });
          setFieldErrors(errorsMap);
          setError('Please correct the highlighted errors.');
        } else {
          setError(err.response.data.detail);
        }
      } else {
        setError('Failed to submit lead. Please verify server connection and try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="w-full max-w-lg mx-auto bg-slate-900/60 backdrop-blur-xl border border-slate-800 rounded-2xl p-8 shadow-2xl animate-fade-in glow-indigo">
      {success ? (
        <div className="text-center py-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-emerald-500/10 text-emerald-400 mb-4 animate-bounce">
            <CheckCircle2 size={36} />
          </div>
          <h3 className="text-2xl font-bold text-slate-100 mb-2">Success!</h3>
          <p className="text-slate-400 mb-6">Lead submitted successfully. A confirmation email has been sent.</p>
          <button
            onClick={() => setSuccess(false)}
            className="px-6 py-2.5 bg-indigo-600 text-white font-semibold rounded-lg hover:bg-indigo-500 transition-colors shadow-lg shadow-indigo-600/20"
          >
            Submit Another Lead
          </button>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="text-center mb-6">
            <h2 className="text-2xl font-extrabold tracking-tight text-white">Capture New Lead</h2>
            <p className="text-slate-400 text-sm mt-1">Fill out the form below to register lead requirements.</p>
          </div>

          {error && (
            <div className="flex items-start gap-3 p-3 bg-red-500/10 border border-red-500/20 rounded-lg text-red-400 text-sm">
              <AlertCircle size={18} className="shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          {/* Full Name */}
          <div>
            <label htmlFor="full_name" className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
              Full Name <span className="text-red-400">*</span>
            </label>
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-slate-500">
                <User size={18} />
              </div>
              <input
                type="text"
                id="full_name"
                name="full_name"
                value={formData.full_name}
                onChange={handleChange}
                placeholder="John Doe"
                className={`w-full bg-slate-950 border ${fieldErrors.full_name ? 'border-red-500' : 'border-slate-800'} rounded-lg pl-11 pr-4 py-2.5 text-slate-100 placeholder-slate-600 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-colors`}
              />
            </div>
            {fieldErrors.full_name && <p className="text-red-400 text-xs mt-1.5">{fieldErrors.full_name}</p>}
          </div>

          {/* Email */}
          <div>
            <label htmlFor="email" className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
              Email Address <span className="text-red-400">*</span>
            </label>
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-slate-500">
                <Mail size={18} />
              </div>
              <input
                type="email"
                id="email"
                name="email"
                value={formData.email}
                onChange={handleChange}
                placeholder="john@example.com"
                className={`w-full bg-slate-950 border ${fieldErrors.email ? 'border-red-500' : 'border-slate-800'} rounded-lg pl-11 pr-4 py-2.5 text-slate-100 placeholder-slate-600 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-colors`}
              />
            </div>
            {fieldErrors.email && <p className="text-red-400 text-xs mt-1.5">{fieldErrors.email}</p>}
          </div>

          {/* Phone */}
          <div>
            <label htmlFor="phone" className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
              Phone Number <span className="text-red-400">*</span>
            </label>
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-slate-500">
                <Phone size={18} />
              </div>
              <input
                type="text"
                id="phone"
                name="phone"
                value={formData.phone}
                onChange={handleChange}
                placeholder="+1 (555) 000-0000"
                className={`w-full bg-slate-950 border ${fieldErrors.phone ? 'border-red-500' : 'border-slate-800'} rounded-lg pl-11 pr-4 py-2.5 text-slate-100 placeholder-slate-600 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-colors`}
              />
            </div>
            {fieldErrors.phone && <p className="text-red-400 text-xs mt-1.5">{fieldErrors.phone}</p>}
          </div>

          {/* Company Name */}
          <div>
            <label htmlFor="company" className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
              Company Name <span className="text-slate-500">(Optional)</span>
            </label>
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-slate-500">
                <Building size={18} />
              </div>
              <input
                type="text"
                id="company"
                name="company"
                value={formData.company}
                onChange={handleChange}
                placeholder="Acme Corp"
                className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-11 pr-4 py-2.5 text-slate-100 placeholder-slate-600 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-colors"
              />
            </div>
          </div>

          {/* Requirement */}
          <div>
            <label htmlFor="requirement" className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
              Requirement / Message <span className="text-red-400">*</span>
            </label>
            <div className="relative">
              <div className="absolute top-3 left-3.5 text-slate-500">
                <MessageSquare size={18} />
              </div>
              <textarea
                id="requirement"
                name="requirement"
                rows={4}
                value={formData.requirement}
                onChange={handleChange}
                placeholder="Describe your requirement (e.g., 'I need a dashboard with automated reports')..."
                className={`w-full bg-slate-950 border ${fieldErrors.requirement ? 'border-red-500' : 'border-slate-800'} rounded-lg pl-11 pr-4 py-2.5 text-slate-100 placeholder-slate-600 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-colors`}
              />
            </div>
            {fieldErrors.requirement && <p className="text-red-400 text-xs mt-1.5">{fieldErrors.requirement}</p>}
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            disabled={loading}
            className="w-full bg-indigo-600 hover:bg-indigo-500 disabled:bg-indigo-800 text-white font-semibold py-3 px-4 rounded-lg transition-colors flex items-center justify-center gap-2 shadow-lg shadow-indigo-600/25 cursor-pointer disabled:cursor-not-allowed"
          >
            {loading ? (
              <>
                <Loader2 size={18} className="animate-spin" />
                <span>Submitting Lead...</span>
              </>
            ) : (
              <span>Submit Lead</span>
            )}
          </button>
        </form>
      )}
    </div>
  );
}

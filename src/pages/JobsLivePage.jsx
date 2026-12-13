import React, { useEffect, useState } from 'react';
import { Bookmark, Briefcase, ExternalLink, Plus, RefreshCw, Trash2 } from 'lucide-react';
import { apiRequest } from '../api/client';
import { BadgePill, GlassCard, SectionHeader } from '../components/CyberUI';

export default function JobsLivePage() {
  const [jobs, setJobs] = useState([]);
  const [meta, setMeta] = useState(null);
  const [apps, setApps] = useState([]);
  const [filters, setFilters] = useState({ search: '', location: '', work_mode: '', job_type: '' });
  const [loading, setLoading] = useState(true);
  const [newApp, setNewApp] = useState({ company: '', role: '', status: 'Applied', apply_url: '', notes: '' });

  const loadJobs = async (refresh = false) => {
    setLoading(true);
    try {
      const qs = new URLSearchParams({
        refresh: String(refresh),
        search: filters.search,
        location: filters.location,
        work_mode: filters.work_mode,
        job_type: filters.job_type,
      });
      const res = await apiRequest(`/jobs/live?${qs.toString()}`);
      setJobs(res.jobs || []);
      setMeta(res.meta || null);
    } finally {
      setLoading(false);
    }
  };

  const loadApps = async () => {
    const a = await apiRequest('/applications').catch(() => []);
    setApps(a);
  };

  useEffect(() => {
    loadJobs(false);
    loadApps();
  }, []);

  const toggleSave = async (jobId) => {
    const res = await apiRequest(`/jobs/${jobId}/save`, { method: 'POST' });
    setJobs((prev) => prev.map((j) => (j.id === jobId ? { ...j, is_saved: res.saved } : j)));
  };

  const trackJob = async (job) => {
    await apiRequest('/applications', {
      method: 'POST',
      body: JSON.stringify({
        job_listing_id: job.id,
        company: job.company,
        role: job.title,
        status: 'Saved',
        apply_url: job.apply_url,
        notes: `Source: ${job.source_name}`,
      }),
    });
    await loadApps();
  };

  const addCustomApp = async (e) => {
    e.preventDefault();
    if (!newApp.company || !newApp.role) return;
    await apiRequest('/applications', { method: 'POST', body: JSON.stringify(newApp) });
    setNewApp({ company: '', role: '', status: 'Applied', apply_url: '', notes: '' });
    await loadApps();
  };

  const updateAppStatus = async (id, status) => {
    await apiRequest(`/applications/${id}`, { method: 'PATCH', body: JSON.stringify({ status }) });
    await loadApps();
  };

  const deleteApp = async (id) => {
    await apiRequest(`/applications/${id}`, { method: 'DELETE' });
    await loadApps();
  };

  return (
    <div className="space-y-6">
      <SectionHeader
        badge="Module 10 + Smart Application Tracker • Verified Public Sources"
        title="Live Jobs, Internships &amp; Application Tracker"
        subtitle="Real opportunities from Remotive API, Arbeitnow API, WeWorkRemotely RSS, and Official India/Bengaluru/Mysuru Career Portals. Never fabricated."
        right={
          <button onClick={() => loadJobs(true)} disabled={loading} className="btn-neon px-4 py-2 rounded-xl text-xs flex items-center gap-2">
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} /> Refresh Live Sources
          </button>
        }
      />

      {/* Filter Bar */}
      <GlassCard>
        <div className="grid sm:grid-cols-5 gap-3">
          <input
            placeholder="Search role, company, skill..."
            value={filters.search}
            onChange={(e) => setFilters({ ...filters, search: e.target.value })}
            className="input-cyber px-3 py-2 text-xs"
          />
          <input
            placeholder="Location (Bengaluru, Mysuru, Remote)..."
            value={filters.location}
            onChange={(e) => setFilters({ ...filters, location: e.target.value })}
            className="input-cyber px-3 py-2 text-xs"
          />
          <select value={filters.work_mode} onChange={(e) => setFilters({ ...filters, work_mode: e.target.value })} className="input-cyber px-3 py-2 text-xs">
            <option value="">All Work Modes</option>
            <option value="Remote">Remote</option>
            <option value="Hybrid">Hybrid</option>
            <option value="On-site">On-site</option>
          </select>
          <select value={filters.job_type} onChange={(e) => setFilters({ ...filters, job_type: e.target.value })} className="input-cyber px-3 py-2 text-xs">
            <option value="">All Types</option>
            <option value="Fresher">Fresher</option>
            <option value="Internship">Internship</option>
            <option value="Full-time">Full-time</option>
          </select>
          <button onClick={() => loadJobs(false)} className="btn-ghost-neon rounded-xl text-xs font-semibold py-2">
            Apply Filters
          </button>
        </div>
        {meta && (
          <div className="mt-2 text-[11px] text-[#A5B4CF]">
            Feed Status: <strong className="text-[#00D4FF]">{meta.status}</strong> • Sources: {(meta.sources_checked || []).join(', ') || 'Cached & Official Portals'}
          </div>
        )}
      </GlassCard>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Live & Official Portal Listings */}
        <div className="lg:col-span-2 space-y-3">
          {jobs.map((j) => (
            <GlassCard key={j.id} className="space-y-2.5">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <h3 className="text-base font-bold text-white">{j.title}</h3>
                  <div className="text-xs text-[#C4B5FD]">{j.company} • {j.location}</div>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <BadgePill tone={j.freshness_status === 'Live' ? 'emerald' : j.source_type === 'portal_reference' ? 'purple' : 'amber'}>
                    {j.freshness_status}
                  </BadgePill>
                  <button
                    onClick={() => toggleSave(j.id)}
                    className={`p-1.5 rounded-lg border ${j.is_saved ? 'bg-[#00D4FF]/20 border-[#00D4FF] text-[#00D4FF]' : 'border-indigo-500/25 text-[#A5B4CF]'}`}
                    title="Save listing"
                  >
                    <Bookmark className="w-4 h-4" />
                  </button>
                </div>
              </div>

              <p className="text-xs text-[#A5B4CF] line-clamp-2">{j.description}</p>
              <div className="flex flex-wrap gap-1.5">
                <BadgePill tone="blue">{j.work_mode}</BadgePill>
                <BadgePill tone="cyan">{j.job_type}</BadgePill>
                {(j.skills || []).slice(0, 4).map((s) => <BadgePill key={s} tone="purple">{s}</BadgePill>)}
              </div>

              <div className="pt-2 border-t border-indigo-500/20 flex items-center justify-between flex-wrap gap-2 text-[11px]">
                <span className="text-[#A5B4CF]">
                  Source: <strong className="text-slate-200">{j.source_name}</strong> • Retrieved: {j.retrieved_at?.slice(0, 10)}
                </span>
                <div className="flex items-center gap-3">
                  <button onClick={() => trackJob(j)} className="text-[#C4B5FD] hover:text-white">
                    + Track Application
                  </button>
                  <a href={j.apply_url} target="_blank" rel="noreferrer" className="text-[#00D4FF] font-semibold flex items-center gap-1 hover:underline">
                    Official Apply Link <ExternalLink className="w-3 h-3" />
                  </a>
                </div>
              </div>
            </GlassCard>
          ))}
        </div>

        {/* Smart Application Tracker */}
        <GlassCard className="space-y-4 h-fit">
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <Briefcase className="w-4 h-4 text-[#00D4FF]" /> Smart Application Tracker
          </h2>
          <form onSubmit={addCustomApp} className="space-y-2 pb-4 border-b border-indigo-500/20">
            <input
              required
              placeholder="Company name"
              value={newApp.company}
              onChange={(e) => setNewApp({ ...newApp, company: e.target.value })}
              className="w-full input-cyber px-3 py-2 text-xs"
            />
            <input
              required
              placeholder="Job role"
              value={newApp.role}
              onChange={(e) => setNewApp({ ...newApp, role: e.target.value })}
              className="w-full input-cyber px-3 py-2 text-xs"
            />
            <input
              placeholder="Notes / follow-up reminder"
              value={newApp.notes}
              onChange={(e) => setNewApp({ ...newApp, notes: e.target.value })}
              className="w-full input-cyber px-3 py-2 text-xs"
            />
            <button type="submit" className="w-full btn-neon py-2 rounded-xl text-xs flex items-center justify-center gap-1.5">
              <Plus className="w-3.5 h-3.5" /> Add to Tracker
            </button>
          </form>

          <div className="space-y-2.5 max-h-[480px] overflow-y-auto">
            {apps.map((a) => (
              <div key={a.id} className="p-3 rounded-xl bg-[#080B1A]/80 border border-indigo-500/20 space-y-2 text-xs">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="font-semibold text-white">{a.role}</div>
                    <div className="text-[#C4B5FD]">{a.company}</div>
                  </div>
                  <button onClick={() => deleteApp(a.id)} className="text-[#A5B4CF] hover:text-rose-400">
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
                <select
                  value={a.status}
                  onChange={(e) => updateAppStatus(a.id, e.target.value)}
                  className="w-full input-cyber px-2 py-1.5 text-xs"
                >
                  {['Saved', 'Applied', 'Interview', 'Offer', 'Rejected'].map((st) => (
                    <option key={st} value={st}>{st}</option>
                  ))}
                </select>
                {a.notes && <div className="text-[11px] text-[#A5B4CF]">{a.notes}</div>}
              </div>
            ))}
          </div>
        </GlassCard>
      </div>
    </div>
  );
}


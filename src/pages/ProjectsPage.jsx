import React, { useEffect, useState } from 'react';
import { BookmarkCheck, FolderKanban, Sparkles } from 'lucide-react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { BadgePill, GlassCard, SectionHeader } from '../components/CyberUI';

const ROLES = ['Software Developer', 'Python Developer', 'Full Stack Developer', 'Data Analyst', 'AI/ML Engineer'];

export default function ProjectsPage() {
  const { user, refreshUser } = useAuth();
  const [targetRole, setTargetRole] = useState(user?.profile?.target_role || 'Software Developer');
  const [difficulty, setDifficulty] = useState('Intermediate');
  const [techInput, setTechInput] = useState('FastAPI, React, SQLite');
  const [projects, setProjects] = useState([]);
  const [active, setActive] = useState(null);
  const [loading, setLoading] = useState(false);

  const loadProjects = async () => {
    const list = await apiRequest('/projects').catch(() => []);
    setProjects(list);
    if (list.length > 0 && !active) setActive(list[0]);
  };

  useEffect(() => {
    loadProjects();
  }, []);

  const handleGenerate = async () => {
    setLoading(true);
    try {
      const preferred_tech = techInput.split(',').map((s) => s.trim()).filter(Boolean);
      const created = await apiRequest('/projects/generate', {
        method: 'POST',
        body: JSON.stringify({ target_role: targetRole, difficulty, preferred_tech }),
      });
      setProjects((p) => [created, ...p]);
      setActive(created);
      await refreshUser();
    } finally {
      setLoading(false);
    }
  };

  const handleSaveToPortfolio = async (proj) => {
    await apiRequest(`/projects/${proj.id}/portfolio`, {
      method: 'PATCH',
      body: JSON.stringify({ github_link: proj.github_link || '', status: 'In Progress' }),
    });
    await loadProjects();
    setActive((a) => (a ? { ...a, is_saved_to_portfolio: true } : a));
    await refreshUser();
  };

  return (
    <div className="space-y-6">
      <SectionHeader
        badge="Module 8 • Portfolio Blueprint Engine"
        title="AI Project Generator"
        subtitle="Generate beginner, intermediate, or advanced engineering projects with problem statements, modules, roadmaps, and GitHub READMEs."
      />

      <GlassCard>
        <div className="grid sm:grid-cols-4 gap-4 items-end">
          <div>
            <label className="block text-xs text-[#C4B5FD] mb-1">Target Role</label>
            <select value={targetRole} onChange={(e) => setTargetRole(e.target.value)} className="w-full input-cyber px-3 py-2.5 text-sm">
              {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-xs text-[#C4B5FD] mb-1">Difficulty</label>
            <select value={difficulty} onChange={(e) => setDifficulty(e.target.value)} className="w-full input-cyber px-3 py-2.5 text-sm">
              {['Beginner', 'Intermediate', 'Advanced'].map((d) => <option key={d} value={d}>{d}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-xs text-[#C4B5FD] mb-1">Preferred Technologies</label>
            <input value={techInput} onChange={(e) => setTechInput(e.target.value)} className="w-full input-cyber px-3 py-2.5 text-sm" />
          </div>
          <button onClick={handleGenerate} disabled={loading} className="btn-neon py-2.5 px-4 rounded-xl text-sm flex items-center justify-center gap-2">
            <Sparkles className="w-4 h-4" /> {loading ? 'Designing...' : 'Generate Blueprint'}
          </button>
        </div>
      </GlassCard>

      <div className="grid lg:grid-cols-3 gap-6">
        <GlassCard className="space-y-2.5">
          <h2 className="text-sm font-bold text-white flex items-center gap-2">
            <FolderKanban className="w-4 h-4 text-[#00D4FF]" /> Generated Blueprints ({projects.length})
          </h2>
          {projects.map((p) => (
            <button
              key={p.id}
              onClick={() => setActive(p)}
              className={`w-full text-left p-3 rounded-xl border ${
                active?.id === p.id ? 'bg-[#4169FF]/25 border-[#00D4FF]/60 text-white' : 'bg-[#080B1A]/75 border-indigo-500/20 text-[#A5B4CF]'
              }`}
            >
              <div className="text-xs font-semibold text-white">{p.title}</div>
              <div className="flex items-center gap-2 mt-1">
                <BadgePill tone="purple">{p.difficulty}</BadgePill>
                {p.is_saved_to_portfolio && <BadgePill tone="emerald">Portfolio</BadgePill>}
              </div>
            </button>
          ))}
        </GlassCard>

        <GlassCard className="lg:col-span-2">
          {active ? (
            <div className="space-y-4">
              <div className="flex items-start justify-between gap-3 flex-wrap">
                <div>
                  <h2 className="text-xl font-bold text-white">{active.title}</h2>
                  <p className="text-xs text-[#00D4FF] mt-1">{active.category} • {active.difficulty}</p>
                </div>
                <button
                  onClick={() => handleSaveToPortfolio(active)}
                  className={`px-4 py-2 rounded-xl text-xs font-semibold flex items-center gap-1.5 ${
                    active.is_saved_to_portfolio ? 'bg-emerald-500/20 text-emerald-200 border border-emerald-500/40' : 'btn-neon'
                  }`}
                >
                  <BookmarkCheck className="w-4 h-4" />
                  {active.is_saved_to_portfolio ? 'Saved to Portfolio' : 'Save to Portfolio'}
                </button>
              </div>

              <div className="p-3.5 rounded-xl bg-[#080B1A]/80 border border-indigo-500/20 text-xs">
                <div className="font-semibold text-[#C4B5FD] mb-1">Problem Statement</div>
                <p className="text-slate-200 leading-relaxed">{active.problem_statement}</p>
              </div>

              <div className="flex flex-wrap gap-1.5">
                {(active.tech_stack || []).map((t) => <BadgePill key={t} tone="cyan">{t}</BadgePill>)}
              </div>

              <div className="grid sm:grid-cols-2 gap-4 text-xs">
                <div>
                  <div className="font-semibold text-[#00D4FF] mb-1.5">Objectives</div>
                  <ul className="list-disc pl-4 space-y-1 text-slate-200">
                    {(active.objectives || []).map((o, i) => <li key={i}>{o}</li>)}
                  </ul>
                </div>
                <div>
                  <div className="font-semibold text-[#A855F7] mb-1.5">Development Roadmap</div>
                  <ul className="list-disc pl-4 space-y-1 text-slate-200">
                    {(active.roadmap || []).map((r, i) => <li key={i}>{r}</li>)}
                  </ul>
                </div>
              </div>

              <div>
                <div className="text-xs font-semibold text-[#C4B5FD] mb-2">Core Architecture Modules</div>
                <div className="grid sm:grid-cols-3 gap-2.5">
                  {(active.modules || []).map((m, i) => (
                    <div key={i} className="p-3 rounded-xl bg-[#080B1A]/80 border border-indigo-500/20 text-xs">
                      <div className="font-semibold text-white">{m.name}</div>
                      <div className="text-[#A5B4CF] mt-1">{m.desc}</div>
                    </div>
                  ))}
                </div>
              </div>

              <div>
                <div className="text-xs font-semibold text-emerald-300 mb-1">GitHub README Template</div>
                <pre className="p-3 rounded-xl bg-[#080B1A] border border-indigo-500/20 text-[11px] font-mono text-slate-300 overflow-x-auto whitespace-pre-wrap">
                  {active.github_readme}
                </pre>
              </div>
            </div>
          ) : (
            <div className="p-10 text-center text-sm text-[#A5B4CF]">Generate a project blueprint to inspect modules, stack, and GitHub README.</div>
          )}
        </GlassCard>
      </div>
    </div>
  );
}


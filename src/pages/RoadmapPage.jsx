import React, { useEffect, useState } from 'react';
import { CheckCircle2, Circle, ExternalLink, Map, PlaySquare, Sparkles } from 'lucide-react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { BadgePill, CircularRing, GlassCard, SectionHeader } from '../components/CyberUI';

const ROLES = [
  'Software Developer',
  'Python Developer',
  'Full Stack Developer',
  'Data Analyst',
  'AI/ML Engineer',
  'Software Tester',
  'SQL Developer',
];

export default function RoadmapPage() {
  const { user, refreshUser } = useAuth();
  const [targetRole, setTargetRole] = useState(user?.profile?.target_role || 'Software Developer');
  const [duration, setDuration] = useState(30);
  const [roadmaps, setRoadmaps] = useState([]);
  const [active, setActive] = useState(null);
  const [selectedWeek, setSelectedWeek] = useState('all');
  const [youtubePaths, setYoutubePaths] = useState([]);
  const [generating, setGenerating] = useState(false);

  const loadData = async () => {
    const [rms, yt] = await Promise.all([
      apiRequest('/roadmaps').catch(() => []),
      apiRequest('/resources/youtube').catch(() => []),
    ]);
    setRoadmaps(rms);
    if (rms.length > 0 && !active) setActive(rms[0]);
    setYoutubePaths(yt);
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleGenerate = async () => {
    setGenerating(true);
    try {
      const created = await apiRequest('/roadmaps/generate', {
        method: 'POST',
        body: JSON.stringify({ target_role: targetRole, duration_days: duration }),
      });
      setRoadmaps((prev) => [created, ...prev]);
      setActive(created);
      setSelectedWeek('all');
      await refreshUser();
    } finally {
      setGenerating(false);
    }
  };

  const toggleTask = async (task) => {
    if (!active) return;
    const updated = await apiRequest(`/roadmaps/${active.id}/task`, {
      method: 'PATCH',
      body: JSON.stringify({ task_id: task.id, completed: !task.completed }),
    });
    setActive(updated);
    setRoadmaps((prev) => prev.map((r) => (r.id === updated.id ? updated : r)));
    await refreshUser();
  };

  const visibleTasks = (active?.tasks || []).filter(
    (t) => selectedWeek === 'all' || String(t.week) === String(selectedWeek)
  );

  return (
    <div className="space-y-6">
      <SectionHeader
        badge="Module 4 • Interactive Visual Timeline + YouTube Paths"
        title="Adaptive Learning Roadmap"
        subtitle="Generate personalized 30, 60, or 90-day timelines prioritized around your missing skills with verified docs and video playlists."
      />

      {/* Generator Controls */}
      <GlassCard>
        <div className="grid sm:grid-cols-4 gap-4 items-end">
          <div>
            <label className="block text-xs text-[#C4B5FD] mb-1">Target Role</label>
            <select value={targetRole} onChange={(e) => setTargetRole(e.target.value)} className="w-full input-cyber px-3 py-2.5 text-sm">
              {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-xs text-[#C4B5FD] mb-1">Duration</label>
            <div className="grid grid-cols-3 gap-1.5">
              {[30, 60, 90].map((d) => (
                <button
                  key={d}
                  type="button"
                  onClick={() => setDuration(d)}
                  className={`py-2.5 rounded-xl text-xs font-semibold border ${
                    duration === d ? 'bg-[#4169FF] border-[#00D4FF] text-white' : 'btn-ghost-neon'
                  }`}
                >
                  {d} Days
                </button>
              ))}
            </div>
          </div>
          <div>
            <label className="block text-xs text-[#C4B5FD] mb-1">Saved Roadmaps</label>
            <select
              value={active?.id || ''}
              onChange={(e) => {
                const found = roadmaps.find((r) => String(r.id) === e.target.value);
                if (found) setActive(found);
              }}
              className="w-full input-cyber px-3 py-2.5 text-sm"
            >
              {roadmaps.length === 0 && <option value="">No roadmap yet</option>}
              {roadmaps.map((r) => (
                <option key={r.id} value={r.id}>{r.title} ({Math.round(r.completion_pct)}%)</option>
              ))}
            </select>
          </div>
          <button onClick={handleGenerate} disabled={generating} className="btn-neon py-2.5 px-4 rounded-xl text-sm flex items-center justify-center gap-2">
            <Sparkles className="w-4 h-4" /> {generating ? 'Generating...' : 'Build New Roadmap'}
          </button>
        </div>
      </GlassCard>

      {active ? (
        <div className="grid lg:grid-cols-3 gap-6">
          {/* Interactive Timeline */}
          <div className="lg:col-span-2 space-y-5">
            <GlassCard>
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-indigo-500/20">
                <div>
                  <h2 className="text-lg font-bold text-white flex items-center gap-2">
                    <Map className="w-5 h-5 text-[#00D4FF]" /> {active.title}
                  </h2>
                  <p className="text-xs text-[#A5B4CF] mt-1">
                    {active.adaptive_note || `Interactive daily schedule for ${active.target_role}. Click any milestone task to log XP.`}
                  </p>
                </div>
                <CircularRing value={active.completion_pct} size={84} stroke={7} sublabel="Complete" />
              </div>

              {/* Week Filter Pills */}
              <div className="flex flex-wrap gap-2 py-4">
                <button
                  onClick={() => setSelectedWeek('all')}
                  className={`px-3 py-1 rounded-full text-xs font-medium border ${
                    selectedWeek === 'all' ? 'bg-[#00D4FF]/20 border-[#00D4FF] text-white' : 'btn-ghost-neon'
                  }`}
                >
                  All Days ({active.tasks?.length || 0})
                </button>
                {(active.milestones || []).map((m) => (
                  <button
                    key={m.week}
                    onClick={() => setSelectedWeek(String(m.week))}
                    className={`px-3 py-1 rounded-full text-xs font-medium border ${
                      selectedWeek === String(m.week) ? 'bg-[#4169FF]/30 border-[#00D4FF] text-white' : 'btn-ghost-neon'
                    }`}
                  >
                    Week {m.week}
                  </button>
                ))}
              </div>

              {/* Vertical Glowing Timeline */}
              <div className="relative pl-6 space-y-3 max-h-[540px] overflow-y-auto pr-2">
                <div className="absolute left-2.5 top-2 bottom-2 w-0.5 bg-gradient-to-b from-[#00D4FF] via-[#4169FF] to-[#A855F7]" />
                {visibleTasks.map((t) => (
                  <div
                    key={t.id}
                    onClick={() => toggleTask(t)}
                    className={`relative p-3.5 rounded-xl border cursor-pointer transition-all ${
                      t.completed
                        ? 'bg-emerald-500/10 border-emerald-500/35'
                        : 'bg-[#080B1A]/80 border-indigo-500/20 hover:border-[#00D4FF]/50'
                    }`}
                  >
                    <span
                      className={`absolute -left-[22px] top-4 w-3.5 h-3.5 rounded-full border-2 ${
                        t.completed ? 'bg-emerald-400 border-emerald-200' : 'bg-[#080B1A] border-[#00D4FF]'
                      }`}
                    />
                    <div className="flex items-start justify-between gap-3">
                      <div className="flex items-start gap-2.5">
                        {t.completed ? (
                          <CheckCircle2 className="w-4 h-4 text-emerald-400 mt-0.5 shrink-0" />
                        ) : (
                          <Circle className="w-4 h-4 text-[#00D4FF] mt-0.5 shrink-0" />
                        )}
                        <div>
                          <div className="flex items-center gap-2 flex-wrap">
                            <span className="text-[11px] font-mono text-[#00D4FF]">Day {t.day}</span>
                            <BadgePill tone={t.priority === 'Gap Fix' ? 'purple' : 'blue'}>{t.priority}</BadgePill>
                            <span className="text-[11px] text-[#A5B4CF]">{t.estimated_minutes} min</span>
                          </div>
                          <div className={`text-sm font-medium mt-1 ${t.completed ? 'line-through text-[#A5B4CF]' : 'text-white'}`}>
                            {t.title}
                          </div>
                        </div>
                      </div>
                      {t.resource && (
                        <a
                          href={t.resource.url}
                          target="_blank"
                          rel="noreferrer"
                          onClick={(e) => e.stopPropagation()}
                          className="text-xs text-[#00D4FF] hover:underline shrink-0 flex items-center gap-1"
                        >
                          {t.resource.type} <ExternalLink className="w-3 h-3" />
                        </a>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </GlassCard>
          </div>

          {/* Weekly Milestones + Curated YouTube & Docs */}
          <div className="space-y-5">
            <GlassCard>
              <h3 className="text-sm font-bold text-white mb-3">Weekly Milestones</h3>
              <div className="space-y-2.5 max-h-64 overflow-y-auto pr-1">
                {(active.milestones || []).map((m) => (
                  <div key={m.week} className="p-3 rounded-xl bg-[#080B1A]/75 border border-indigo-500/20">
                    <div className="text-xs font-semibold text-[#00D4FF]">{m.title}</div>
                    <div className="text-xs text-[#A5B4CF] mt-1">{m.deliverable}</div>
                  </div>
                ))}
              </div>
            </GlassCard>

            <GlassCard>
              <h3 className="text-sm font-bold text-white mb-3 flex items-center gap-2">
                <PlaySquare className="w-4 h-4 text-[#A855F7]" /> Free Docs &amp; YouTube Paths
              </h3>
              <div className="space-y-2.5 max-h-80 overflow-y-auto pr-1">
                {(active.resources?.length ? active.resources : youtubePaths).map((res, idx) => (
                  <a
                    key={idx}
                    href={res.url}
                    target="_blank"
                    rel="noreferrer"
                    className="block p-3 rounded-xl bg-[#080B1A]/80 border border-indigo-500/20 hover:border-[#00D4FF] transition-colors"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-semibold text-white">{res.title}</span>
                      <ExternalLink className="w-3.5 h-3.5 text-[#00D4FF] shrink-0" />
                    </div>
                    <div className="text-[11px] text-[#C4B5FD] mt-1">
                      {res.skill} • {res.type} ({res.provider})
                    </div>
                  </a>
                ))}
              </div>
            </GlassCard>
          </div>
        </div>
      ) : (
        <GlassCard className="p-10 text-center text-[#A5B4CF]">
          Choose a target role and duration above to generate your interactive learning roadmap.
        </GlassCard>
      )}
    </div>
  );
}


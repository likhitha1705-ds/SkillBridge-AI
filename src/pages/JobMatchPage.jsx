import React, { useState } from 'react';
import { CheckCircle2, Target, XCircle } from 'lucide-react';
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

export default function JobMatchPage() {
  const { user } = useAuth();
  const [preferredRole, setPreferredRole] = useState(user?.profile?.target_role || 'Software Developer');
  const [jd, setJd] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleMatch = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await apiRequest('/jobs/match', {
        method: 'POST',
        body: JSON.stringify({ preferred_role: preferredRole, job_description: jd }),
      });
      setResult(res);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <SectionHeader
        badge="Module 3 • TF-IDF + Skill Taxonomy Engine"
        title="Smart Job Matching Engine"
        subtitle="Compare your stored resume & verified skills against any job description or target role."
      />

      <div className="grid lg:grid-cols-2 gap-6">
        <GlassCard>
          <form onSubmit={handleMatch} className="space-y-4">
            <div>
              <label className="block text-xs font-medium text-[#C4B5FD] mb-1">Preferred Role</label>
              <select value={preferredRole} onChange={(e) => setPreferredRole(e.target.value)} className="w-full input-cyber px-3 py-2.5 text-sm">
                {ROLES.map((r) => (
                  <option key={r} value={r}>{r}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-[#C4B5FD] mb-1">Paste Job Description (optional — defaults to role benchmark)</label>
              <textarea
                rows={9}
                value={jd}
                onChange={(e) => setJd(e.target.value)}
                placeholder="Paste job responsibilities, required skills (e.g., Python, FastAPI, SQL, React, Git, Docker), and eligibility..."
                className="w-full input-cyber p-3 text-sm"
              />
            </div>
            <button type="submit" disabled={loading} className="w-full btn-neon py-2.5 rounded-xl text-sm flex items-center justify-center gap-2">
              <Target className="w-4 h-4" />
              {loading ? 'Calculating Compatibility...' : 'Run Smart Job Match'}
            </button>
          </form>
        </GlassCard>

        <GlassCard>
          {result ? (
            <div className="space-y-5">
              <div className="flex items-center justify-around py-2">
                <CircularRing value={result.compatibility_pct} size={110} label="Overall Match" sublabel="TF-IDF + Skills" />
                <CircularRing value={result.skill_overlap_pct} size={96} label="Skill Coverage" sublabel="Direct" />
              </div>
              <p className="text-xs text-[#C4B5FD] p-3 rounded-xl bg-[#080B1A]/80 border border-indigo-500/20">
                {result.explanation}
              </p>

              <div className="grid sm:grid-cols-2 gap-4">
                <div>
                  <div className="text-xs font-semibold text-emerald-300 mb-2">Matched Skills</div>
                  <div className="flex flex-wrap gap-1.5">
                    {result.matched_skills.map((s) => (
                      <BadgePill key={s} tone="emerald"><CheckCircle2 className="w-3 h-3" /> {s}</BadgePill>
                    ))}
                  </div>
                </div>
                <div>
                  <div className="text-xs font-semibold text-rose-300 mb-2">Missing Skills</div>
                  <div className="flex flex-wrap gap-1.5">
                    {result.missing_skills.length > 0 ? (
                      result.missing_skills.map((s) => (
                        <BadgePill key={s} tone="rose"><XCircle className="w-3 h-3" /> {s}</BadgePill>
                      ))
                    ) : (
                      <span className="text-xs text-[#A5B4CF]">All detected JD skills covered!</span>
                    )}
                  </div>
                </div>
              </div>

              <div className="space-y-2 text-xs">
                <div className="font-semibold text-[#00D4FF]">Eligibility &amp; Fit Observations</div>
                <ul className="list-disc pl-4 text-slate-200 space-y-1">
                  {result.eligibility_observations.map((o, i) => <li key={i}>{o}</li>)}
                </ul>
                <div className="font-semibold text-[#A855F7] pt-2">Improvement Suggestions</div>
                <ul className="list-disc pl-4 text-[#C4B5FD] space-y-1">
                  {result.improvement_suggestions.map((s, i) => <li key={i}>{s}</li>)}
                </ul>
              </div>
            </div>
          ) : (
            <div className="h-full flex items-center justify-center text-center text-sm text-[#A5B4CF] p-8">
              Select a role or paste any job description to analyze skill alignment, missing gaps, and explainable compatibility.
            </div>
          )}
        </GlassCard>
      </div>
    </div>
  );
}


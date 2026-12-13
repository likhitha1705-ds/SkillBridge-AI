import React, { useEffect, useState } from 'react';
import {
  Area,
  AreaChart,
  CartesianGrid,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Camera, Cpu, Info } from 'lucide-react';
import { apiRequest } from '../api/client';
import { BadgePill, CircularRing, GlassCard, LoadingPulse, SectionHeader } from '../components/CyberUI';

export default function DigitalTwinPage() {
  const [twin, setTwin] = useState(null);
  const [loading, setLoading] = useState(true);
  const [savingSnap, setSavingSnap] = useState(false);

  const loadTwin = async (snapshot = false) => {
    if (snapshot) setSavingSnap(true);
    try {
      const data = await apiRequest(`/career/digital-twin?snapshot=${snapshot}`);
      setTwin(data);
    } finally {
      setLoading(false);
      setSavingSnap(false);
    }
  };

  useEffect(() => {
    loadTwin(false);
  }, []);

  if (loading || !twin) return <LoadingPulse text="Synthesizing your Career Readiness Digital Twin..." />;

  const radarData = Object.entries(twin.dimensions || {}).map(([name, val]) => ({
    dimension: name.replace(' Performance', ''),
    score: val,
  }));

  return (
    <div className="space-y-6">
      <SectionHeader
        badge="Module 7 • Transparent Multi-Signal Career Model"
        title="Career Readiness Digital Twin"
        subtitle={`Real-time digital mirror of your ${twin.target_role} profile across 8 verified technical and employability signals.`}
        right={
          <button onClick={() => loadTwin(true)} disabled={savingSnap} className="btn-neon px-4 py-2 rounded-xl text-xs flex items-center gap-2">
            <Camera className="w-4 h-4" /> {savingSnap ? 'Saving...' : 'Save Readiness Snapshot'}
          </button>
        }
      />

      <div className="grid lg:grid-cols-3 gap-6">
        <GlassCard className="flex flex-col items-center justify-center text-center space-y-4">
          <CircularRing value={twin.readiness_score} size={150} stroke={12} label="Overall Readiness Index" sublabel="Digital Twin" />
          <p className="text-xs text-[#A5B4CF] leading-relaxed">
            {twin.calculation_breakdown?.formula}
          </p>
          <div className="w-full grid grid-cols-2 gap-2 text-left text-xs pt-2 border-t border-indigo-500/20">
            <div>Skills Tracked: <strong className="text-white">{twin.calculation_breakdown?.data_points?.skills_tracked}</strong></div>
            <div>Resume Scans: <strong className="text-white">{twin.calculation_breakdown?.data_points?.resume_analyses}</strong></div>
            <div>Interviews: <strong className="text-white">{twin.calculation_breakdown?.data_points?.completed_interviews}</strong></div>
            <div>Projects: <strong className="text-white">{twin.calculation_breakdown?.data_points?.projects_count}</strong></div>
          </div>
        </GlassCard>

        <GlassCard className="lg:col-span-2">
          <h2 className="text-base font-bold text-white mb-3 flex items-center gap-2">
            <Cpu className="w-4 h-4 text-[#00D4FF]" /> 8-Axis Skill Maturity Radar
          </h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart data={radarData}>
                <PolarGrid stroke="rgba(165, 180, 207, 0.2)" />
                <PolarAngleAxis dataKey="dimension" tick={{ fill: '#C4B5FD', fontSize: 11 }} />
                <PolarRadiusAxis domain={[0, 100]} tick={{ fill: '#A5B4CF', fontSize: 10 }} />
                <Radar name="Score" dataKey="score" stroke="#00D4FF" fill="#8B5CF6" fillOpacity={0.45} />
                <Tooltip contentStyle={{ backgroundColor: '#10152B', borderColor: '#00D4FF', borderRadius: 12, color: '#fff' }} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>
      </div>

      {/* Dimension Maturity Grid */}
      <div className="grid sm:grid-cols-3 gap-4">
        {Object.entries(twin.dimensions || {}).map(([dim, val]) => {
          const level = twin.maturity_levels?.[dim] || 'Developing';
          return (
            <GlassCard key={dim} className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-sm font-semibold text-white">{dim}</span>
                <BadgePill tone={val >= 75 ? 'emerald' : val >= 50 ? 'cyan' : 'amber'}>{level}</BadgePill>
              </div>
              <div className="w-full h-2 rounded-full bg-slate-800 overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-[#00D4FF] via-[#4169FF] to-[#A855F7]"
                  style={{ width: `${Math.min(100, val)}%` }}
                />
              </div>
              <div className="text-xs text-[#A5B4CF]">Current score: <strong className="text-white">{val}%</strong></div>
            </GlassCard>
          );
        })}
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <GlassCard className="space-y-4">
          <h3 className="text-base font-bold text-white">Strengths, Weaknesses &amp; Missing Role Skills</h3>
          <div className="space-y-3 text-xs">
            <div>
              <div className="font-semibold text-emerald-300 mb-1">Top Strengths</div>
              <div className="flex flex-wrap gap-1.5">
                {(twin.strengths || []).map((s, i) => <BadgePill key={i} tone="emerald">{s}</BadgePill>)}
              </div>
            </div>
            <div>
              <div className="font-semibold text-amber-300 mb-1">Growth Areas</div>
              <div className="flex flex-wrap gap-1.5">
                {(twin.weaknesses || []).map((w, i) => <BadgePill key={i} tone="amber">{w}</BadgePill>)}
              </div>
            </div>
            <div>
              <div className="font-semibold text-rose-300 mb-1">Missing Core Skills for {twin.target_role}</div>
              <div className="flex flex-wrap gap-1.5">
                {(twin.missing_skills || []).length ? (
                  twin.missing_skills.map((m) => <BadgePill key={m} tone="rose">{m}</BadgePill>)
                ) : (
                  <span className="text-[#A5B4CF]">All core role skills present!</span>
                )}
              </div>
            </div>
            <div className="p-3 rounded-xl bg-[#080B1A]/80 border border-indigo-500/20">
              <div className="font-semibold text-[#00D4FF] flex items-center gap-1 mb-1">
                <Info className="w-3.5 h-3.5" /> Recommended Next Improvements
              </div>
              <ul className="list-disc pl-4 space-y-1 text-slate-200">
                {(twin.suggestions || []).map((s, i) => <li key={i}>{s}</li>)}
              </ul>
            </div>
          </div>
        </GlassCard>

        <GlassCard>
          <h3 className="text-base font-bold text-white mb-3">Readiness Progression Over Time</h3>
          {twin.history?.length > 0 ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={twin.history}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(165,180,207,0.12)" />
                  <XAxis dataKey="date" stroke="#A5B4CF" fontSize={12} />
                  <YAxis domain={[0, 100]} stroke="#A5B4CF" fontSize={12} />
                  <Tooltip contentStyle={{ backgroundColor: '#10152B', borderColor: '#A855F7', borderRadius: 12, color: '#fff' }} />
                  <Area type="monotone" dataKey="readiness_score" stroke="#A855F7" fill="#4169FF" fillOpacity={0.3} strokeWidth={2.5} />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <p className="text-xs text-[#A5B4CF]">Click "Save Readiness Snapshot" above to start plotting your historical progression curve.</p>
          )}
        </GlassCard>
      </div>
    </div>
  );
}


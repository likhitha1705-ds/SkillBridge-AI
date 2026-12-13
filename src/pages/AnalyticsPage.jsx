import React, { useEffect, useState } from 'react';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Activity, FileBarChart2 } from 'lucide-react';
import { apiRequest } from '../api/client';
import { BadgePill, GlassCard, LoadingPulse, SectionHeader } from '../components/CyberUI';

export default function AnalyticsPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiRequest('/analytics/overview')
      .then(setData)
      .finally(() => setLoading(false));
  }, []);

  if (loading || !data) return <LoadingPulse text="Aggregating career analytics & weekly report..." />;

  const wr = data.weekly_report || {};

  return (
    <div className="space-y-6">
      <SectionHeader
        badge="Module 13 & Innovation 5 • Live Telemetry & Weekly Career Report"
        title="Advanced Career Analytics"
        subtitle="Track readiness trajectory, resume score progression, interview performance, application funnel, and your auto-generated weekly report."
      />

      {/* Personalized Weekly Career Report */}
      <GlassCard className="border-[#00D4FF]/35">
        <div className="flex items-center justify-between flex-wrap gap-2 pb-4 border-b border-indigo-500/20">
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <FileBarChart2 className="w-5 h-5 text-[#00D4FF]" /> Personalized Weekly Career Report ({wr.period})
          </h2>
          <BadgePill tone="cyan">{wr.total_xp_week || 0} XP This Week</BadgePill>
        </div>
        <div className="grid sm:grid-cols-3 gap-4 py-4">
          {[
            ['Actions Logged', wr.actions_completed || 0],
            ['Avg Interview Score', `${wr.avg_interview_score || 0}%`],
            ['Roadmap Progress', `${wr.roadmap_completion_pct || 0}%`],
          ].map(([k, v]) => (
            <div key={k} className="p-3.5 rounded-xl bg-[#080B1A]/80 border border-indigo-500/20">
              <div className="text-xs text-[#A5B4CF]">{k}</div>
              <div className="text-xl font-bold text-white mt-1">{v}</div>
            </div>
          ))}
        </div>
        <div className="text-xs text-[#C4B5FD]">
          <strong className="text-[#00D4FF]">Recommended Next Focus:</strong> {wr.next_action}
        </div>
      </GlassCard>

      {/* Charts Grid */}
      <div className="grid lg:grid-cols-2 gap-6">
        <GlassCard>
          <h3 className="text-sm font-bold text-white mb-3 flex items-center gap-2">
            <Activity className="w-4 h-4 text-[#00D4FF]" /> Daily XP Activity Heatmap / Velocity
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.daily_activity || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(165,180,207,0.12)" />
                <XAxis dataKey="day" stroke="#A5B4CF" fontSize={12} />
                <YAxis stroke="#A5B4CF" fontSize={12} />
                <Tooltip contentStyle={{ backgroundColor: '#10152B', borderColor: '#00D4FF', borderRadius: 12, color: '#fff' }} />
                <Bar dataKey="xp" fill="#00D4FF" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        <GlassCard>
          <h3 className="text-sm font-bold text-white mb-3">Resume Improvement Trend</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data.resume_trends || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(165,180,207,0.12)" />
                <XAxis dataKey="date" stroke="#A5B4CF" fontSize={12} />
                <YAxis domain={[0, 100]} stroke="#A5B4CF" fontSize={12} />
                <Tooltip contentStyle={{ backgroundColor: '#10152B', borderColor: '#8B5CF6', borderRadius: 12, color: '#fff' }} />
                <Line type="monotone" dataKey="ats" name="Est. Compatibility" stroke="#00D4FF" strokeWidth={2.5} />
                <Line type="monotone" dataKey="quality" name="Quality" stroke="#A855F7" strokeWidth={2.5} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        <GlassCard>
          <h3 className="text-sm font-bold text-white mb-3">Mock Interview Performance</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.interview_trends || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(165,180,207,0.12)" />
                <XAxis dataKey="date" stroke="#A5B4CF" fontSize={11} />
                <YAxis domain={[0, 100]} stroke="#A5B4CF" fontSize={12} />
                <Tooltip contentStyle={{ backgroundColor: '#10152B', borderColor: '#4169FF', borderRadius: 12, color: '#fff' }} />
                <Area type="monotone" dataKey="overall" name="Overall" stroke="#4169FF" fill="#4169FF" fillOpacity={0.35} />
                <Area type="monotone" dataKey="comm" name="Communication" stroke="#00D4FF" fill="#00D4FF" fillOpacity={0.18} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        <GlassCard>
          <h3 className="text-sm font-bold text-white mb-3">Application Funnel</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.application_funnel || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(165,180,207,0.12)" />
                <XAxis dataKey="stage" stroke="#A5B4CF" fontSize={12} />
                <YAxis allowDecimals={false} stroke="#A5B4CF" fontSize={12} />
                <Tooltip contentStyle={{ backgroundColor: '#10152B', borderColor: '#A855F7', borderRadius: 12, color: '#fff' }} />
                <Bar dataKey="count" fill="#8B5CF6" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>
      </div>
    </div>
  );
}


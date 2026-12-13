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
import {
  ArrowUpRight,
  Bot,
  Briefcase,
  Compass,
  ExternalLink,
  FileSearch,
  Flame,
  Map,
  Mic,
  Send,
  Sparkles,
  Zap,
} from 'lucide-react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { BadgePill, CircularRing, GlassCard, LoadingPulse } from '../components/CyberUI';

export default function DashboardPage({ onNavigate }) {
  const { user } = useAuth();
  const [analytics, setAnalytics] = useState(null);
  const [recs, setRecs] = useState([]);
  const [resumes, setResumes] = useState([]);
  const [interviews, setInterviews] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [roadmaps, setRoadmaps] = useState([]);
  const [loading, setLoading] = useState(true);

  const [quickPrompt, setQuickPrompt] = useState('');
  const [quickReply, setQuickReply] = useState(null);
  const [asking, setAsking] = useState(false);

  useEffect(() => {
    let active = true;
    Promise.all([
      apiRequest('/analytics/overview').catch(() => null),
      apiRequest('/career/recommendations').catch(() => []),
      apiRequest('/resumes/history').catch(() => []),
      apiRequest('/interviews/history').catch(() => []),
      apiRequest('/jobs/live').catch(() => ({ jobs: [] })),
      apiRequest('/roadmaps').catch(() => []),
    ]).then(([an, rc, rs, iv, jb, rm]) => {
      if (!active) return;
      setAnalytics(an);
      setRecs(rc || []);
      setResumes(rs || []);
      setInterviews(iv || []);
      setJobs(jb?.jobs || []);
      setRoadmaps(rm || []);
      setLoading(false);
    });
    return () => {
      active = false;
    };
  }, []);

  const handleQuickMentor = async (e, preset) => {
    if (e) e.preventDefault();
    const q = preset || quickPrompt;
    if (!q.trim()) return;
    setAsking(true);
    try {
      const res = await apiRequest('/mentor/ask', {
        method: 'POST',
        body: JSON.stringify({ message: q }),
      });
      setQuickReply(res);
      setQuickPrompt('');
    } catch (err) {
      setQuickReply({ reply: err.message, agent_trace: [] });
    } finally {
      setAsking(false);
    }
  };

  if (loading) return <LoadingPulse text="Loading your SkillBridge AI Command Center..." />;

  const twin = analytics?.digital_twin || { readiness_score: 0, dimensions: {}, missing_skills: [] };
  const radarData = Object.entries(twin.dimensions || {}).map(([metric, score]) => ({
    metric: metric.replace(' Performance', ''),
    score,
  }));
  const latestResume = resumes[0];
  const activeRoadmap = roadmaps[0];
  const recentInterview = interviews[0];

  return (
    <div className="space-y-6">
      {/* 1. Personalized Welcome Hero */}
      <GlassCard className="relative overflow-hidden border-[#4169FF]/35">
        <div className="absolute -right-24 -top-24 w-72 h-72 rounded-full bg-[#4169FF]/15 blur-3xl pointer-events-none" />
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div className="space-y-2">
            <div className="flex items-center gap-2 flex-wrap">
              <BadgePill tone="cyan">
                <Sparkles className="w-3 h-3" /> {user?.profile?.target_role || 'Software Developer'} Track
              </BadgePill>
              <BadgePill tone="purple">
                <Flame className="w-3 h-3" /> {user?.streak_days || 1}-Day Streak
              </BadgePill>
              <BadgePill tone="blue">
                <Zap className="w-3 h-3" /> {user?.xp_points || 0} XP
              </BadgePill>
            </div>
            <h1 className="text-2xl sm:text-3xl font-bold text-white">
              Welcome back, <span className="gradient-text">{user?.full_name}</span>
            </h1>
            <p className="text-sm text-[#A5B4CF] max-w-2xl">
              Your Career Digital Twin is live. Track your technical skills, resume compatibility,
              mock interview fluency, and real placement opportunities from one unified command center.
            </p>
          </div>

          <div className="flex items-center gap-5 shrink-0">
            <CircularRing value={twin.readiness_score} size={112} stroke={9} label="Career Readiness" sublabel="Digital Twin" />
            <div className="space-y-2">
              <button onClick={() => onNavigate('digital-twin')} className="btn-neon px-4 py-2 rounded-xl text-xs flex items-center gap-1.5">
                Inspect Digital Twin <ArrowUpRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>
      </GlassCard>

      {/* Top Row: Resume Intelligence + Learning Progress + Recent Interview */}
      <div className="grid md:grid-cols-3 gap-5">
        {/* 3. Resume Intelligence Card */}
        <GlassCard hover onClick={() => onNavigate('resume')}>
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2 text-sm font-semibold text-white">
              <FileSearch className="w-4 h-4 text-[#00D4FF]" /> Resume Intelligence
            </div>
            <BadgePill tone={latestResume ? 'cyan' : 'amber'}>
              {latestResume ? 'Analyzed' : 'Pending'}
            </BadgePill>
          </div>
          {latestResume ? (
            <div className="flex items-center gap-4">
              <CircularRing value={latestResume.estimated_ats_score} size={82} stroke={7} sublabel="Est. Match" />
              <div className="min-w-0 flex-1 space-y-1">
                <div className="text-xs font-medium text-white truncate">{latestResume.filename}</div>
                <div className="text-xs text-[#A5B4CF]">Quality Score: {latestResume.quality_score}%</div>
                <div className="text-[11px] text-[#C4B5FD] truncate">
                  Missing: {latestResume.missing_skills?.slice(0, 2).join(', ') || 'None'}
                </div>
              </div>
            </div>
          ) : (
            <p className="text-xs text-[#A5B4CF]">Upload a PDF or DOCX resume to extract skills and get an estimated compatibility score.</p>
          )}
        </GlassCard>

        {/* 5. Learning Progress Card */}
        <GlassCard hover onClick={() => onNavigate('roadmap')}>
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2 text-sm font-semibold text-white">
              <Map className="w-4 h-4 text-[#8B5CF6]" /> Learning Roadmap
            </div>
            <BadgePill tone="purple">{activeRoadmap ? `${activeRoadmap.duration_days}d Plan` : 'Create Plan'}</BadgePill>
          </div>
          {activeRoadmap ? (
            <div className="flex items-center gap-4">
              <CircularRing value={activeRoadmap.completion_pct} size={82} stroke={7} sublabel="Done" />
              <div className="min-w-0 flex-1 space-y-1">
                <div className="text-xs font-medium text-white truncate">{activeRoadmap.title}</div>
                <div className="text-xs text-[#A5B4CF]">{activeRoadmap.tasks?.length || 0} daily tasks</div>
                <div className="text-[11px] text-[#00D4FF]">Click to continue next task →</div>
              </div>
            </div>
          ) : (
            <p className="text-xs text-[#A5B4CF]">Generate an adaptive 30, 60, or 90-day visual timeline tailored to your missing skills.</p>
          )}
        </GlassCard>

        {/* 7. Recent Interview Results Card */}
        <GlassCard hover onClick={() => onNavigate('interview')}>
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2 text-sm font-semibold text-white">
              <Mic className="w-4 h-4 text-[#4169FF]" /> Recent Mock Interview
            </div>
            <BadgePill tone="blue">{interviews.length} Sessions</BadgePill>
          </div>
          {recentInterview ? (
            <div className="flex items-center gap-4">
              <CircularRing value={recentInterview.overall_score} size={82} stroke={7} sublabel="Score" />
              <div className="min-w-0 flex-1 space-y-1">
                <div className="text-xs font-medium text-white">{recentInterview.category} Round</div>
                <div className="text-xs text-[#A5B4CF]">Communication: {recentInterview.communication_score}%</div>
                <div className="text-[11px] text-[#C4B5FD] line-clamp-2">{recentInterview.summary_feedback}</div>
              </div>
            </div>
          ) : (
            <p className="text-xs text-[#A5B4CF]">Practice timed HR, Technical, Python, Java, SQL, or AI/ML interviews with AI feedback.</p>
          )}
        </GlassCard>
      </div>

      {/* Middle Row: 4. Skill Radar & 9. Weekly Learning Activity */}
      <div className="grid lg:grid-cols-2 gap-6">
        <GlassCard>
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-base font-bold text-white">Technical Skill &amp; Readiness Radar</h2>
              <p className="text-xs text-[#A5B4CF]">Live 8-axis digital twin evaluation</p>
            </div>
            <button onClick={() => onNavigate('skill-graph')} className="text-xs text-[#00D4FF] hover:underline">
              Open Skill Graph →
            </button>
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart data={radarData}>
                <PolarGrid stroke="rgba(165, 180, 207, 0.2)" />
                <PolarAngleAxis dataKey="metric" tick={{ fill: '#C4B5FD', fontSize: 11 }} />
                <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fill: '#A5B4CF', fontSize: 10 }} />
                <Radar name="Readiness" dataKey="score" stroke="#00D4FF" fill="#4169FF" fillOpacity={0.4} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#10152B', borderColor: '#4169FF', borderRadius: 12, color: '#fff' }}
                />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        <GlassCard>
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-base font-bold text-white">Weekly Learning Activity (XP Velocity)</h2>
              <p className="text-xs text-[#A5B4CF]">
                7-day total: {analytics?.weekly_report?.total_xp_week || 0} XP across {analytics?.weekly_report?.actions_completed || 0} actions
              </p>
            </div>
            <button onClick={() => onNavigate('analytics')} className="text-xs text-[#00D4FF] hover:underline">
              Full Analytics →
            </button>
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={analytics?.daily_activity || []}>
                <defs>
                  <linearGradient id="xpGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#00D4FF" stopOpacity={0.5} />
                    <stop offset="95%" stopColor="#8B5CF6" stopOpacity={0.02} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(165,180,207,0.12)" />
                <XAxis dataKey="day" stroke="#A5B4CF" fontSize={12} />
                <YAxis stroke="#A5B4CF" fontSize={12} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#10152B', borderColor: '#00D4FF', borderRadius: 12, color: '#fff' }}
                />
                <Area type="monotone" dataKey="xp" stroke="#00D4FF" strokeWidth={2.5} fill="url(#xpGrad)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>
      </div>

      {/* Bottom Row: 6. Recommended Career Paths, 8. Live Jobs, 10. AI Mentor Quick-Access */}
      <div className="grid lg:grid-cols-3 gap-6">
        <GlassCard>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-white flex items-center gap-2">
              <Compass className="w-4 h-4 text-[#00D4FF]" /> Recommended Career Paths
            </h2>
            <button onClick={() => onNavigate('careers')} className="text-xs text-[#00D4FF] hover:underline">View All</button>
          </div>
          <div className="space-y-3">
            {recs.slice(0, 3).map((r) => (
              <div key={r.role} className="p-3 rounded-xl bg-[#080B1A]/75 border border-indigo-500/20">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-semibold text-white">{r.role}</span>
                  <BadgePill tone={r.fit_score >= 70 ? 'emerald' : 'cyan'}>{r.fit_score}% Fit</BadgePill>
                </div>
                <p className="text-xs text-[#A5B4CF] mt-1 line-clamp-2">{r.explanation}</p>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-white flex items-center gap-2">
              <Briefcase className="w-4 h-4 text-[#A855F7]" /> Verified Opportunities
            </h2>
            <button onClick={() => onNavigate('jobs-live')} className="text-xs text-[#00D4FF] hover:underline">Explore</button>
          </div>
          <div className="space-y-3">
            {jobs.slice(0, 3).map((j) => (
              <div key={j.id} className="p-3 rounded-xl bg-[#080B1A]/75 border border-indigo-500/20">
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <div className="text-sm font-semibold text-white truncate">{j.title}</div>
                    <div className="text-xs text-[#C4B5FD] truncate">{j.company} • {j.location}</div>
                  </div>
                  <a
                    href={j.apply_url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-[#00D4FF] hover:text-white shrink-0"
                    title="Open official listing"
                  >
                    <ExternalLink className="w-4 h-4" />
                  </a>
                </div>
                <div className="mt-2 flex items-center gap-2">
                  <BadgePill tone={j.source_type === 'live' ? 'emerald' : 'purple'}>{j.freshness_status}</BadgePill>
                  <span className="text-[11px] text-[#A5B4CF] truncate">{j.source_name}</span>
                </div>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard className="flex flex-col">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-base font-bold text-white flex items-center gap-2">
              <Bot className="w-4 h-4 text-[#00D4FF]" /> AI Mentor Quick-Access
            </h2>
            <button onClick={() => onNavigate('mentor')} className="text-xs text-[#00D4FF] hover:underline">Full Console</button>
          </div>
          <div className="flex flex-wrap gap-1.5 mb-3">
            {['What should I learn today?', 'Which skills am I missing?', 'Recommend a project'].map((q) => (
              <button
                key={q}
                onClick={() => handleQuickMentor(null, q)}
                className="text-[11px] px-2.5 py-1 rounded-full bg-[#4169FF]/15 border border-[#4169FF]/30 text-[#C4B5FD] hover:text-white hover:border-[#00D4FF]"
              >
                {q}
              </button>
            ))}
          </div>
          <div className="flex-1 rounded-xl bg-[#080B1A]/80 border border-indigo-500/20 p-3 text-xs text-slate-200 overflow-y-auto max-h-44 whitespace-pre-line">
            {asking
              ? 'Coordinating specialized career agents...'
              : quickReply?.reply || 'Ask any career question grounded in your actual resume, interview, and roadmap records.'}
          </div>
          <form onSubmit={handleQuickMentor} className="mt-3 flex gap-2">
            <input
              type="text"
              value={quickPrompt}
              onChange={(e) => setQuickPrompt(e.target.value)}
              placeholder="Ask SkillBridge AI..."
              className="flex-1 input-cyber px-3 py-2 text-xs"
            />
            <button type="submit" disabled={asking} className="btn-neon px-3 py-2 rounded-xl">
              <Send className="w-3.5 h-3.5" />
            </button>
          </form>
        </GlassCard>
      </div>
    </div>
  );
}


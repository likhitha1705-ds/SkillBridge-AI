import React, { useEffect, useState } from 'react';
import { Award, Flame, Trophy, Zap } from 'lucide-react';
import { apiRequest } from '../api/client';
import { BadgePill, GlassCard, SectionHeader } from '../components/CyberUI';

export default function GamificationPage() {
  const [data, setData] = useState(null);

  useEffect(() => {
    apiRequest('/gamification').then(setData).catch(() => {});
  }, []);

  if (!data) return null;

  return (
    <div className="space-y-6">
      <SectionHeader
        badge="Module 12 • XP, Streaks & Badges"
        title="Career Growth Gamification"
        subtitle="Earn XP across resume analysis, learning roadmaps, mock interviews, and career mentor sessions."
      />

      <div className="grid sm:grid-cols-3 gap-5">
        <GlassCard className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-2xl bg-[#4169FF]/20 border border-[#4169FF]/40 flex items-center justify-center text-[#00D4FF]">
            <Zap className="w-6 h-6" />
          </div>
          <div>
            <div className="text-xs text-[#A5B4CF]">Total Experience</div>
            <div className="text-2xl font-bold text-white">{data.xp_points} XP (Lvl {data.level})</div>
          </div>
        </GlassCard>
        <GlassCard className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-2xl bg-purple-500/20 border border-purple-500/40 flex items-center justify-center text-[#C4B5FD]">
            <Flame className="w-6 h-6" />
          </div>
          <div>
            <div className="text-xs text-[#A5B4CF]">Active Learning Streak</div>
            <div className="text-2xl font-bold text-white">{data.streak_days} Day(s)</div>
          </div>
        </GlassCard>
        <GlassCard className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-2xl bg-emerald-500/20 border border-emerald-500/40 flex items-center justify-center text-emerald-300">
            <Award className="w-6 h-6" />
          </div>
          <div>
            <div className="text-xs text-[#A5B4CF]">Unlocked Badges</div>
            <div className="text-2xl font-bold text-white">
              {data.badges.filter((b) => b.unlocked).length} / {data.badges.length}
            </div>
          </div>
        </GlassCard>
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        <GlassCard className="lg:col-span-2">
          <h2 className="text-base font-bold text-white mb-4">Achievement Badges</h2>
          <div className="grid sm:grid-cols-2 gap-3">
            {data.badges.map((b) => (
              <div
                key={b.badge_code}
                className={`p-3.5 rounded-xl border ${
                  b.unlocked
                    ? 'bg-gradient-to-br from-[#4169FF]/20 to-[#8B5CF6]/15 border-[#00D4FF]/50'
                    : 'bg-[#080B1A]/60 border-indigo-500/15 opacity-60'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="text-sm font-semibold text-white">{b.title}</span>
                  <BadgePill tone={b.unlocked ? 'emerald' : 'blue'}>+{b.xp_reward} XP</BadgePill>
                </div>
                <p className="text-xs text-[#A5B4CF] mt-1">{b.description}</p>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard>
          <h2 className="text-base font-bold text-white mb-4 flex items-center gap-2">
            <Trophy className="w-4 h-4 text-[#00D4FF]" /> Progress Leaderboard
          </h2>
          <div className="space-y-2.5">
            {data.leaderboard.map((row) => (
              <div
                key={row.rank}
                className={`p-3 rounded-xl border flex items-center justify-between text-xs ${
                  row.is_current_user ? 'bg-[#4169FF]/25 border-[#00D4FF]' : 'bg-[#080B1A]/75 border-indigo-500/20'
                }`}
              >
                <div>
                  <span className="font-bold text-[#00D4FF] mr-2">#{row.rank}</span>
                  <span className="font-semibold text-white">{row.name}</span>
                </div>
                <span className="font-mono text-[#C4B5FD]">{row.xp_points} XP</span>
              </div>
            ))}
          </div>
        </GlassCard>
      </div>
    </div>
  );
}


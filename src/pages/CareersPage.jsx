import React, { useEffect, useState } from 'react';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Compass, ExternalLink } from 'lucide-react';
import { apiRequest } from '../api/client';
import { BadgePill, GlassCard, SectionHeader } from '../components/CyberUI';

export default function CareersPage() {
  const [recs, setRecs] = useState([]);

  useEffect(() => {
    apiRequest('/career/recommendations').then(setRecs).catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <SectionHeader
        badge="Module 9 • Explainable Career Recommendation Engine"
        title="Explainable Career Path Matcher"
        subtitle="Transparent role fit analysis grounded in your current verified skills — with zero unsupported placement guarantees."
      />

      <GlassCard>
        <h2 className="text-base font-bold text-white mb-4">Role Alignment Comparison</h2>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={recs}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(165,180,207,0.12)" />
              <XAxis dataKey="role" stroke="#A5B4CF" fontSize={11} />
              <YAxis domain={[0, 100]} stroke="#A5B4CF" fontSize={11} />
              <Tooltip contentStyle={{ backgroundColor: '#10152B', borderColor: '#00D4FF', borderRadius: 12, color: '#fff' }} />
              <Bar dataKey="fit_score" fill="#4169FF" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </GlassCard>

      <div className="grid md:grid-cols-2 gap-5">
        {recs.map((r) => (
          <GlassCard key={r.role} className="space-y-3">
            <div className="flex items-start justify-between gap-2">
              <div>
                <h3 className="text-lg font-bold text-white flex items-center gap-2">
                  <Compass className="w-4 h-4 text-[#00D4FF]" /> {r.role}
                </h3>
                <p className="text-xs text-[#A5B4CF] mt-0.5">{r.description}</p>
              </div>
              <BadgePill tone={r.fit_score >= 70 ? 'emerald' : 'cyan'}>{r.fit_score}% Fit</BadgePill>
            </div>

            <p className="text-xs text-[#C4B5FD] p-3 rounded-xl bg-[#080B1A]/80 border border-indigo-500/20">
              {r.explanation}
            </p>

            <div className="grid grid-cols-2 gap-3 text-xs">
              <div>
                <div className="font-semibold text-emerald-300 mb-1">Skills You Have</div>
                <div className="flex flex-wrap gap-1">
                  {r.matched_skills.map((s) => <BadgePill key={s} tone="emerald">{s}</BadgePill>)}
                </div>
              </div>
              <div>
                <div className="font-semibold text-amber-300 mb-1">Missing Core Skills</div>
                <div className="flex flex-wrap gap-1">
                  {r.missing_skills.map((s) => <BadgePill key={s} tone="amber">{s}</BadgePill>)}
                </div>
              </div>
            </div>

            {r.next_to_learn?.length > 0 && (
              <div className="pt-2 border-t border-indigo-500/20 text-xs">
                <div className="font-semibold text-[#00D4FF] mb-1">What to Learn Next</div>
                <div className="flex flex-wrap gap-2">
                  {r.next_to_learn.map((item) =>
                    item.resources?.[0] ? (
                      <a
                        key={item.skill}
                        href={item.resources[0].url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-[#4169FF]/15 text-[#C4B5FD] hover:text-white"
                      >
                        {item.skill} <ExternalLink className="w-3 h-3" />
                      </a>
                    ) : (
                      <span key={item.skill} className="text-[#A5B4CF]">{item.skill}</span>
                    )
                  )}
                </div>
              </div>
            )}
          </GlassCard>
        ))}
      </div>
    </div>
  );
}


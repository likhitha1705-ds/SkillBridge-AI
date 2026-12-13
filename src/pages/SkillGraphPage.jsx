import React, { useEffect, useState } from 'react';
import { ExternalLink, GitBranch } from 'lucide-react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { BadgePill, GlassCard, SectionHeader } from '../components/CyberUI';

const ROLES = ['Software Developer', 'Python Developer', 'Full Stack Developer', 'Data Analyst', 'AI/ML Engineer', 'Software Tester', 'SQL Developer'];

export default function SkillGraphPage() {
  const { user } = useAuth();
  const [role, setRole] = useState(user?.profile?.target_role || 'Software Developer');
  const [graph, setGraph] = useState(null);
  const [selectedNode, setSelectedNode] = useState(null);

  useEffect(() => {
    apiRequest(`/career/skill-graph?target_role=${encodeURIComponent(role)}`)
      .then((g) => {
        setGraph(g);
        setSelectedNode(g.nodes?.find((n) => n.type === 'skill') || null);
      })
      .catch(() => {});
  }, [role]);

  const skillNodes = (graph?.nodes || []).filter((n) => n.type === 'skill');
  const prereqEdges = (graph?.edges || []).filter((e) => e.relation === 'prerequisite');

  return (
    <div className="space-y-6">
      <SectionHeader
        badge="Innovation 1 • Interactive Career Skill Graph"
        title="Career Skill Dependency Graph"
        subtitle="Explore how foundational skills unlock advanced capabilities, target roles, and curated learning resources."
        right={
          <select value={role} onChange={(e) => setRole(e.target.value)} className="input-cyber px-3 py-2 text-sm">
            {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
          </select>
        }
      />

      <div className="grid lg:grid-cols-3 gap-6">
        <GlassCard className="lg:col-span-2 space-y-5">
          <div className="flex items-center justify-between flex-wrap gap-2">
            <div className="text-sm font-bold text-white flex items-center gap-2">
              <GitBranch className="w-4 h-4 text-[#00D4FF]" /> Target Role Hub: <span className="text-[#00D4FF]">{graph?.target_role}</span>
            </div>
            <div className="flex items-center gap-2 text-xs">
              <BadgePill tone="emerald">Mastered (70%+)</BadgePill>
              <BadgePill tone="cyan">Learning</BadgePill>
              <BadgePill tone="rose">Missing</BadgePill>
            </div>
          </div>

          <div className="grid sm:grid-cols-2 md:grid-cols-3 gap-3">
            {skillNodes.map((n) => {
              const tone = n.status === 'mastered' ? 'emerald' : n.status === 'learning' ? 'cyan' : 'rose';
              const deps = prereqEdges.filter((e) => e.target === n.id).map((e) => e.source.replace('skill:', ''));
              return (
                <button
                  key={n.id}
                  onClick={() => setSelectedNode(n)}
                  className={`text-left p-3.5 rounded-xl border transition-all ${
                    selectedNode?.id === n.id
                      ? 'bg-[#4169FF]/25 border-[#00D4FF]'
                      : 'bg-[#080B1A]/80 border-indigo-500/20 hover:border-[#4169FF]'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-bold text-white">{n.label}</span>
                    <BadgePill tone={tone}>{n.proficiency}%</BadgePill>
                  </div>
                  <div className="text-[11px] text-[#A5B4CF] mt-1">{n.category}</div>
                  {deps.length > 0 && (
                    <div className="text-[10px] text-[#C4B5FD] mt-1.5">Requires: {deps.join(', ')}</div>
                  )}
                </button>
              );
            })}
          </div>
        </GlassCard>

        <GlassCard className="space-y-4">
          <h3 className="text-base font-bold text-white">Node Inspector</h3>
          {selectedNode ? (
            <div className="space-y-3 text-xs">
              <div className="text-lg font-bold text-[#00D4FF]">{selectedNode.label}</div>
              <div className="text-[#C4B5FD]">Category: {selectedNode.category} • Status: {selectedNode.status}</div>
              <div>
                <div className="font-semibold text-white mb-2">Recommended Resources</div>
                {(selectedNode.resources || []).length > 0 ? (
                  <div className="space-y-2">
                    {selectedNode.resources.map((r, i) => (
                      <a
                        key={i}
                        href={r.url}
                        target="_blank"
                        rel="noreferrer"
                        className="block p-2.5 rounded-xl bg-[#080B1A]/80 border border-indigo-500/20 hover:border-[#00D4FF]"
                      >
                        <div className="font-semibold text-white flex items-center justify-between">
                          {r.title} <ExternalLink className="w-3.5 h-3.5 text-[#00D4FF]" />
                        </div>
                        <div className="text-[11px] text-[#A5B4CF]">{r.type} • {r.provider}</div>
                      </a>
                    ))}
                  </div>
                ) : (
                  <p className="text-[#A5B4CF]">No external links cataloged for this node yet.</p>
                )}
              </div>
            </div>
          ) : (
            <p className="text-xs text-[#A5B4CF]">Click any skill node to inspect prerequisites and resources.</p>
          )}
        </GlassCard>
      </div>
    </div>
  );
}


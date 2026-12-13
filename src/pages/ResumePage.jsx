import React, { useEffect, useState } from 'react';
import { AlertCircle, CheckCircle2, Download, FileText, Sparkles, Upload } from 'lucide-react';
import { apiRequest, getToken } from '../api/client';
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

export default function ResumePage() {
  const { user, refreshUser } = useAuth();
  const [targetRole, setTargetRole] = useState(user?.profile?.target_role || 'Software Developer');
  const [file, setFile] = useState(null);
  const [pastedText, setPastedText] = useState('');
  const [analysis, setAnalysis] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const loadHistory = async () => {
    try {
      const h = await apiRequest('/resumes/history');
      setHistory(h);
      if (h.length > 0 && !analysis) setAnalysis(h[0]);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) {
      setError('Select a PDF, DOCX, or TXT resume file first.');
      return;
    }
    setError('');
    setLoading(true);
    try {
      const fd = new FormData();
      fd.append('file', file);
      fd.append('target_role', targetRole);
      const res = await apiRequest('/resumes/upload', { method: 'POST', body: fd });
      setAnalysis(res);
      await loadHistory();
      await refreshUser();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleAnalyzeText = async () => {
    if (pastedText.trim().length < 30) {
      setError('Paste at least 30 characters of resume text.');
      return;
    }
    setError('');
    setLoading(true);
    try {
      const res = await apiRequest('/resumes/analyze-text', {
        method: 'POST',
        body: JSON.stringify({ resume_text: pastedText, target_role: targetRole }),
      });
      setAnalysis(res);
      await loadHistory();
      await refreshUser();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadReport = async (id) => {
    const resp = await fetch(`/api/resumes/${id}/report`, {
      headers: { Authorization: `Bearer ${getToken()}` },
    });
    const text = await resp.text();
    const blob = new Blob([text], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `SkillBridge_Resume_Report_${id}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <SectionHeader
        badge="Module 2 • PyMuPDF + python-docx + NLP"
        title="AI Resume Intelligence"
        subtitle="Upload PDF or DOCX resumes for structured section extraction, estimated ATS-style compatibility, missing skill alerts, and bullet rewriting."
      />

      <div className="grid lg:grid-cols-3 gap-6">
        <GlassCard className="space-y-4">
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <Upload className="w-4 h-4 text-[#00D4FF]" /> Upload or Paste Resume
          </h2>
          <div>
            <label className="block text-xs text-[#C4B5FD] mb-1">Target Role</label>
            <select value={targetRole} onChange={(e) => setTargetRole(e.target.value)} className="w-full input-cyber px-3 py-2 text-sm">
              {ROLES.map((r) => (
                <option key={r} value={r}>{r}</option>
              ))}
            </select>
          </div>

          <form onSubmit={handleUpload} className="space-y-3">
            <label className="block border border-dashed border-[#4169FF]/50 rounded-xl p-4 text-center cursor-pointer hover:border-[#00D4FF] bg-[#080B1A]/60">
              <input
                type="file"
                accept=".pdf,.docx,.txt"
                className="hidden"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
              />
              <FileText className="w-6 h-6 text-[#00D4FF] mx-auto mb-1" />
              <div className="text-xs font-medium text-white">{file ? file.name : 'Choose PDF, DOCX, or TXT (max 5MB)'}</div>
            </label>
            <button type="submit" disabled={loading} className="w-full btn-neon py-2.5 rounded-xl text-sm">
              {loading ? 'Extracting & Analyzing...' : 'Analyze Uploaded File'}
            </button>
          </form>

          <div className="pt-3 border-t border-indigo-500/20 space-y-2">
            <label className="block text-xs text-[#C4B5FD]">Or Paste Resume Text</label>
            <textarea
              rows={5}
              value={pastedText}
              onChange={(e) => setPastedText(e.target.value)}
              placeholder="Paste resume summary, skills, education, and projects..."
              className="w-full input-cyber p-3 text-xs"
            />
            <button type="button" onClick={handleAnalyzeText} disabled={loading} className="w-full btn-ghost-neon py-2 rounded-xl text-xs font-semibold">
              Analyze Pasted Text
            </button>
          </div>

          {error && (
            <div className="p-3 rounded-xl bg-rose-500/15 border border-rose-500/40 text-xs text-rose-200 flex items-center gap-2">
              <AlertCircle className="w-4 h-4 shrink-0" /> {error}
            </div>
          )}

          {history.length > 0 && (
            <div className="pt-3 border-t border-indigo-500/20">
              <div className="text-xs font-semibold text-[#C4B5FD] mb-2">Past Analyses</div>
              <div className="space-y-1.5 max-h-40 overflow-y-auto">
                {history.map((h) => (
                  <button
                    key={h.id}
                    onClick={() => setAnalysis(h)}
                    className={`w-full text-left px-3 py-2 rounded-xl text-xs border flex items-center justify-between ${
                      analysis?.id === h.id ? 'bg-[#4169FF]/20 border-[#00D4FF]/50 text-white' : 'bg-[#080B1A]/60 border-indigo-500/15 text-[#A5B4CF]'
                    }`}
                  >
                    <span className="truncate">{h.filename}</span>
                    <span className="text-[#00D4FF] font-semibold">{h.estimated_ats_score}%</span>
                  </button>
                ))}
              </div>
            </div>
          )}
        </GlassCard>

        <div className="lg:col-span-2 space-y-5">
          {analysis ? (
            <>
              <GlassCard>
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-indigo-500/20">
                  <div>
                    <div className="text-lg font-bold text-white">{analysis.filename}</div>
                    <div className="text-xs text-[#A5B4CF]">Evaluated for {analysis.target_role}</div>
                  </div>
                  <button onClick={() => handleDownloadReport(analysis.id)} className="btn-ghost-neon px-3.5 py-2 rounded-xl text-xs flex items-center gap-1.5">
                    <Download className="w-3.5 h-3.5" /> Download Report (.md)
                  </button>
                </div>

                <div className="grid sm:grid-cols-2 gap-6 py-5 items-center">
                  <div className="flex justify-around">
                    <CircularRing value={analysis.estimated_ats_score} size={104} label="Estimated Compatibility" sublabel="Heuristic" />
                    <CircularRing value={analysis.quality_score} size={104} label="Resume Quality" sublabel="Structure" />
                  </div>
                  <div className="p-3.5 rounded-xl bg-[#4169FF]/10 border border-[#4169FF]/30 text-xs text-[#C4B5FD] leading-relaxed">
                    <strong className="text-[#00D4FF] block mb-1">Transparency Notice</strong>
                    This score is an <strong>estimated compatibility score</strong> based on skill coverage, section completeness, and impact metrics — not an official proprietary ATS vendor score.
                  </div>
                </div>

                <div className="grid sm:grid-cols-2 gap-4">
                  <div>
                    <div className="text-xs font-semibold text-emerald-300 mb-2">Identified Technical Skills ({analysis.extracted_skills?.length || 0})</div>
                    <div className="flex flex-wrap gap-1.5">
                      {(analysis.extracted_skills || []).map((s) => (
                        <BadgePill key={s.name} tone="emerald"><CheckCircle2 className="w-3 h-3" /> {s.name}</BadgePill>
                      ))}
                    </div>
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-amber-300 mb-2">Missing / Recommended Skills</div>
                    <div className="flex flex-wrap gap-1.5">
                      {(analysis.missing_skills || []).length > 0 ? (
                        analysis.missing_skills.map((m) => <BadgePill key={m} tone="amber">{m}</BadgePill>)
                      ) : (
                        <span className="text-xs text-[#A5B4CF]">No major missing skills detected!</span>
                      )}
                    </div>
                  </div>
                </div>
              </GlassCard>

              <div className="grid sm:grid-cols-3 gap-4">
                {[
                  ['Education Detected', analysis.education],
                  ['Experience Signals', analysis.experience],
                  ['Projects Detected', analysis.projects],
                ].map(([heading, items]) => (
                  <GlassCard key={heading}>
                    <div className="text-xs font-semibold text-[#00D4FF] mb-2">{heading}</div>
                    {(items || []).length > 0 ? (
                      <ul className="space-y-1.5 text-xs text-slate-200 list-disc pl-4">
                        {items.slice(0, 4).map((it, idx) => <li key={idx}>{it}</li>)}
                      </ul>
                    ) : (
                      <p className="text-xs text-[#A5B4CF]">No explicit lines extracted for this section.</p>
                    )}
                  </GlassCard>
                ))}
              </div>

              <GlassCard className="space-y-4">
                <h3 className="text-sm font-bold text-white flex items-center gap-2">
                  <Sparkles className="w-4 h-4 text-[#A855F7]" /> Actionable Suggestions &amp; Bullet Rewriter
                </h3>
                <ul className="space-y-1.5 text-xs text-[#C4B5FD] list-disc pl-4">
                  {(analysis.suggestions || []).map((s, idx) => <li key={idx}>{s}</li>)}
                </ul>
                {(analysis.rewritten_bullets || []).length > 0 && (
                  <div className="space-y-2.5 pt-2">
                    {analysis.rewritten_bullets.map((b, idx) => (
                      <div key={idx} className="p-3 rounded-xl bg-[#080B1A]/80 border border-indigo-500/20 text-xs space-y-1">
                        <div className="text-[#A5B4CF] line-through">Before: {b.original}</div>
                        <div className="text-emerald-300 font-medium">After: {b.improved}</div>
                      </div>
                    ))}
                  </div>
                )}
              </GlassCard>
            </>
          ) : (
            <GlassCard className="p-12 text-center text-[#A5B4CF]">
              Upload a PDF or DOCX resume on the left to unlock structured extraction, estimated compatibility scoring, and bullet rewriting.
            </GlassCard>
          )}
        </div>
      </div>
    </div>
  );
}


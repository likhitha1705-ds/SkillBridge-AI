import React, { useEffect, useState } from 'react';
import { CheckCircle2, Clock, Play, Send, Volume2 } from 'lucide-react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { BadgePill, CircularRing, GlassCard, SectionHeader } from '../components/CyberUI';

const CATEGORIES = [
  'HR',
  'Technical',
  'Python',
  'Java',
  'SQL',
  'Web Development',
  'AI/ML',
  'Software Testing',
  'Company-Specific',
];

export default function InterviewPage() {
  const { refreshUser } = useAuth();
  const [category, setCategory] = useState('Technical');
  const [difficulty, setDifficulty] = useState('Intermediate');
  const [targetCompany, setTargetCompany] = useState('Bengaluru Tech Startup');
  const [session, setSession] = useState(null);
  const [qIndex, setQIndex] = useState(0);
  const [answer, setAnswer] = useState('');
  const [timer, setTimer] = useState(0);
  const [feedback, setFeedback] = useState(null);
  const [history, setHistory] = useState([]);
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState('');

  const loadHistory = async () => {
    const h = await apiRequest('/interviews/history').catch(() => []);
    setHistory(h);
  };

  useEffect(() => {
    loadHistory();
    return () => {
      if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, []);

  useEffect(() => {
    if (!session || feedback) return;
    const id = setInterval(() => setTimer((t) => (t > 0 ? t - 1 : 0)), 1000);
    return () => clearInterval(id);
  }, [session, qIndex, feedback]);

  const startSession = async () => {
    setSubmitError('');
    try {
      const res = await apiRequest('/interviews/start', {
        method: 'POST',
        body: JSON.stringify({ category, difficulty, target_company: targetCompany }),
      });
      setSession(res);
      setQIndex(0);
      setAnswer('');
      setFeedback(null);
      setTimer(res.questions[0]?.time_limit_sec || 120);
    } catch (err) {
      setSubmitError(err.message || 'Could not start interview session.');
    }
  };

  const speakQuestion = (qText) => {
    if (!('speechSynthesis' in window) || !qText) return;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(new SpeechSynthesisUtterance(qText));
  };

  const submitAnswer = async () => {
    const finalPayloadText = answer.trim();
    if (!finalPayloadText) {
      setSubmitError('Please type your answer before submitting.');
      return;
    }
    setSubmitError('');
    setSubmitting(true);
    try {
      const limit = session.questions[qIndex]?.time_limit_sec || 120;
      const elapsed = Math.max(5, limit - timer);
      const res = await apiRequest(`/interviews/${session.session_id}/answer`, {
        method: 'POST',
        body: JSON.stringify({
          question_index: qIndex,
          user_answer: finalPayloadText,
          answer_mode: 'text',
          duration_seconds: elapsed,
        }),
      });
      setFeedback(res);
      if (res.session_status === 'completed') {
        await loadHistory();
        await refreshUser();
      }
    } catch (err) {
      setSubmitError(err.message || 'Failed to submit interview answer.');
    } finally {
      setSubmitting(false);
    }
  };

  const nextQuestion = () => {
    const nextIdx = qIndex + 1;
    if (nextIdx < session.questions.length) {
      setQIndex(nextIdx);
      setAnswer('');
      setSubmitError('');
      setFeedback(null);
      setTimer(session.questions[nextIdx]?.time_limit_sec || 120);
    } else {
      setSession(null);
      setFeedback(null);
    }
  };

  const exitSession = () => {
    if ('speechSynthesis' in window) window.speechSynthesis.cancel();
    setSession(null);
    setFeedback(null);
    setAnswer('');
    setSubmitError('');
  };

  const currentQ = session?.questions?.[qIndex];

  return (
    <div className="space-y-6">
      <SectionHeader
        badge="Module 5 • Timed AI Evaluator"
        title="AI Mock Interview Simulator"
        subtitle="Practice one question at a time under realistic timers across 9 technical, HR, and company-specific tracks."
      />

      {!session ? (
        <div className="grid lg:grid-cols-3 gap-6">
          <GlassCard className="space-y-4">
            <h2 className="text-base font-bold text-white">Configure Interview Round</h2>
            <div>
              <label className="block text-xs text-[#C4B5FD] mb-1">Category</label>
              <select value={category} onChange={(e) => setCategory(e.target.value)} className="w-full input-cyber px-3 py-2.5 text-sm">
                {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs text-[#C4B5FD] mb-1">Difficulty</label>
              <select value={difficulty} onChange={(e) => setDifficulty(e.target.value)} className="w-full input-cyber px-3 py-2.5 text-sm">
                {['Beginner', 'Intermediate', 'Advanced'].map((d) => <option key={d} value={d}>{d}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs text-[#C4B5FD] mb-1">Target Company / Context</label>
              <input
                type="text"
                value={targetCompany}
                onChange={(e) => setTargetCompany(e.target.value)}
                className="w-full input-cyber px-3 py-2.5 text-sm"
              />
            </div>
            {submitError && (
              <div className="p-3 rounded-xl bg-rose-500/15 border border-rose-500/40 text-xs text-rose-200">
                {submitError}
              </div>
            )}
            <button onClick={startSession} className="w-full btn-neon py-3 rounded-xl text-sm flex items-center justify-center gap-2">
              <Play className="w-4 h-4" /> Start Timed Interview
            </button>
          </GlassCard>

          <GlassCard className="lg:col-span-2">
            <h2 className="text-base font-bold text-white mb-4">Interview History &amp; Performance Reports</h2>
            {history.length === 0 ? (
              <p className="text-sm text-[#A5B4CF]">No interview rounds recorded yet. Start your first session on the left.</p>
            ) : (
              <div className="space-y-3 max-h-[420px] overflow-y-auto pr-1">
                {history.map((s) => (
                  <div key={s.id} className="p-4 rounded-xl bg-[#080B1A]/80 border border-indigo-500/20 space-y-2">
                    <div className="flex items-center justify-between flex-wrap gap-2">
                      <div>
                        <span className="text-sm font-bold text-white">{s.category}</span>
                        <span className="text-xs text-[#A5B4CF] ml-2">({s.difficulty} • {s.target_company})</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <BadgePill tone={s.overall_score >= 75 ? 'emerald' : 'cyan'}>Overall: {s.overall_score}%</BadgePill>
                        <BadgePill tone="purple">Comm: {s.communication_score}%</BadgePill>
                      </div>
                    </div>
                    <p className="text-xs text-[#C4B5FD]">{s.summary_feedback}</p>
                  </div>
                ))}
              </div>
            )}
          </GlassCard>
        </div>
      ) : (
        <GlassCard className="space-y-5">
          <div className="flex items-center justify-between flex-wrap gap-3 pb-3 border-b border-indigo-500/20">
            <div className="flex items-center gap-2">
              <BadgePill tone="cyan">{session.category}</BadgePill>
              <span className="text-xs text-[#A5B4CF]">
                Question {qIndex + 1} of {session.total_questions}
              </span>
            </div>
            <div className={`flex items-center gap-1.5 text-sm font-mono font-semibold ${timer < 20 ? 'text-rose-400' : 'text-[#00D4FF]'}`}>
              <Clock className="w-4 h-4" /> {Math.floor(timer / 60)}:{String(timer % 60).padStart(2, '0')}
            </div>
          </div>

          <div className="p-4 rounded-2xl bg-[#080B1A]/90 border border-[#4169FF]/35 flex items-start justify-between gap-4">
            <p className="text-base sm:text-lg font-medium text-white">{currentQ?.question}</p>
            {'speechSynthesis' in window && (
              <button onClick={() => speakQuestion(currentQ?.question)} className="btn-ghost-neon p-2 rounded-xl shrink-0" title="Read question aloud">
                <Volume2 className="w-4 h-4" />
              </button>
            )}
          </div>

          {!feedback ? (
            <div className="space-y-3">
              <textarea
                rows={6}
                value={answer}
                onChange={(e) => setAnswer(e.target.value)}
                placeholder="Type your structured answer here..."
                className="w-full input-cyber p-4 text-sm"
              />
              {submitError && (
                <div className="p-2.5 rounded-xl bg-rose-500/15 border border-rose-500/35 text-xs text-rose-200">
                  {submitError}
                </div>
              )}
              <div className="flex items-center justify-between flex-wrap gap-3">
                <button type="button" onClick={exitSession} className="text-xs text-[#A5B4CF] hover:text-white">
                  Exit Session
                </button>
                <button
                  type="button"
                  onClick={submitAnswer}
                  disabled={submitting || !answer.trim()}
                  className="btn-neon px-6 py-2.5 rounded-xl text-sm flex items-center gap-2"
                >
                  {submitting ? 'Evaluating...' : 'Submit Answer'} <Send className="w-4 h-4" />
                </button>
              </div>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="flex flex-wrap items-center justify-around gap-4 py-2">
                <CircularRing value={feedback.evaluation_score} size={96} label="Overall Score" />
                <CircularRing value={feedback.technical_score} size={96} label="Technical Depth" />
                <CircularRing value={feedback.communication_score} size={96} label="Communication" />
              </div>
              <div className="grid sm:grid-cols-2 gap-4 text-xs">
                <div className="p-3.5 rounded-xl bg-[#080B1A]/80 border border-indigo-500/20">
                  <div className="font-semibold text-[#00D4FF] mb-1">Correctness Feedback</div>
                  <p className="text-slate-200">{feedback.correctness_feedback}</p>
                </div>
                <div className="p-3.5 rounded-xl bg-[#080B1A]/80 border border-indigo-500/20">
                  <div className="font-semibold text-[#A855F7] mb-1">Communication Feedback</div>
                  <p className="text-slate-200">{feedback.communication_feedback}</p>
                </div>
              </div>
              <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-xs">
                <div className="font-semibold text-emerald-300 mb-1 flex items-center gap-1.5">
                  <CheckCircle2 className="w-4 h-4" /> Suggested Improved Answer
                </div>
                <p className="text-slate-100 leading-relaxed">{feedback.improved_answer}</p>
              </div>
              <div className="flex justify-end">
                <button onClick={nextQuestion} className="btn-neon px-6 py-2.5 rounded-xl text-sm">
                  {qIndex + 1 < session.questions.length ? 'Next Question →' : 'Finish & View History'}
                </button>
              </div>
            </div>
          )}
        </GlassCard>
      )}
    </div>
  );
}

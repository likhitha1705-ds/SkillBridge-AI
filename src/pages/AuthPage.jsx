import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { ArrowRight, Cpu, Lock, Mail, ShieldCheck, Sparkles, User } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const ROLES = [
  'Software Developer',
  'Python Developer',
  'Full Stack Developer',
  'Data Analyst',
  'AI/ML Engineer',
  'Software Tester',
  'SQL Developer',
];

export default function AuthPage() {
  const { login, register } = useAuth();
  const [mode, setMode] = useState('login');
  const [form, setForm] = useState({
    full_name: '',
    email: '',
    password: '',
    target_role: 'Software Developer',
    degree: 'B.E. / B.Tech in Computer Science',
    college: '',
  });
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      if (mode === 'login') {
        await login(form.email, form.password);
      } else {
        await register(form);
      }
    } catch (err) {
      setError(err.message || 'Authentication failed');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDemoLogin = async () => {
    setError('');
    setSubmitting(true);
    try {
      await login('demo@skillbridge.ai', 'SkillBridge@2026');
    } catch (err) {
      setError(err.message || 'Demo login failed');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen cyber-grid-bg flex items-center justify-center p-4 sm:p-8">
      <div className="max-w-5xl w-full grid lg:grid-cols-2 gap-8 items-center">
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.45 }}
          className="space-y-6"
        >
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#4169FF]/15 border border-[#00D4FF]/35 text-xs font-semibold text-[#00D4FF]">
            <Sparkles className="w-3.5 h-3.5" /> NEXT-GEN CAREER INTELLIGENCE PLATFORM
          </div>
          <h1 className="text-4xl sm:text-5xl font-bold leading-tight text-white">
            Your Personal <span className="gradient-text">AI Career Command Center</span>
          </h1>
          <p className="text-[#A5B4CF] text-base leading-relaxed">
            Analyze resumes with PyMuPDF &amp; NLP, practice
            AI mock interviews, build 30/60/90-day roadmaps, and discover verified placements.
          </p>

          <div className="grid grid-cols-2 gap-3 pt-2">
            {[
              ['Digital Twin', '8-dimension readiness radar'],
              ['6-Agent Mentor', 'Ollama + Rule/NLP engine'],
              ['Mock Interview', 'Timed AI evaluator'],
              ['Live Jobs', 'Real APIs + India hubs'],
            ].map(([title, desc]) => (
              <div key={title} className="glass-card rounded-xl p-3.5">
                <div className="text-sm font-semibold text-[#00D4FF]">{title}</div>
                <div className="text-xs text-[#A5B4CF] mt-0.5">{desc}</div>
              </div>
            ))}
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45, delay: 0.1 }}
          className="glass-card rounded-3xl p-6 sm:p-8 border-[#4169FF]/35"
        >
          <div className="flex items-center justify-between mb-6">
            <div className="flex gap-2 p-1 rounded-xl bg-[#080B1A] border border-indigo-500/25">
              <button
                type="button"
                onClick={() => {
                  setMode('login');
                  setError('');
                }}
                className={`px-4 py-1.5 rounded-lg text-sm font-semibold transition-all ${
                  mode === 'login' ? 'bg-[#4169FF] text-white' : 'text-[#A5B4CF] hover:text-white'
                }`}
              >
                Sign In
              </button>
              <button
                type="button"
                onClick={() => {
                  setMode('register');
                  setError('');
                }}
                className={`px-4 py-1.5 rounded-lg text-sm font-semibold transition-all ${
                  mode === 'register' ? 'bg-[#4169FF] text-white' : 'text-[#A5B4CF] hover:text-white'
                }`}
              >
                Create Account
              </button>
            </div>
            <ShieldCheck className="w-5 h-5 text-[#00D4FF]" />
          </div>

          {error && (
            <div className="mb-4 p-3 rounded-xl bg-rose-500/15 border border-rose-500/40 text-xs text-rose-200">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === 'register' && (
              <>
                <div>
                  <label className="block text-xs font-medium text-[#C4B5FD] mb-1.5">Full Name</label>
                  <div className="relative">
                    <User className="w-4 h-4 text-[#A5B4CF] absolute left-3 top-1/2 -translate-y-1/2" />
                    <input
                      required
                      type="text"
                      value={form.full_name}
                      onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                      placeholder="e.g., Ananya Rao"
                      className="w-full input-cyber pl-9 pr-3 py-2.5 text-sm"
                    />
                  </div>
                </div>
                <div className="grid sm:grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs font-medium text-[#C4B5FD] mb-1.5">Target Role</label>
                    <select
                      value={form.target_role}
                      onChange={(e) => setForm({ ...form, target_role: e.target.value })}
                      className="w-full input-cyber px-3 py-2.5 text-sm"
                    >
                      {ROLES.map((r) => (
                        <option key={r} value={r}>{r}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-[#C4B5FD] mb-1.5">College / University</label>
                    <input
                      type="text"
                      value={form.college}
                      onChange={(e) => setForm({ ...form, college: e.target.value })}
                      placeholder="e.g., VTU Mysuru"
                      className="w-full input-cyber px-3 py-2.5 text-sm"
                    />
                  </div>
                </div>
              </>
            )}

            <div>
              <label className="block text-xs font-medium text-[#C4B5FD] mb-1.5">Email Address</label>
              <div className="relative">
                <Mail className="w-4 h-4 text-[#A5B4CF] absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  required
                  type="email"
                  value={form.email}
                  onChange={(e) => setForm({ ...form, email: e.target.value })}
                  placeholder="student@university.edu"
                  className="w-full input-cyber pl-9 pr-3 py-2.5 text-sm"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-[#C4B5FD] mb-1.5">Password</label>
              <div className="relative">
                <Lock className="w-4 h-4 text-[#A5B4CF] absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  required
                  minLength={6}
                  type="password"
                  value={form.password}
                  onChange={(e) => setForm({ ...form, password: e.target.value })}
                  placeholder="••••••••"
                  className="w-full input-cyber pl-9 pr-3 py-2.5 text-sm"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="w-full btn-neon py-3 rounded-xl flex items-center justify-center gap-2 text-sm"
            >
              {submitting ? 'Authenticating...' : mode === 'login' ? 'Launch Command Center' : 'Create Student Account'}
              <ArrowRight className="w-4 h-4" />
            </button>
          </form>

          <div className="mt-5 pt-5 border-t border-indigo-500/20">
            <button
              type="button"
              onClick={handleDemoLogin}
              disabled={submitting}
              className="w-full btn-ghost-neon py-2.5 rounded-xl flex items-center justify-center gap-2 text-xs font-semibold"
            >
              <Cpu className="w-4 h-4 text-[#00D4FF]" />
              Quick Demo Access (Ananya Rao — Seeded Student Account)
            </button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}


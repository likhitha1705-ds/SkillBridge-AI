import React, { useEffect, useState } from 'react';
import { Plus, Save, Trash2, UserCircle } from 'lucide-react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { BadgePill, GlassCard, SectionHeader } from '../components/CyberUI';

const ROLES = ['Software Developer', 'Python Developer', 'Full Stack Developer', 'Data Analyst', 'AI/ML Engineer', 'Software Tester', 'SQL Developer'];

export default function ProfilePage() {
  const { user, setUser, refreshUser } = useAuth();
  const [form, setForm] = useState({
    full_name: user?.full_name || '',
    degree: user?.profile?.degree || '',
    college: user?.profile?.college || '',
    graduation_year: user?.profile?.graduation_year || '',
    cgpa: user?.profile?.cgpa || '',
    experience_level: user?.profile?.experience_level || '',
    target_role: user?.profile?.target_role || 'Software Developer',
    preferred_locations: user?.profile?.preferred_locations || '',
    bio: user?.profile?.bio || '',
    github_url: user?.profile?.github_url || '',
    linkedin_url: user?.profile?.linkedin_url || '',
    weekly_goal_hours: user?.profile?.weekly_goal_hours || 12,
  });
  const [catalogSkills, setCatalogSkills] = useState([]);
  const [newSkill, setNewSkill] = useState({ name: 'Python', proficiency: 75 });
  const [savedMsg, setSavedMsg] = useState('');

  useEffect(() => {
    apiRequest('/catalog/meta').then((m) => setCatalogSkills(m.skills || [])).catch(() => {});
  }, []);

  const handleSaveProfile = async (e) => {
    e.preventDefault();
    const updated = await apiRequest('/profile', { method: 'PUT', body: JSON.stringify(form) });
    setUser(updated);
    setSavedMsg('Profile saved successfully.');
    setTimeout(() => setSavedMsg(''), 3000);
  };

  const handleAddSkill = async (e) => {
    e.preventDefault();
    const updated = await apiRequest('/skills', { method: 'POST', body: JSON.stringify(newSkill) });
    setUser(updated);
  };

  const handleDeleteSkill = async (id) => {
    await apiRequest(`/skills/${id}`, { method: 'DELETE' });
    await refreshUser();
  };

  return (
    <div className="space-y-6">
      <SectionHeader
        badge="Module 1 • Student Identity & Skill Inventory"
        title="Student Profile &amp; Portfolio"
        subtitle="Manage your academic background, career preferences, technical skills, and saved portfolio projects."
      />

      <div className="grid lg:grid-cols-3 gap-6">
        <GlassCard className="lg:col-span-2">
          <form onSubmit={handleSaveProfile} className="space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-base font-bold text-white flex items-center gap-2">
                <UserCircle className="w-4 h-4 text-[#00D4FF]" /> Academic &amp; Career Preferences
              </h2>
              {savedMsg && <span className="text-xs text-emerald-300">{savedMsg}</span>}
            </div>
            <div className="grid sm:grid-cols-2 gap-3 text-xs">
              <div>
                <label className="block text-[#C4B5FD] mb-1">Full Name</label>
                <input value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} className="w-full input-cyber px-3 py-2" />
              </div>
              <div>
                <label className="block text-[#C4B5FD] mb-1">Target Role</label>
                <select value={form.target_role} onChange={(e) => setForm({ ...form, target_role: e.target.value })} className="w-full input-cyber px-3 py-2">
                  {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-[#C4B5FD] mb-1">Degree</label>
                <input value={form.degree} onChange={(e) => setForm({ ...form, degree: e.target.value })} className="w-full input-cyber px-3 py-2" />
              </div>
              <div>
                <label className="block text-[#C4B5FD] mb-1">College / University</label>
                <input value={form.college} onChange={(e) => setForm({ ...form, college: e.target.value })} className="w-full input-cyber px-3 py-2" />
              </div>
              <div>
                <label className="block text-[#C4B5FD] mb-1">Graduation Year</label>
                <input value={form.graduation_year} onChange={(e) => setForm({ ...form, graduation_year: e.target.value })} className="w-full input-cyber px-3 py-2" />
              </div>
              <div>
                <label className="block text-[#C4B5FD] mb-1">CGPA / Percentage</label>
                <input value={form.cgpa} onChange={(e) => setForm({ ...form, cgpa: e.target.value })} className="w-full input-cyber px-3 py-2" />
              </div>
              <div>
                <label className="block text-[#C4B5FD] mb-1">Preferred Locations</label>
                <input value={form.preferred_locations} onChange={(e) => setForm({ ...form, preferred_locations: e.target.value })} className="w-full input-cyber px-3 py-2" />
              </div>
              <div>
                <label className="block text-[#C4B5FD] mb-1">GitHub URL</label>
                <input value={form.github_url} onChange={(e) => setForm({ ...form, github_url: e.target.value })} className="w-full input-cyber px-3 py-2" />
              </div>
            </div>
            <div>
              <label className="block text-xs text-[#C4B5FD] mb-1">Bio / Career Objective</label>
              <textarea rows={3} value={form.bio} onChange={(e) => setForm({ ...form, bio: e.target.value })} className="w-full input-cyber p-3 text-xs" />
            </div>
            <button type="submit" className="btn-neon px-5 py-2.5 rounded-xl text-xs flex items-center gap-2">
              <Save className="w-4 h-4" /> Save Profile Changes
            </button>
          </form>
        </GlassCard>

        <GlassCard className="space-y-4">
          <h2 className="text-base font-bold text-white">Technical Skills Inventory</h2>
          <form onSubmit={handleAddSkill} className="space-y-2 pb-3 border-b border-indigo-500/20">
            <select value={newSkill.name} onChange={(e) => setNewSkill({ ...newSkill, name: e.target.value })} className="w-full input-cyber px-3 py-2 text-xs">
              {catalogSkills.map((s) => <option key={s.name} value={s.name}>{s.name} ({s.category})</option>)}
            </select>
            <div className="flex items-center justify-between text-xs text-[#C4B5FD]">
              <span>Proficiency: {newSkill.proficiency}%</span>
              <input
                type="range"
                min={20}
                max={100}
                value={newSkill.proficiency}
                onChange={(e) => setNewSkill({ ...newSkill, proficiency: Number(e.target.value) })}
              />
            </div>
            <button type="submit" className="w-full btn-ghost-neon py-2 rounded-xl text-xs font-semibold flex items-center justify-center gap-1.5">
              <Plus className="w-3.5 h-3.5" /> Add / Update Skill
            </button>
          </form>

          <div className="space-y-2 max-h-80 overflow-y-auto">
            {(user?.skills || []).map((s) => (
              <div key={s.id} className="p-2.5 rounded-xl bg-[#080B1A]/80 border border-indigo-500/20 flex items-center justify-between text-xs">
                <div>
                  <div className="font-semibold text-white">{s.name}</div>
                  <div className="text-[11px] text-[#A5B4CF]">{s.category} • {s.proficiency}%</div>
                </div>
                <button onClick={() => handleDeleteSkill(s.id)} className="text-[#A5B4CF] hover:text-rose-400">
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            ))}
          </div>
        </GlassCard>
      </div>

      {/* Portfolio Projects */}
      <GlassCard>
        <h3 className="text-base font-bold text-white mb-3">Saved Portfolio Projects</h3>
        {(user?.portfolio_projects || []).length > 0 ? (
          <div className="grid sm:grid-cols-3 gap-4">
            {user.portfolio_projects.map((p) => (
              <div key={p.id} className="p-3.5 rounded-xl bg-[#080B1A]/80 border border-indigo-500/20 space-y-2">
                <div className="text-sm font-bold text-white">{p.title}</div>
                <div className="flex flex-wrap gap-1">
                  <BadgePill tone="cyan">{p.difficulty}</BadgePill>
                  <BadgePill tone="emerald">{p.status}</BadgePill>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-xs text-[#A5B4CF]">No portfolio projects saved yet. Visit Project Generator to build and save blueprints.</p>
        )}
      </GlassCard>
    </div>
  );
}


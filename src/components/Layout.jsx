import React, { useEffect, useState } from 'react';
import {
  Activity,
  Bell,
  Bot,
  Briefcase,
  ChevronLeft,
  ChevronRight,
  Compass,
  Cpu,
  FileSearch,
  FolderKanban,
  GitBranch,
  LayoutDashboard,
  LogOut,
  Map,
  Menu,
  Mic,
  Search,
  Sparkles,
  Target,
  Trophy,
  UserCircle,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { apiRequest } from '../api/client';

export const NAV_GROUPS = [
  {
    label: 'Command Center',
    items: [
      { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
      { id: 'mentor', label: 'AI Career Mentor', icon: Bot },
      { id: 'digital-twin', label: 'Digital Twin', icon: Cpu },
      { id: 'skill-graph', label: 'Skill Graph', icon: GitBranch },
    ],
  },
  {
    label: 'Career Intelligence',
    items: [
      { id: 'resume', label: 'Resume Intelligence', icon: FileSearch },
      { id: 'job-match', label: 'Job Match Engine', icon: Target },
      { id: 'careers', label: 'Career Paths', icon: Compass },
      { id: 'jobs-live', label: 'Live Jobs & Tracker', icon: Briefcase },
    ],
  },
  {
    label: 'Training & Arena',
    items: [
      { id: 'roadmap', label: 'Learning Roadmap', icon: Map },
      { id: 'interview', label: 'AI Mock Interview', icon: Mic },
      { id: 'projects', label: 'Project Generator', icon: FolderKanban },
    ],
  },
  {
    label: 'Growth & Account',
    items: [
      { id: 'analytics', label: 'Advanced Analytics', icon: Activity },
      { id: 'gamification', label: 'XP & Leaderboard', icon: Trophy },
      { id: 'profile', label: 'Student Profile', icon: UserCircle },
    ],
  },
];

export default function Layout({ activePage, onNavigate, children }) {
  const { user, aiStatus, logout } = useAuth();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [showNotifs, setShowNotifs] = useState(false);
  const [showUserMenu, setShowUserMenu] = useState(false);
  const [notifications, setNotifications] = useState([]);

  useEffect(() => {
    apiRequest('/notifications')
      .then(setNotifications)
      .catch(() => {});
  }, [activePage]);

  const allNavItems = NAV_GROUPS.flatMap((g) => g.items);
  const searchMatches = searchQuery.trim()
    ? allNavItems.filter((item) => item.label.toLowerCase().includes(searchQuery.toLowerCase()))
    : [];

  const handleMarkAllRead = async () => {
    try {
      await apiRequest('/notifications/read-all', { method: 'POST' });
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
    } catch {
      // ignore
    }
  };

  const unreadCount = notifications.filter((n) => !n.is_read).length;

  const SidebarContent = (
    <div className="flex flex-col h-full">
      <div className="flex items-center justify-between px-4 py-4 border-b border-indigo-500/20">
        <div className="flex items-center gap-2.5 overflow-hidden">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-[#00D4FF] via-[#4169FF] to-[#A855F7] flex items-center justify-center shadow-[0_0_16px_rgba(65,105,255,0.6)] shrink-0">
            <Sparkles className="w-5 h-5 text-white" />
          </div>
          {!collapsed && (
            <div className="truncate">
              <div className="text-base font-bold tracking-tight text-white">SkillBridge AI</div>
              <div className="text-[10px] uppercase tracking-widest text-[#00D4FF]">Career OS v2.0</div>
            </div>
          )}
        </div>
        <button
          onClick={() => setCollapsed((c) => !c)}
          className="hidden lg:flex w-7 h-7 rounded-lg items-center justify-center text-[#A5B4CF] hover:text-white hover:bg-white/10"
          title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-5">
        {NAV_GROUPS.map((group) => (
          <div key={group.label}>
            {!collapsed && (
              <p className="px-2.5 mb-2 text-[10px] font-semibold uppercase tracking-widest text-[#A5B4CF]/70">
                {group.label}
              </p>
            )}
            <div className="space-y-1">
              {group.items.map((item) => {
                const Icon = item.icon;
                const active = activePage === item.id;
                return (
                  <button
                    key={item.id}
                    onClick={() => {
                      onNavigate(item.id);
                      setMobileOpen(false);
                    }}
                    title={item.label}
                    className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all ${
                      active
                        ? 'bg-gradient-to-r from-[#4169FF]/30 via-[#8B5CF6]/20 to-transparent text-white border border-[#00D4FF]/40 shadow-[0_0_14px_rgba(0,212,255,0.16)]'
                        : 'text-[#A5B4CF] hover:text-white hover:bg-white/5 border border-transparent'
                    }`}
                  >
                    <Icon className={`w-4 h-4 shrink-0 ${active ? 'text-[#00D4FF]' : ''}`} />
                    {!collapsed && <span className="truncate">{item.label}</span>}
                  </button>
                );
              })}
            </div>
          </div>
        ))}
      </nav>

      <div className="p-3 border-t border-indigo-500/20">
        {!collapsed ? (
          <div className="rounded-xl bg-[#080B1A]/70 border border-indigo-500/20 p-3">
            <div className="flex items-center justify-between text-xs mb-1.5">
              <span className="text-[#C4B5FD] font-semibold">XP Level {(Math.floor((user?.xp_points || 0) / 250)) + 1}</span>
              <span className="text-[#00D4FF] font-mono">{user?.xp_points || 0} XP</span>
            </div>
            <div className="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-[#00D4FF] via-[#4169FF] to-[#A855F7]"
                style={{ width: `${Math.min(100, ((user?.xp_points || 0) % 250) / 2.5)}%` }}
              />
            </div>
            <div className="mt-2 flex items-center justify-between text-[11px] text-[#A5B4CF]">
              <span>Streak: {user?.streak_days || 1}d</span>
              <span className={aiStatus?.available ? 'text-emerald-400' : 'text-[#00D4FF]'}>
                {aiStatus?.available ? 'Ollama Live' : 'NLP Fallback'}
              </span>
            </div>
          </div>
        ) : (
          <div className="flex justify-center text-xs font-mono text-[#00D4FF]">{user?.xp_points || 0}</div>
        )}
      </div>
    </div>
  );

  return (
    <div className="min-h-screen cyber-grid-bg flex text-slate-100">
      {/* Desktop Sidebar */}
      <aside
        className={`hidden lg:flex flex-col shrink-0 bg-[#0A0E22]/90 backdrop-blur-xl border-r border-indigo-500/20 transition-all duration-300 sticky top-0 h-screen ${
          collapsed ? 'w-[76px]' : 'w-[260px]'
        }`}
      >
        {SidebarContent}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="w-72 bg-[#0A0E22] border-r border-indigo-500/30 h-full relative">
            <button
              onClick={() => setMobileOpen(false)}
              className="absolute top-3 right-3 p-1.5 rounded-lg text-[#A5B4CF] hover:text-white"
            >
              <X className="w-5 h-5" />
            </button>
            {SidebarContent}
          </div>
          <div className="flex-1 bg-black/60" onClick={() => setMobileOpen(false)} />
        </div>
      )}

      {/* Main Column */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Nav Bar */}
        <header className="sticky top-0 z-30 bg-[#080B1A]/80 backdrop-blur-xl border-b border-indigo-500/20 px-4 sm:px-6 py-3 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 flex-1 max-w-xl">
            <button
              onClick={() => setMobileOpen(true)}
              className="lg:hidden p-2 rounded-xl bg-[#10152B] border border-indigo-500/25 text-[#C4B5FD]"
            >
              <Menu className="w-5 h-5" />
            </button>

            <div className="relative flex-1">
              <Search className="w-4 h-4 text-[#A5B4CF] absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Jump to module (e.g., Resume, Mock Interview, Live Jobs, Digital Twin)..."
                className="w-full input-cyber pl-9 pr-4 py-2 text-sm"
              />
              {searchMatches.length > 0 && (
                <div className="absolute left-0 right-0 mt-2 rounded-xl bg-[#10152B] border border-[#00D4FF]/35 shadow-2xl overflow-hidden z-50">
                  {searchMatches.slice(0, 6).map((m) => {
                    const Icon = m.icon;
                    return (
                      <button
                        key={m.id}
                        onClick={() => {
                          onNavigate(m.id);
                          setSearchQuery('');
                        }}
                        className="w-full flex items-center gap-3 px-4 py-2.5 text-sm text-left hover:bg-[#4169FF]/20 text-slate-200"
                      >
                        <Icon className="w-4 h-4 text-[#00D4FF]" />
                        <span>{m.label}</span>
                      </button>
                    );
                  })}
                </div>
              )}
            </div>
          </div>

          <div className="flex items-center gap-3">
            {/* AI Engine Status */}
            <div
              className="hidden md:flex items-center gap-2 px-3 py-1.5 rounded-full text-xs border bg-[#10152B]/80 border-indigo-500/25"
              title={aiStatus?.message}
            >
              <span className={`w-2 h-2 rounded-full ${aiStatus?.available ? 'bg-emerald-400 animate-pulse' : 'bg-[#00D4FF]'}`} />
              <span className="text-[#A5B4CF]">
                {aiStatus?.available ? `Ollama (${aiStatus.configured_model})` : 'NLP + Rule Engine Active'}
              </span>
            </div>

            {/* Notification Bell */}
            <div className="relative">
              <button
                onClick={() => {
                  setShowNotifs((v) => !v);
                  setShowUserMenu(false);
                }}
                className="relative p-2 rounded-xl bg-[#10152B] border border-indigo-500/25 text-[#C4B5FD] hover:border-[#00D4FF]"
                aria-label="Notifications"
              >
                <Bell className="w-4 h-4" />
                {unreadCount > 0 && (
                  <span className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-[#A855F7] text-[10px] font-bold text-white flex items-center justify-center">
                    {unreadCount}
                  </span>
                )}
              </button>
              {showNotifs && (
                <div className="absolute right-0 mt-2 w-80 rounded-2xl bg-[#10152B] border border-indigo-500/35 shadow-2xl p-4 z-50">
                  <div className="flex items-center justify-between mb-3">
                    <span className="text-sm font-semibold text-white">Notifications</span>
                    <button onClick={handleMarkAllRead} className="text-xs text-[#00D4FF] hover:underline">
                      Mark all read
                    </button>
                  </div>
                  <div className="space-y-2 max-h-64 overflow-y-auto">
                    {notifications.length === 0 ? (
                      <p className="text-xs text-[#A5B4CF]">No notifications yet.</p>
                    ) : (
                      notifications.map((n) => (
                        <div
                          key={n.id}
                          className={`p-2.5 rounded-xl border text-xs ${
                            n.is_read
                              ? 'bg-[#080B1A]/50 border-indigo-500/15 text-[#A5B4CF]'
                              : 'bg-[#4169FF]/15 border-[#00D4FF]/35 text-white'
                          }`}
                        >
                          <div className="font-semibold">{n.title}</div>
                          <div className="mt-0.5 opacity-90">{n.message}</div>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>

            {/* Student Profile Menu */}
            <div className="relative">
              <button
                onClick={() => {
                  setShowUserMenu((v) => !v);
                  setShowNotifs(false);
                }}
                className="flex items-center gap-2.5 pl-2 pr-3 py-1.5 rounded-xl bg-[#10152B] border border-indigo-500/25 hover:border-[#00D4FF]"
              >
                <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-[#4169FF] to-[#A855F7] flex items-center justify-center text-xs font-bold text-white">
                  {(user?.full_name || 'S')[0].toUpperCase()}
                </div>
                <div className="hidden sm:block text-left">
                  <div className="text-xs font-semibold text-white leading-tight">{user?.full_name}</div>
                  <div className="text-[10px] text-[#00D4FF] leading-tight">{user?.profile?.target_role}</div>
                </div>
              </button>
              {showUserMenu && (
                <div className="absolute right-0 mt-2 w-52 rounded-2xl bg-[#10152B] border border-indigo-500/35 shadow-2xl p-2 z-50">
                  <button
                    onClick={() => {
                      onNavigate('profile');
                      setShowUserMenu(false);
                    }}
                    className="w-full flex items-center gap-2 px-3 py-2 rounded-xl text-xs text-slate-200 hover:bg-white/5"
                  >
                    <UserCircle className="w-4 h-4 text-[#00D4FF]" /> Student Profile &amp; Skills
                  </button>
                  <button
                    onClick={logout}
                    className="w-full flex items-center gap-2 px-3 py-2 rounded-xl text-xs text-rose-300 hover:bg-rose-500/10"
                  >
                    <LogOut className="w-4 h-4" /> Sign Out
                  </button>
                </div>
              )}
            </div>
          </div>
        </header>

        {/* Page Content */}
        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-[1440px] w-full mx-auto">{children}</main>
      </div>
    </div>
  );
}


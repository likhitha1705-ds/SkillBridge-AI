import React from 'react';
import { motion } from 'framer-motion';

export function GlassCard({ children, className = '', hover = false, onClick }) {
  return (
    <div
      onClick={onClick}
      className={`glass-card rounded-2xl p-5 ${hover ? 'glass-card-hover cursor-pointer' : ''} ${className}`}
    >
      {children}
    </div>
  );
}

export function SectionHeader({ title, subtitle, badge, right }) {
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between mb-6">
      <div>
        {badge && (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[11px] font-semibold uppercase tracking-wider bg-[#4169FF]/15 text-[#00D4FF] border border-[#00D4FF]/30 mb-2">
            {badge}
          </span>
        )}
        <h1 className="text-2xl sm:text-3xl font-bold tracking-tight gradient-text">{title}</h1>
        {subtitle && <p className="text-sm text-[#A5B4CF] mt-1">{subtitle}</p>}
      </div>
      {right && <div className="flex items-center gap-2 flex-wrap">{right}</div>}
    </div>
  );
}

export function BadgePill({ children, tone = 'blue', className = '' }) {
  const tones = {
    blue: 'bg-[#4169FF]/15 text-[#93C5FD] border-[#4169FF]/35',
    cyan: 'bg-[#00D4FF]/15 text-[#67E8F9] border-[#00D4FF]/35',
    purple: 'bg-[#8B5CF6]/15 text-[#C4B5FD] border-[#8B5CF6]/35',
    emerald: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/35',
    amber: 'bg-amber-500/15 text-amber-300 border-amber-500/35',
    rose: 'bg-rose-500/15 text-rose-300 border-rose-500/35',
  };
  return (
    <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium border ${tones[tone] || tones.blue} ${className}`}>
      {children}
    </span>
  );
}

export function CircularRing({ value = 0, size = 108, stroke = 8, label = '', sublabel = '' }) {
  const clamped = Math.max(0, Math.min(100, Number(value) || 0));
  const r = (size - stroke) / 2;
  const circ = 2 * Math.PI * r;
  const offset = circ - (clamped / 100) * circ;
  const gradId = React.useId();

  return (
    <div className="flex flex-col items-center justify-center">
      <div className="relative" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="-rotate-90">
          <defs>
            <linearGradient id={gradId} x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#00D4FF" />
              <stop offset="50%" stopColor="#4169FF" />
              <stop offset="100%" stopColor="#A855F7" />
            </linearGradient>
          </defs>
          <circle
            cx={size / 2}
            cy={size / 2}
            r={r}
            fill="none"
            stroke="rgba(165, 180, 207, 0.14)"
            strokeWidth={stroke}
          />
          <motion.circle
            cx={size / 2}
            cy={size / 2}
            r={r}
            fill="none"
            stroke={`url(#${gradId})`}
            strokeWidth={stroke}
            strokeLinecap="round"
            strokeDasharray={circ}
            initial={{ strokeDashoffset: circ }}
            animate={{ strokeDashoffset: offset }}
            transition={{ duration: 0.9, ease: 'easeOut' }}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-xl font-bold text-white">{Math.round(clamped)}%</span>
          {sublabel && <span className="text-[10px] text-[#A5B4CF] uppercase tracking-wider">{sublabel}</span>}
        </div>
      </div>
      {label && <span className="mt-2 text-xs font-medium text-[#C4B5FD] text-center">{label}</span>}
    </div>
  );
}

export function LoadingPulse({ text = 'Synchronizing Career Intelligence...' }) {
  return (
    <div className="glass-card rounded-2xl p-10 flex flex-col items-center justify-center gap-3 text-center">
      <div className="w-10 h-10 rounded-full border-2 border-[#00D4FF]/30 border-t-[#00D4FF] animate-spin" />
      <p className="text-sm text-[#A5B4CF]">{text}</p>
    </div>
  );
}

export function EmptyState({ icon: Icon, title, description, action }) {
  return (
    <div className="glass-card rounded-2xl p-10 text-center flex flex-col items-center justify-center gap-3">
      {Icon && (
        <div className="w-12 h-12 rounded-2xl bg-[#4169FF]/15 border border-[#4169FF]/30 flex items-center justify-center text-[#00D4FF]">
          <Icon className="w-6 h-6" />
        </div>
      )}
      <h3 className="text-base font-semibold text-white">{title}</h3>
      <p className="text-sm text-[#A5B4CF] max-w-md">{description}</p>
      {action && <div className="mt-2">{action}</div>}
    </div>
  );
}


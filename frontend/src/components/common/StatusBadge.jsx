import { Database } from 'lucide-react';

export default function StatusBadge({ health }) {
  const anthropicLive = health?.integrations?.anthropic?.configured;
  const tmdbLive = health?.integrations?.tmdb?.configured;
  const dbConnected = health?.database?.connected;

  const mockParts = [
    !anthropicLive && 'Claude',
    !tmdbLive && 'TMDb',
  ].filter(Boolean);

  return (
    <div className="hidden items-center gap-2 text-[11px] text-slate-400 lg:flex">
      <span
        className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 ${
          dbConnected
            ? 'border-emerald-500/30 bg-emerald-500/10 text-emerald-300'
            : 'border-rose-500/30 bg-rose-500/10 text-rose-300'
        }`}
      >
        <Database className="h-3 w-3" />
        {dbConnected ? 'SQL Server Ready' : 'DB Offline'}
      </span>
      <span className="rounded-full border border-white/10 bg-white/5 px-2.5 py-1 text-slate-300">
        {anthropicLive && tmdbLive
          ? 'Live: Claude + TMDb'
          : `Mock Mode (${mockParts.join(' & ')} keys empty)`}
      </span>
    </div>
  );
}

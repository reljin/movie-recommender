export default function Toast({ toast }) {
  if (!toast) return null;

  const toneClasses =
    toast.tone === 'error'
      ? 'border-rose-500/40 bg-rose-950/90 text-rose-100'
      : toast.tone === 'info'
        ? 'border-amber-500/40 bg-slate-900/95 text-amber-200'
        : 'border-emerald-500/40 bg-slate-900/95 text-emerald-200';

  return (
    <div className="fixed bottom-5 right-5 z-50" role="status" aria-live="polite">
      <div
        className={`rounded-2xl border px-4 py-3 text-sm font-medium shadow-2xl backdrop-blur-xl ${toneClasses}`}
      >
        {toast.message}
      </div>
    </div>
  );
}

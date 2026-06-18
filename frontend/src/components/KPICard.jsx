const toneStyles = {
  emerald: 'text-emerald-300 bg-emerald-400/10 border-emerald-400/20',
  amber: 'text-amber-300 bg-amber-400/10 border-amber-400/20',
  sky: 'text-sky-300 bg-sky-400/10 border-sky-400/20',
}

export default function KPICard({ label, value, detail, tone = 'emerald' }) {
  return (
    <article className="rounded-2xl border border-white/10 bg-white/[0.045] p-5 shadow-2xl shadow-black/10">
      <p className="text-xs font-semibold uppercase tracking-[0.18em] text-zinc-500">{label}</p>
      <div className="mt-3 flex items-end justify-between gap-4">
        <p className="text-3xl font-semibold tracking-tight text-white">{value}</p>
        <span className={`rounded-full border px-2.5 py-1 text-xs font-medium ${toneStyles[tone]}`}>
          {detail}
        </span>
      </div>
    </article>
  )
}

import { MessageSquareText } from 'lucide-react'
import { formatOverBall, getBallBadge } from '../utils/cricket'

export function CommentaryFeed({ balls, maxItems = 40 }) {
  const ordered = [...balls].sort((a, b) => b.seq - a.seq).slice(0, maxItems)

  return (
    <section
      aria-label="Ball-by-Ball Commentary"
      className="rounded-2xl bg-[#0B1120] p-4 sm:p-5 ring-1 ring-slate-800/90"
    >
      <div className="flex items-center justify-between border-b border-slate-800/80 pb-3 mb-4">
        <div className="flex items-center gap-2">
          <MessageSquareText className="h-5 w-5 text-emerald-400" aria-hidden="true" />
          <h2 className="text-base sm:text-lg font-bold text-white">Ball-by-Ball Commentary</h2>
        </div>
        <span className="text-xs text-slate-400 tabular-nums">{balls.length} deliveries</span>
      </div>

      {ordered.length === 0 ? (
        <div className="rounded-xl bg-slate-900/60 p-8 text-center text-sm text-slate-400">
          No deliveries recorded yet. Live commentary will appear automatically as balls are bowled.
        </div>
      ) : (
        <div className="space-y-3 max-h-[540px] overflow-y-auto pr-1">
          {ordered.map((ball) => {
            const badge = getBallBadge(ball)
            return (
              <article
                key={ball.seq}
                className="rounded-xl bg-slate-900/75 p-3.5 ring-1 ring-slate-800/80 transition-colors hover:ring-slate-700"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2.5">
                    <span className="rounded-md bg-slate-800 px-2 py-0.5 text-xs font-bold text-slate-200 tabular-nums">
                      {formatOverBall(ball)}
                    </span>
                    <span
                      className={`inline-flex items-center rounded-md border px-2 py-0.5 text-[11px] font-bold tracking-wide ${badge.bg}`}
                    >
                      {badge.tag}
                    </span>
                    <span className="text-xs text-slate-400">
                      <span className="text-slate-200 font-medium">{ball.bowler}</span> to{' '}
                      <span className="text-slate-200 font-medium">{ball.batter}</span>
                    </span>
                  </div>

                  <div className="flex items-center gap-2 text-xs text-slate-400 tabular-nums">
                    <span>#{ball.seq}</span>
                    <span className="font-semibold text-white">
                      {ball.total_runs} run{ball.total_runs === 1 ? '' : 's'}
                    </span>
                    {ball.extras > 0 && (
                      <span className="text-purple-300">
                        (+{ball.extras} {ball.extra_type})
                      </span>
                    )}
                  </div>
                </div>

                <p className="mt-2 text-sm leading-relaxed text-slate-300">
                  {ball.commentary || (
                    <span className="italic text-slate-500">Generating AI commentary...</span>
                  )}
                </p>
              </article>
            )
          })}
        </div>
      )}
    </section>
  )
}

import { useEffect, useState } from 'react'
import { Activity, ArrowRight, Globe, Radio } from 'lucide-react'
import { Link } from 'react-router-dom'
import { ConnectionBadge } from '../components/ConnectionBadge'
import { useMatch } from '../context/MatchContext'
import { matchApi } from '../services/api'

export function LiveScoresPage() {
  const { matches, match: demoMatch, connectionStatus } = useMatch()
  const [liveData, setLiveData] = useState(null)

  useEffect(() => {
    matchApi
      .live()
      .then((data) => setLiveData(data))
      .catch(() => {})
  }, [])

  const allDemoMatches =
    matches.length > 0
      ? matches
      : liveData?.demo_matches || (demoMatch ? [demoMatch] : [])
  const realMatches = liveData?.real_matches || []

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-white flex items-center gap-2.5">
            <Activity className="h-7 w-7 text-emerald-400" />
            Live Cricket Scores
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            All 8 Indian T20 teams playing live — scores calculated directly from persisted deliveries.
          </p>
        </div>
        <ConnectionBadge status={connectionStatus} />
      </div>

      {/* Real-World Provider Matches (if external provider is configured) */}
      {realMatches.length > 0 && (
        <section className="space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-bold uppercase tracking-wider text-slate-300 flex items-center gap-2">
              <Globe className="h-4 w-4 text-sky-400" />
              External Provider Live Matches
            </h2>
          </div>
          <div className="grid gap-4 md:grid-cols-2">
            {realMatches.map((rm) => (
              <div key={rm.id} className="glass-card rounded-2xl p-5 space-y-3">
                <div className="flex items-center justify-between">
                  <span className="inline-flex items-center gap-1.5 rounded-full bg-red-500/15 px-2.5 py-0.5 text-xs font-bold text-red-400">
                    LIVE &bull; {rm.match_type}
                  </span>
                  <span className="text-xs text-slate-400">{rm.venue}</span>
                </div>
                <p className="text-lg font-bold text-white">{rm.name}</p>
                <p className="text-xs text-emerald-400">{rm.status}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* All 4 DEMO LIVE Matches (All 8 Teams) */}
      <section className="space-y-3">
        <h2 className="text-sm font-bold uppercase tracking-wider text-emerald-400 flex items-center gap-2">
          <Radio className="h-4 w-4 animate-pulse text-red-400" />
          DEMO LIVE — All 8 Teams in Action ({allDemoMatches.length} Matches)
        </h2>

        <div className="grid gap-4 md:grid-cols-2">
          {allDemoMatches.map((m) => (
            <article
              key={m.id}
              className="glass-card glass-card-hover rounded-2xl p-5 flex flex-col justify-between gap-4 border-emerald-500/25"
            >
              <div className="flex items-center justify-between gap-2 text-xs">
                <span className="inline-flex items-center gap-1.5 rounded-full bg-red-500/15 px-2.5 py-0.5 font-bold text-red-400 ring-1 ring-red-500/30">
                  <Radio className="h-3 w-3 animate-pulse" />
                  {m.id === 'demo' ? 'DEMO LIVE' : 'LIVE'} &bull; T20
                </span>
                <span className="text-slate-400">
                  Innings {m.current_innings} &bull; CRR{' '}
                  <strong className="text-emerald-400 tabular-nums">{m.run_rate?.toFixed(2)}</strong>
                </span>
              </div>

              <div className="space-y-2">
                <div className="flex items-center justify-between rounded-xl bg-slate-900/75 px-3.5 py-2.5 ring-1 ring-white/[0.05]">
                  <div className="flex items-center gap-2.5 min-w-0">
                    <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-emerald-500/15 text-xs font-bold text-emerald-300 ring-1 ring-emerald-500/30 shrink-0">
                      {m.team_a_short}
                    </span>
                    <span className="font-bold text-white text-sm truncate">{m.team_a}</span>
                  </div>
                  <span className="font-extrabold text-white tabular-nums text-sm sm:text-base ml-2">
                    {m.batting_team === m.team_a
                      ? `${m.total_runs}/${m.wickets} (${m.overs})`
                      : m.first_innings_runs !== null && m.first_innings_runs !== undefined
                        ? `${m.first_innings_runs}/${m.first_innings_wickets} (${m.first_innings_overs})`
                        : 'Yet to bat'}
                  </span>
                </div>

                <div className="flex items-center justify-between rounded-xl bg-slate-900/75 px-3.5 py-2.5 ring-1 ring-white/[0.05]">
                  <div className="flex items-center gap-2.5 min-w-0">
                    <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-sky-500/15 text-xs font-bold text-sky-300 ring-1 ring-sky-500/30 shrink-0">
                      {m.team_b_short}
                    </span>
                    <span className="font-bold text-white text-sm truncate">{m.team_b}</span>
                  </div>
                  <span className="font-extrabold text-white tabular-nums text-sm sm:text-base ml-2">
                    {m.batting_team === m.team_b
                      ? `${m.total_runs}/${m.wickets} (${m.overs})`
                      : 'Yet to bat'}
                  </span>
                </div>
              </div>

              <div className="flex items-center justify-between gap-3 pt-1">
                <span className="text-xs text-slate-400 truncate">
                  {m.result_summary || `${m.batting_team} batting`}
                </span>
                <Link
                  to={`/live?matchId=${m.id}`}
                  className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2 text-xs font-bold text-slate-950 hover:bg-emerald-400 transition-colors shrink-0"
                >
                  Open Match Centre
                  <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              </div>
            </article>
          ))}
        </div>
      </section>
    </div>
  )
}

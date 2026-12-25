import { Radio, Target, Zap } from 'lucide-react'
import { getBallBadge } from '../utils/cricket'
import { ConnectionBadge } from './ConnectionBadge'

export function ScoreboardCard({ match, connectionStatus }) {
  if (!match) return null

  const recentBalls = (match.recent_balls || []).slice(-10)

  return (
    <section
      aria-label="Live Cricket Scoreboard"
      className="rounded-2xl bg-gradient-to-br from-[#0F172A] via-[#0B1120] to-[#090E1A] p-4 sm:p-6 ring-1 ring-slate-800/90 shadow-lg"
    >
      {/* Top Status Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800/80 pb-4">
        <div className="flex items-center gap-2.5">
          {match.status === 'LIVE' ? (
            <span className="inline-flex items-center gap-1.5 rounded-full bg-red-500/15 px-3 py-1 text-xs font-bold tracking-wider text-red-400 ring-1 ring-red-500/40">
              <Radio className="h-3.5 w-3.5 animate-pulse" aria-hidden="true" />
              LIVE
            </span>
          ) : (
            <span className="inline-flex items-center rounded-full bg-slate-800 px-3 py-1 text-xs font-semibold text-slate-300">
              {match.status}
            </span>
          )}
          <span className="text-xs sm:text-sm font-medium text-slate-400">
            T20 Match &bull; Innings {match.current_innings}
          </span>
        </div>

        <ConnectionBadge status={connectionStatus} />
      </div>

      {/* Main Score Header */}
      <div className="mt-5 grid gap-6 lg:grid-cols-3 lg:items-center">
        {/* Teams & Score */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex flex-wrap items-center gap-3">
            <div className="flex items-center gap-2.5">
              <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-500/15 text-sm font-bold text-emerald-300 ring-1 ring-emerald-500/30">
                {match.team_a_short}
              </span>
              <span
                className={`text-base sm:text-lg font-semibold ${
                  match.batting_team === match.team_a ? 'text-white' : 'text-slate-400'
                }`}
              >
                {match.team_a}
              </span>
            </div>
            <span className="text-xs font-semibold uppercase tracking-widest text-slate-500">vs</span>
            <div className="flex items-center gap-2.5">
              <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-sky-500/15 text-sm font-bold text-sky-300 ring-1 ring-sky-500/30">
                {match.team_b_short}
              </span>
              <span
                className={`text-base sm:text-lg font-semibold ${
                  match.batting_team === match.team_b ? 'text-white' : 'text-slate-400'
                }`}
              >
                {match.team_b}
              </span>
            </div>
          </div>

          <div className="flex flex-wrap items-baseline gap-4">
            <div>
              <p className="text-xs font-medium uppercase tracking-wider text-emerald-400">
                {match.batting_team} Batting
              </p>
              <div className="mt-1 flex items-baseline gap-3">
                <span className="text-4xl sm:text-5xl font-extrabold tracking-tight text-white tabular-nums">
                  {match.total_runs}/{match.wickets}
                </span>
                <span className="text-lg sm:text-xl font-semibold text-slate-300 tabular-nums">
                  ({match.overs} ov)
                </span>
              </div>
            </div>

            <div className="flex flex-wrap gap-3 sm:ml-auto">
              <div className="rounded-xl bg-slate-900/90 px-3.5 py-2 ring-1 ring-slate-800">
                <p className="text-[11px] uppercase tracking-wider text-slate-400">CRR</p>
                <p className="text-base font-bold text-emerald-400 tabular-nums">{match.run_rate.toFixed(2)}</p>
              </div>
              {match.target_runs && (
                <div className="rounded-xl bg-slate-900/90 px-3.5 py-2 ring-1 ring-slate-800">
                  <p className="text-[11px] uppercase tracking-wider text-slate-400 flex items-center gap-1">
                    <Target className="h-3 w-3 text-amber-400" /> Target
                  </p>
                  <p className="text-base font-bold text-amber-300 tabular-nums">{match.target_runs}</p>
                </div>
              )}
              {match.first_innings_runs !== null && match.first_innings_runs !== undefined && (
                <div className="rounded-xl bg-slate-900/90 px-3.5 py-2 ring-1 ring-slate-800">
                  <p className="text-[11px] uppercase tracking-wider text-slate-400">1st Inn</p>
                  <p className="text-base font-bold text-slate-200 tabular-nums">
                    {match.first_innings_runs}/{match.first_innings_wickets}
                  </p>
                </div>
              )}
            </div>
          </div>

          {match.runs_needed !== null && match.runs_needed !== undefined && (
            <div className="rounded-xl bg-amber-500/10 px-4 py-2 text-xs sm:text-sm font-semibold text-amber-200 ring-1 ring-amber-500/30">
              {match.batting_team} need <span className="text-white font-bold">{match.runs_needed}</span> runs from{' '}
              <span className="text-white font-bold">{match.balls_remaining}</span> balls (RRR:{' '}
              <span className="text-amber-300 font-bold">{match.required_run_rate?.toFixed(2)}</span>)
            </div>
          )}

          {match.result_summary && (
            <div className="rounded-xl bg-emerald-500/10 px-4 py-2 text-sm font-semibold text-emerald-300 ring-1 ring-emerald-500/30">
              {match.result_summary}
            </div>
          )}
        </div>

        {/* Crease & Bowler Mini Cards */}
        <div className="space-y-2.5 rounded-xl bg-slate-900/70 p-3.5 ring-1 ring-slate-800/80">
          <div className="text-xs font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
            <Zap className="h-3.5 w-3.5 text-emerald-400" /> At the Crease
          </div>

          {[
            { label: 'Striker', data: match.current_striker, active: true },
            { label: 'Non-Striker', data: match.non_striker, active: false },
          ].map(({ label, data, active }) =>
            data ? (
              <div
                key={label}
                className="flex items-center justify-between rounded-lg bg-slate-950/60 px-3 py-2 text-sm"
              >
                <div className="min-w-0">
                  <p className="truncate font-medium text-white">
                    {data.name} {active && <span className="text-emerald-400">*</span>}
                  </p>
                  <p className="text-[11px] text-slate-400">
                    {data.fours}x4 &bull; {data.sixes}x6 &bull; SR {data.strike_rate}
                  </p>
                </div>
                <span className="ml-2 font-bold text-slate-100 tabular-nums">
                  {data.runs} <span className="text-xs font-normal text-slate-400">({data.balls})</span>
                </span>
              </div>
            ) : null
          )}

          {match.current_bowler && (
            <div className="flex items-center justify-between rounded-lg bg-slate-950/60 px-3 py-2 text-sm border-t border-slate-800/60">
              <div className="min-w-0">
                <p className="truncate font-medium text-sky-300">{match.current_bowler.name}</p>
                <p className="text-[11px] text-slate-400">
                  Bowler &bull; Econ {match.current_bowler.economy}
                </p>
              </div>
              <span className="ml-2 font-semibold text-slate-200 tabular-nums">
                {match.current_bowler.wickets}-{match.current_bowler.runs}{' '}
                <span className="text-xs font-normal text-slate-400">({match.current_bowler.overs})</span>
              </span>
            </div>
          )}
        </div>
      </div>

      {/* This Over & Recent Balls Strip */}
      <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-slate-800/80 pt-4">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400 mr-1">
            Recent Balls:
          </span>
          {recentBalls.length === 0 ? (
            <span className="text-xs text-slate-500">Waiting for first delivery...</span>
          ) : (
            recentBalls.map((b) => {
              const badge = getBallBadge(b)
              return (
                <span
                  key={b.seq}
                  title={`Seq #${b.seq} (${b.over_number - 1}.${b.ball_number})`}
                  className={`inline-flex h-8 min-w-8 items-center justify-center rounded-lg px-2 text-xs font-bold tabular-nums ${badge.pill}`}
                >
                  {badge.label}
                </span>
              )
            })
          )}
        </div>

        {match.current_over_balls && match.current_over_balls.length > 0 && (
          <span className="text-xs font-semibold text-slate-300 tabular-nums">
            This Over:{' '}
            <span className="text-emerald-400">
              {match.current_over_balls.reduce((sum, b) => sum + b.total_runs, 0)} runs
            </span>
          </span>
        )}
      </div>
    </section>
  )
}

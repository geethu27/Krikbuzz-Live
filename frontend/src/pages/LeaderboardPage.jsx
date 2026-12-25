import { useCallback, useEffect, useState } from 'react'
import { Crown, RefreshCw, Trophy } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useMatch } from '../context/MatchContext'
import { matchApi } from '../services/api'

export function LeaderboardPage() {
  const { user } = useAuth()
  const { match } = useMatch()
  const [entries, setEntries] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchLeaderboard = useCallback(async () => {
    try {
      const data = await matchApi.leaderboard('demo')
      setEntries(data.leaderboard || [])
      setError('')
    } catch {
      setError('Unable to load leaderboard.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchLeaderboard()
  }, [fetchLeaderboard, match?.legal_balls])

  const topThree = entries.slice(0, 3)

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-2">
            <Trophy className="h-6 w-6 text-amber-400" />
            Live Prediction Leaderboard
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Updated automatically as each over completes and predictions are scored.
          </p>
        </div>

        <button
          type="button"
          onClick={fetchLeaderboard}
          className="inline-flex items-center gap-1.5 rounded-xl bg-slate-800 px-3.5 py-2 text-xs font-semibold text-slate-200 hover:bg-slate-700"
        >
          <RefreshCw className="h-3.5 w-3.5" /> Refresh
        </button>
      </div>

      {/* Top 3 Podium */}
      {topThree.length > 0 && (
        <div className="grid gap-4 sm:grid-cols-3">
          {topThree.map((entry) => {
            const isMe = user && entry.user_id === user.id
            const badgeColors =
              entry.rank === 1
                ? 'from-amber-500/20 to-amber-900/10 ring-amber-400/40 text-amber-300'
                : entry.rank === 2
                  ? 'from-slate-400/15 to-slate-800/30 ring-slate-400/30 text-slate-200'
                  : 'from-orange-500/15 to-orange-900/10 ring-orange-400/30 text-orange-300'
            return (
              <div
                key={entry.user_id}
                className={`rounded-2xl bg-gradient-to-br ${badgeColors} p-5 ring-1 space-y-2`}
              >
                <div className="flex items-center justify-between">
                  <span className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider">
                    <Crown className="h-4 w-4" /> Rank #{entry.rank}
                  </span>
                  {isMe && (
                    <span className="rounded-full bg-emerald-500/20 px-2 py-0.5 text-[11px] font-bold text-emerald-300">
                      YOU
                    </span>
                  )}
                </div>
                <p className="text-lg font-bold text-white truncate">{entry.name}</p>
                <div className="flex items-baseline justify-between pt-1">
                  <span className="text-2xl font-extrabold text-white tabular-nums">
                    {entry.total_points} <span className="text-xs font-normal text-slate-400">pts</span>
                  </span>
                  <span className="text-xs text-slate-300">
                    {entry.correct_predictions} exact
                  </span>
                </div>
              </div>
            )
          })}
        </div>
      )}

      {/* Full Table */}
      <section className="rounded-2xl bg-[#0B1120] p-5 ring-1 ring-slate-800/90">
        {loading ? (
          <p className="text-sm text-slate-400 py-6 text-center">Loading leaderboard...</p>
        ) : error ? (
          <p className="text-sm text-red-400 py-6 text-center">{error}</p>
        ) : entries.length === 0 ? (
          <div className="py-8 text-center space-y-3">
            <p className="text-sm text-slate-400">
              No predictions submitted yet. Predict the next over in the Prediction Centre to claim #1!
            </p>
            <Link
              to="/predictions"
              className="inline-flex items-center rounded-xl bg-emerald-500 px-4 py-2 text-xs font-bold text-slate-950 hover:bg-emerald-400 transition-colors"
            >
              Go to Prediction Centre
            </Link>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-400">
                  <th className="py-3 pr-4">Rank</th>
                  <th className="py-3 pr-4">Fan</th>
                  <th className="py-3 pr-4 text-right">Exact</th>
                  <th className="py-3 pr-4 text-right">Accuracy</th>
                  <th className="py-3 text-right">Total Points</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70">
                {entries.map((entry) => {
                  const isMe = user && entry.user_id === user.id
                  return (
                    <tr
                      key={entry.user_id}
                      className={isMe ? 'bg-emerald-500/10' : 'hover:bg-slate-900/50'}
                    >
                      <td className="py-3 pr-4 font-bold text-slate-200 tabular-nums">#{entry.rank}</td>
                      <td className="py-3 pr-4 font-medium text-white">
                        {entry.name}{' '}
                        {isMe && (
                          <span className="ml-1.5 rounded bg-emerald-500/20 px-1.5 py-0.5 text-[10px] font-bold text-emerald-300">
                            YOU
                          </span>
                        )}
                      </td>
                      <td className="py-3 pr-4 text-right text-slate-300 tabular-nums">
                        {entry.correct_predictions}
                      </td>
                      <td className="py-3 pr-4 text-right text-slate-300 tabular-nums">
                        {entry.accuracy !== null ? `${entry.accuracy}%` : '—'}
                      </td>
                      <td className="py-3 text-right font-bold text-emerald-400 tabular-nums">
                        {entry.total_points}
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  )
}

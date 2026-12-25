import { useEffect, useState } from 'react'
import {
  Bell,
  BellOff,
  Bot,
  ClipboardList,
  MessageCircle,
  MessageSquareText,
  RefreshCw,
  Sparkles,
  Target,
  Trophy,
  Users,
} from 'lucide-react'
import { Link, useSearchParams } from 'react-router-dom'
import { CommentaryFeed } from '../components/CommentaryFeed'
import { ScoreboardCard } from '../components/ScoreboardCard'
import { useMatch } from '../context/MatchContext'

export function LiveMatchPage() {
  const {
    match,
    balls,
    inningsSummary,
    wicketAlerts,
    toggleWicketAlerts,
    connectionStatus,
    loading,
    error,
    refreshMatch,
    selectMatch,
  } = useMatch()
  const [searchParams] = useSearchParams()
  const [activeTab, setActiveTab] = useState('commentary')

  const requestedMatchId = searchParams.get('matchId') || 'demo'
  useEffect(() => {
    selectMatch(requestedMatchId)
  }, [requestedMatchId, selectMatch])

  if (loading && !match) {
    return (
      <div className="space-y-6 animate-pulse">
        <div className="h-64 rounded-2xl bg-slate-900/90 ring-1 ring-slate-800" />
        <div className="h-80 rounded-2xl bg-slate-900/90 ring-1 ring-slate-800" />
      </div>
    )
  }

  if (error && !match) {
    return (
      <div className="rounded-2xl bg-red-500/10 p-6 text-center ring-1 ring-red-500/30 space-y-3">
        <p className="text-sm font-medium text-red-300">{error}</p>
        <button
          onClick={refreshMatch}
          className="inline-flex items-center gap-2 rounded-xl bg-slate-800 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-700"
        >
          <RefreshCw className="h-4 w-4" /> Retry
        </button>
      </div>
    )
  }

  const battingCard = match?.batting_card || []
  const bowlingCard = match?.bowling_card || []
  const playingXi = match?.playing_xi || {}
  const fow = match?.fall_of_wickets || []
  const partnerships = match?.partnerships || []
  const recentOvers = match?.recent_overs || []

  return (
    <div className="space-y-6">
      <div className="flex justify-end">
        <button
          type="button"
          onClick={toggleWicketAlerts}
          className={`inline-flex items-center gap-2 rounded-xl px-3.5 py-2 text-xs font-semibold transition-colors ${
            wicketAlerts
              ? 'bg-emerald-500/15 text-emerald-300 ring-1 ring-emerald-500/40'
              : 'bg-slate-900 text-slate-300 ring-1 ring-slate-800 hover:text-white'
          }`}
        >
          {wicketAlerts ? <Bell className="h-3.5 w-3.5" /> : <BellOff className="h-3.5 w-3.5" />}
          {wicketAlerts ? 'Wicket Alerts On' : 'Enable Wicket Alerts'}
        </button>
      </div>

      <ScoreboardCard match={match} connectionStatus={connectionStatus} />

      {inningsSummary && inningsSummary.highlights?.length > 0 && (
        <section
          aria-label="AI Innings Summary"
          className="glass-card rounded-2xl p-5 border-emerald-500/30 space-y-2.5"
        >
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-bold uppercase tracking-wider text-emerald-400 flex items-center gap-2">
              <Sparkles className="h-4 w-4" />
              Innings {inningsSummary.innings} AI Summary &mdash; {inningsSummary.team} ({inningsSummary.score})
            </h2>
          </div>
          <ul className="space-y-1.5 text-sm text-slate-200 list-disc list-inside">
            {inningsSummary.highlights.map((h, i) => (
              <li key={i}>{h}</li>
            ))}
          </ul>
        </section>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-4">
          {/* Match Centre Tabs */}
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => setActiveTab('commentary')}
              className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-semibold transition-colors ${
                activeTab === 'commentary'
                  ? 'bg-emerald-500 text-slate-950'
                  : 'bg-[#0B1120] text-slate-300 ring-1 ring-slate-800 hover:text-white'
              }`}
            >
              <MessageSquareText className="h-4 w-4" />
              Live Commentary
            </button>
            <button
              type="button"
              onClick={() => setActiveTab('scorecard')}
              className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-semibold transition-colors ${
                activeTab === 'scorecard'
                  ? 'bg-emerald-500 text-slate-950'
                  : 'bg-[#0B1120] text-slate-300 ring-1 ring-slate-800 hover:text-white'
              }`}
            >
              <ClipboardList className="h-4 w-4" />
              Full Scorecard
            </button>
            <button
              type="button"
              onClick={() => setActiveTab('xi')}
              className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-semibold transition-colors ${
                activeTab === 'xi'
                  ? 'bg-emerald-500 text-slate-950'
                  : 'bg-[#0B1120] text-slate-300 ring-1 ring-slate-800 hover:text-white'
              }`}
            >
              <Users className="h-4 w-4" />
              Playing XI
            </button>
          </div>

          {activeTab === 'commentary' && (
            <div className="space-y-4">
              {recentOvers.length > 0 && (
                <div className="rounded-2xl bg-[#0B1120] p-4 ring-1 ring-slate-800/90">
                  <p className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2.5">
                    Recent Overs
                  </p>
                  <div className="flex flex-wrap gap-2">
                    {recentOvers.map((ov) => (
                      <div
                        key={ov.over}
                        className="rounded-xl bg-slate-900 px-3 py-1.5 text-xs ring-1 ring-slate-800"
                      >
                        <span className="text-slate-400">Ov {ov.over}: </span>
                        <span className="font-bold text-white">{ov.runs}r</span>
                        {ov.wickets > 0 && (
                          <span className="ml-1 font-bold text-red-400">{ov.wickets}w</span>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}
              <CommentaryFeed balls={balls} />
            </div>
          )}

          {activeTab === 'scorecard' && (
            <div className="space-y-5">
              {/* Batting Card */}
              <section className="rounded-2xl bg-[#0B1120] p-4 sm:p-5 ring-1 ring-slate-800/90">
                <h2 className="text-base font-bold text-white mb-3">
                  {match?.batting_team} — Batting
                </h2>
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-sm">
                    <thead>
                      <tr className="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-400">
                        <th className="py-2 pr-4">Batter</th>
                        <th className="py-2 px-2 text-right">R</th>
                        <th className="py-2 px-2 text-right">B</th>
                        <th className="py-2 px-2 text-right">4s</th>
                        <th className="py-2 px-2 text-right">6s</th>
                        <th className="py-2 pl-2 text-right">SR</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/70">
                      {battingCard.map((b) => (
                        <tr key={b.name}>
                          <td className="py-2.5 pr-4">
                            <span className="font-medium text-white">{b.name}</span>
                            <span className="ml-2 text-xs text-slate-400">
                              {b.is_out ? 'out' : 'not out'}
                            </span>
                          </td>
                          <td className="py-2.5 px-2 text-right font-bold text-white tabular-nums">{b.runs}</td>
                          <td className="py-2.5 px-2 text-right text-slate-300 tabular-nums">{b.balls}</td>
                          <td className="py-2.5 px-2 text-right text-slate-300 tabular-nums">{b.fours}</td>
                          <td className="py-2.5 px-2 text-right text-slate-300 tabular-nums">{b.sixes}</td>
                          <td className="py-2.5 pl-2 text-right text-emerald-400 tabular-nums">{b.strike_rate}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>

              {/* Bowling Card */}
              <section className="rounded-2xl bg-[#0B1120] p-4 sm:p-5 ring-1 ring-slate-800/90">
                <h2 className="text-base font-bold text-white mb-3">
                  {match?.bowling_team} — Bowling
                </h2>
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-sm">
                    <thead>
                      <tr className="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-400">
                        <th className="py-2 pr-4">Bowler</th>
                        <th className="py-2 px-2 text-right">O</th>
                        <th className="py-2 px-2 text-right">M</th>
                        <th className="py-2 px-2 text-right">R</th>
                        <th className="py-2 px-2 text-right">W</th>
                        <th className="py-2 pl-2 text-right">Econ</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/70">
                      {bowlingCard.map((bw) => (
                        <tr key={bw.name}>
                          <td className="py-2.5 pr-4 font-medium text-sky-300">{bw.name}</td>
                          <td className="py-2.5 px-2 text-right text-slate-300 tabular-nums">{bw.overs}</td>
                          <td className="py-2.5 px-2 text-right text-slate-300 tabular-nums">{bw.maidens}</td>
                          <td className="py-2.5 px-2 text-right text-slate-300 tabular-nums">{bw.runs}</td>
                          <td className="py-2.5 px-2 text-right font-bold text-white tabular-nums">{bw.wickets}</td>
                          <td className="py-2.5 pl-2 text-right text-emerald-400 tabular-nums">{bw.economy}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>

              {/* Fall of Wickets & Partnerships */}
              <div className="grid gap-4 sm:grid-cols-2">
                <section className="rounded-2xl bg-[#0B1120] p-4 ring-1 ring-slate-800/90 space-y-2">
                  <h3 className="text-sm font-bold text-white">Fall of Wickets</h3>
                  {fow.length === 0 ? (
                    <p className="text-xs text-slate-400">No wickets fallen in this innings yet.</p>
                  ) : (
                    <p className="text-xs text-slate-300 leading-relaxed">{fow.join(' • ')}</p>
                  )}
                </section>

                <section className="rounded-2xl bg-[#0B1120] p-4 ring-1 ring-slate-800/90 space-y-2">
                  <h3 className="text-sm font-bold text-white">Partnerships</h3>
                  {partnerships.length === 0 ? (
                    <p className="text-xs text-slate-400">No partnerships recorded yet.</p>
                  ) : (
                    <ul className="space-y-1 text-xs text-slate-300">
                      {partnerships.map((pt, i) => (
                        <li key={i}>{pt}</li>
                      ))}
                    </ul>
                  )}
                </section>
              </div>
            </div>
          )}

          {activeTab === 'xi' && (
            <div className="grid gap-4 sm:grid-cols-2">
              {Object.entries(playingXi).map(([teamName, squad]) => (
                <section
                  key={teamName}
                  className="rounded-2xl bg-[#0B1120] p-5 ring-1 ring-slate-800/90 space-y-3"
                >
                  <h2 className="text-base font-bold text-white">{teamName} — Playing XI</h2>
                  <ol className="space-y-1.5 text-sm text-slate-300 list-decimal list-inside">
                    {squad.map((playerName) => (
                      <li key={playerName}>{playerName}</li>
                    ))}
                  </ol>
                </section>
              ))}
            </div>
          )}
        </div>

        {/* Interactive Match Centre Sidebar */}
        <aside className="space-y-4">
          <div className="rounded-2xl bg-[#0B1120] p-5 ring-1 ring-slate-800/90 space-y-3">
            <h3 className="text-base font-bold text-white">Match Centre Interactive</h3>
            <p className="text-xs text-slate-400">
              Predict overs, compete on the leaderboard, chat live, or ask AI about match stats.
            </p>
            <div className="space-y-2.5 pt-1">
              <Link
                to="/predictions"
                className="flex items-center gap-3 rounded-xl bg-slate-900/80 p-3.5 ring-1 ring-slate-800 hover:ring-emerald-500/40 transition-colors"
              >
                <Target className="h-5 w-5 text-emerald-400 shrink-0" />
                <div>
                  <p className="text-sm font-semibold text-white">Predict Next Over</p>
                  <p className="text-xs text-slate-400">Win up to 10 pts per over</p>
                </div>
              </Link>

              <Link
                to="/leaderboard"
                className="flex items-center gap-3 rounded-xl bg-slate-900/80 p-3.5 ring-1 ring-slate-800 hover:ring-emerald-500/40 transition-colors"
              >
                <Trophy className="h-5 w-5 text-amber-400 shrink-0" />
                <div>
                  <p className="text-sm font-semibold text-white">Live Leaderboard</p>
                  <p className="text-xs text-slate-400">See top fan predictors</p>
                </div>
              </Link>

              <Link
                to="/fan-zone"
                className="flex items-center gap-3 rounded-xl bg-slate-900/80 p-3.5 ring-1 ring-slate-800 hover:ring-emerald-500/40 transition-colors"
              >
                <MessageCircle className="h-5 w-5 text-sky-400 shrink-0" />
                <div>
                  <p className="text-sm font-semibold text-white">Fan Chat</p>
                  <p className="text-xs text-slate-400">AI-moderated live discussion</p>
                </div>
              </Link>

              <Link
                to="/ask-ai"
                className="flex items-center gap-3 rounded-xl bg-slate-900/80 p-3.5 ring-1 ring-slate-800 hover:ring-emerald-500/40 transition-colors"
              >
                <Bot className="h-5 w-5 text-purple-400 shrink-0" />
                <div>
                  <p className="text-sm font-semibold text-white">Ask the Match AI</p>
                  <p className="text-xs text-slate-400">Verified stats &amp; insights</p>
                </div>
              </Link>
            </div>
          </div>
        </aside>
      </div>
    </div>
  )
}

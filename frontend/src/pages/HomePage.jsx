import { useEffect, useState } from 'react'
import {
  Archive,
  ArrowRight,
  Bot,
  CalendarDays,
  Image as ImageIcon,
  MessageCircle,
  Radio,
  Target,
  Trophy,
  Users,
} from 'lucide-react'
import { Link } from 'react-router-dom'
import { SafeImage } from '../components/SafeImage'
import { useMatch } from '../context/MatchContext'
import { portalApi } from '../services/api'

export function HomePage() {
  const { matches, match, loading } = useMatch()
  const [teams, setTeams] = useState([])

  useEffect(() => {
    portalApi
      .teams()
      .then((data) => setTeams(data.slice(0, 8)))
      .catch(() => {})
  }, [])

  const liveList = matches.length > 0 ? matches : match ? [match] : []

  const portalCards = [
    { to: '/teams', icon: Users, title: '8 Indian T20 Teams', desc: 'Squads, roles & player profiles.' },
    { to: '/schedule', icon: CalendarDays, title: 'Match Schedule', desc: 'Filter upcoming Indian T20 fixtures.' },
    { to: '/archives', icon: Archive, title: 'Match Archives', desc: 'Full scorecards from Indian T20 finals.' },
    { to: '/images', icon: ImageIcon, title: 'Cricket Gallery', desc: 'Stadiums, portraits & match moments.' },
  ]

  return (
    <div className="space-y-8">
      {/* SECTION: LIVE CRICKET SCORES (All 8 teams playing live!) */}
      <section aria-label="Live Cricket Scores" className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2.5">
            <h1 className="text-xl sm:text-2xl font-extrabold tracking-tight text-white">
              LIVE CRICKET SCORES
            </h1>
            <span className="inline-flex items-center gap-1.5 rounded-full bg-red-500/15 px-3 py-0.5 text-xs font-bold text-red-400 ring-1 ring-red-500/40">
              <Radio className="h-3.5 w-3.5 animate-pulse" />
              {liveList.length} MATCHES LIVE
            </span>
          </div>
          <Link to="/live-scores" className="text-xs sm:text-sm font-semibold text-emerald-400 hover:text-emerald-300">
            All Live Scores &rarr;
          </Link>
        </div>

        {loading && liveList.length === 0 ? (
          <div className="grid gap-4 md:grid-cols-2">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="glass-card rounded-2xl p-5 h-48 animate-pulse" />
            ))}
          </div>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {liveList.map((m) => (
              <article
                key={m.id}
                className="glass-card glass-card-hover rounded-2xl p-5 flex flex-col justify-between gap-4 border-emerald-500/20"
              >
                <div className="flex items-center justify-between gap-2 text-xs">
                  <span className="inline-flex items-center gap-1.5 rounded-full bg-red-500/15 px-2.5 py-0.5 font-bold text-red-400 ring-1 ring-red-500/30">
                    <span className="h-1.5 w-1.5 rounded-full bg-red-400 animate-pulse" />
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
                    className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-3.5 py-2 text-xs font-bold text-slate-950 hover:bg-emerald-400 transition-colors shrink-0"
                  >
                    VIEW FULL SCORECARD
                    <ArrowRight className="h-3.5 w-3.5" />
                  </Link>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      {/* Interactive Match Features */}
      <section aria-label="Interactive Fan Features" className="grid gap-3.5 sm:grid-cols-2 lg:grid-cols-4">
        <Link to="/predictions" className="glass-card glass-card-hover flex items-center gap-3.5 rounded-2xl p-4">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-500/15 text-emerald-400">
            <Target className="h-5 w-5" />
          </div>
          <div>
            <p className="font-bold text-white text-sm">Predict Next Over</p>
            <p className="text-xs text-slate-400">Win up to 10 pts/over</p>
          </div>
        </Link>
        <Link to="/leaderboard" className="glass-card glass-card-hover flex items-center gap-3.5 rounded-2xl p-4">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-amber-500/15 text-amber-400">
            <Trophy className="h-5 w-5" />
          </div>
          <div>
            <p className="font-bold text-white text-sm">Live Leaderboard</p>
            <p className="text-xs text-slate-400">Track top predictors</p>
          </div>
        </Link>
        <Link to="/fan-zone" className="glass-card glass-card-hover flex items-center gap-3.5 rounded-2xl p-4">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-sky-500/15 text-sky-400">
            <MessageCircle className="h-5 w-5" />
          </div>
          <div>
            <p className="font-bold text-white text-sm">Fan Zone Chat</p>
            <p className="text-xs text-slate-400">AI-moderated live chat</p>
          </div>
        </Link>
        <Link to="/ask-ai" className="glass-card glass-card-hover flex items-center gap-3.5 rounded-2xl p-4">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-purple-500/15 text-purple-400">
            <Bot className="h-5 w-5" />
          </div>
          <div>
            <p className="font-bold text-white text-sm">Ask the Match AI</p>
            <p className="text-xs text-slate-400">Grounded match Q&amp;A</p>
          </div>
        </Link>
      </section>

      {/* Portal Sections */}
      <section aria-label="Cricket Portal Sections" className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {portalCards.map(({ to, icon: Icon, title, desc }) => (
          <Link
            key={to}
            to={to}
            className="glass-card glass-card-hover rounded-2xl p-5 space-y-2.5"
          >
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-500/10 text-emerald-400 ring-1 ring-emerald-500/20">
              <Icon className="h-5 w-5" />
            </div>
            <h2 className="text-base font-bold text-white">{title}</h2>
            <p className="text-xs sm:text-sm text-slate-400">{desc}</p>
          </Link>
        ))}
      </section>

      {/* 8 Indian T20 Teams Strip */}
      {teams.length > 0 && (
        <section aria-label="Indian T20 Teams" className="space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold text-white">Indian T20 Teams</h2>
            <Link to="/teams" className="text-xs sm:text-sm font-semibold text-emerald-400 hover:text-emerald-300">
              View All 8 Teams &rarr;
            </Link>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-3">
            {teams.map((t) => (
              <Link
                key={t.id}
                to={`/teams/${t.id}`}
                className="glass-card glass-card-hover flex flex-col items-center gap-2 rounded-2xl p-3.5 text-center"
              >
                <SafeImage src={t.logo_url} alt={t.name} className="h-12 w-12 rounded-xl" />
                <span className="text-xs font-bold text-white truncate w-full">{t.name}</span>
              </Link>
            ))}
          </div>
        </section>
      )}
    </div>
  )
}

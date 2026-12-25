import { useEffect, useMemo, useState } from 'react'
import { ArrowLeft, CalendarDays, Loader2, Trophy, Users } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'
import { SafeImage } from '../components/SafeImage'
import { portalApi } from '../services/api'

const ROLE_GROUPS = [
  { key: 'Batsman', label: 'Batsmen' },
  { key: 'Wicketkeeper', label: 'Wicketkeepers' },
  { key: 'All-rounder', label: 'All-rounders' },
  { key: 'Bowler', label: 'Bowlers' },
]

export function TeamDetailPage() {
  const { id } = useParams()
  const [team, setTeam] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    setLoading(true)
    portalApi
      .teamDetail(id)
      .then((data) => {
        setTeam(data)
        setError('')
      })
      .catch(() => setError('Team not found.'))
      .finally(() => setLoading(false))
  }, [id])

  const groupedPlayers = useMemo(() => {
    const groups = {}
    for (const g of ROLE_GROUPS) groups[g.key] = []
    for (const p of team?.players || []) {
      if (groups[p.role]) groups[p.role].push(p)
      else {
        groups[p.role] = groups[p.role] || []
        groups[p.role].push(p)
      }
    }
    return groups
  }, [team])

  if (loading) {
    return (
      <div className="flex items-center justify-center py-16 text-sm text-slate-400 gap-2">
        <Loader2 className="h-5 w-5 animate-spin text-emerald-400" /> Loading team profile...
      </div>
    )
  }

  if (error || !team) {
    return (
      <div className="rounded-2xl bg-red-500/10 p-6 text-center text-sm text-red-300 ring-1 ring-red-500/30 space-y-3">
        <p>{error || 'Team not found.'}</p>
        <Link to="/teams" className="inline-flex items-center gap-1.5 text-emerald-400 font-semibold">
          <ArrowLeft className="h-4 w-4" /> Back to Teams
        </Link>
      </div>
    )
  }

  return (
    <div className="space-y-8">
      <Link
        to="/teams"
        className="inline-flex items-center gap-1.5 text-sm font-semibold text-slate-400 hover:text-emerald-400"
      >
        <ArrowLeft className="h-4 w-4" /> All Teams
      </Link>

      {/* Team Banner */}
      <section className="rounded-3xl bg-gradient-to-br from-[#0F172A] via-[#0B1120] to-[#062019] p-6 sm:p-8 ring-1 ring-slate-800 flex flex-col sm:flex-row items-start sm:items-center gap-6">
        <SafeImage
          src={team.logo_url}
          alt={`${team.name} flag`}
          className="h-24 w-24 rounded-2xl object-cover ring-2 ring-emerald-500/30 shrink-0"
        />
        <div className="space-y-2">
          <div className="flex flex-wrap items-center gap-2.5">
            <h1 className="text-3xl font-extrabold text-white">{team.name}</h1>
            <span className="rounded-full bg-emerald-500/15 px-3 py-0.5 text-xs font-bold text-emerald-300 ring-1 ring-emerald-500/30">
              {team.short_name}
            </span>
          </div>
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">
            Country: {team.country}
          </p>
          <p className="text-sm text-slate-300 max-w-3xl leading-relaxed">{team.description}</p>
        </div>
      </section>

      {/* Squad Organized by Role */}
      <section className="space-y-6">
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <Users className="h-5 w-5 text-emerald-400" />
          Player Squad ({team.players.length})
        </h2>

        {ROLE_GROUPS.map(({ key, label }) => {
          const list = groupedPlayers[key] || []
          if (list.length === 0) return null
          return (
            <div key={key} className="space-y-3">
              <h3 className="text-sm font-bold uppercase tracking-wider text-emerald-400">{label}</h3>
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {list.map((player) => (
                  <Link
                    key={player.id}
                    to={`/players/${player.id}`}
                    className="flex items-center gap-4 rounded-2xl bg-[#0B1120] p-4 ring-1 ring-slate-800/90 hover:ring-emerald-500/40 transition-all"
                  >
                    <SafeImage
                      src={player.image_url}
                      alt={player.name}
                      className="h-16 w-16 rounded-xl object-cover ring-1 ring-slate-700 shrink-0"
                    />
                    <div className="min-w-0">
                      <p className="font-bold text-white truncate">{player.name}</p>
                      <p className="text-xs font-semibold text-emerald-400">{player.role}</p>
                      <p className="text-[11px] text-slate-400 truncate mt-0.5">
                        {player.batting_style}
                        {player.bowling_style ? ` • ${player.bowling_style}` : ''}
                      </p>
                    </div>
                  </Link>
                ))}
              </div>
            </div>
          )
        })}
      </section>

      {/* Upcoming Fixtures & Recent Results */}
      <div className="grid gap-6 lg:grid-cols-2">
        <section className="rounded-2xl bg-[#0B1120] p-5 ring-1 ring-slate-800/90 space-y-3">
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <CalendarDays className="h-4 w-4 text-emerald-400" /> Upcoming &amp; Sample Fixtures
          </h2>
          {team.upcoming_fixtures.length === 0 ? (
            <p className="text-sm text-slate-400">No scheduled fixtures found.</p>
          ) : (
            <div className="space-y-2.5">
              {team.upcoming_fixtures.map((f) => (
                <div key={f.id} className="rounded-xl bg-slate-900/75 p-3.5 ring-1 ring-slate-800 text-sm">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-semibold text-white">
                      {f.team_a.name} vs {f.team_b.name}
                    </span>
                    <span className="rounded bg-slate-800 px-2 py-0.5 text-[11px] font-bold text-emerald-300">
                      {f.format}
                    </span>
                  </div>
                  <p className="text-xs text-slate-400 mt-1">
                    {new Date(f.match_date).toLocaleDateString()} &bull; {f.venue}
                  </p>
                </div>
              ))}
            </div>
          )}
        </section>

        <section className="rounded-2xl bg-[#0B1120] p-5 ring-1 ring-slate-800/90 space-y-3">
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <Trophy className="h-4 w-4 text-amber-400" /> Recent Archived Results
          </h2>
          {team.recent_results.length === 0 ? (
            <p className="text-sm text-slate-400">No archived match results for this team yet.</p>
          ) : (
            <div className="space-y-2.5">
              {team.recent_results.map((r) => (
                <Link
                  key={r.id}
                  to={`/archives/${r.id}`}
                  className="block rounded-xl bg-slate-900/75 p-3.5 ring-1 ring-slate-800 hover:ring-emerald-500/40 text-sm"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-semibold text-white">
                      {r.team_a.name} vs {r.team_b.name}
                    </span>
                    <span className="text-xs text-slate-400">{r.format}</span>
                  </div>
                  <p className="text-xs text-emerald-400 mt-1 font-medium">{r.result}</p>
                </Link>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  )
}

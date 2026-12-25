import { useEffect, useState } from 'react'
import { ArrowRight, Globe, Loader2, Users } from 'lucide-react'
import { Link } from 'react-router-dom'
import { SafeImage } from '../components/SafeImage'
import { portalApi } from '../services/api'

export function TeamsPage() {
  const [teams, setTeams] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    portalApi
      .teams()
      .then((data) => {
        setTeams(data)
        setError('')
      })
      .catch(() => setError('Unable to load international teams.'))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-white flex items-center gap-2.5">
            <Users className="h-7 w-7 text-emerald-400" />
            Indian T20 Teams
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Explore squads, player profiles, upcoming fixtures, and historical results across 8 Indian T20 franchises.
          </p>
        </div>
        <span className="inline-flex items-center gap-1.5 rounded-full bg-slate-900 px-3.5 py-1.5 text-xs font-semibold text-slate-300 ring-1 ring-slate-800">
          <Globe className="h-3.5 w-3.5 text-emerald-400" /> {teams.length} Teams
        </span>
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-16 text-sm text-slate-400 gap-2">
          <Loader2 className="h-5 w-5 animate-spin text-emerald-400" /> Loading international teams...
        </div>
      ) : error ? (
        <div className="rounded-2xl bg-red-500/10 p-6 text-center text-sm text-red-300 ring-1 ring-red-500/30">
          {error}
        </div>
      ) : (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {teams.map((team) => (
            <article
              key={team.id}
              className="glass-card glass-card-hover flex flex-col justify-between rounded-2xl p-5"
            >
              <div className="space-y-4">
                <div className="flex items-center gap-3.5">
                  <SafeImage
                    src={team.logo_url}
                    alt={`${team.name} crest`}
                    className="h-14 w-14 rounded-xl object-cover ring-1 ring-slate-700 shrink-0"
                  />
                  <div className="min-w-0">
                    <h2 className="text-lg font-bold text-white truncate">{team.name}</h2>
                    <p className="text-xs font-medium text-emerald-400">{team.country}</p>
                  </div>
                </div>
                <p className="text-xs sm:text-sm text-slate-400 leading-relaxed line-clamp-3">
                  {team.description}
                </p>
              </div>

              <Link
                to={`/teams/${team.id}`}
                className="mt-5 inline-flex w-full items-center justify-center gap-2 rounded-xl bg-slate-900 px-4 py-2.5 text-sm font-semibold text-white ring-1 ring-slate-700 hover:bg-emerald-500 hover:text-slate-950 hover:ring-emerald-500 transition-colors"
              >
                View Team
                <ArrowRight className="h-4 w-4" />
              </Link>
            </article>
          ))}
        </div>
      )}
    </div>
  )
}

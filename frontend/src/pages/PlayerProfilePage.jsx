import { useEffect, useState } from 'react'
import { ArrowLeft, Loader2, Shield } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'
import { SafeImage } from '../components/SafeImage'
import { portalApi } from '../services/api'

export function PlayerProfilePage() {
  const { id } = useParams()
  const [player, setPlayer] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    setLoading(true)
    portalApi
      .playerDetail(id)
      .then((data) => {
        setPlayer(data)
        setError('')
      })
      .catch(() => setError('Player not found.'))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) {
    return (
      <div className="flex items-center justify-center py-16 text-sm text-slate-400 gap-2">
        <Loader2 className="h-5 w-5 animate-spin text-emerald-400" /> Loading player profile...
      </div>
    )
  }

  if (error || !player) {
    return (
      <div className="rounded-2xl bg-red-500/10 p-6 text-center text-sm text-red-300 ring-1 ring-red-500/30 space-y-3">
        <p>{error || 'Player not found.'}</p>
        <Link to="/teams" className="inline-flex items-center gap-1.5 text-emerald-400 font-semibold">
          <ArrowLeft className="h-4 w-4" /> Back to Teams
        </Link>
      </div>
    )
  }

  return (
    <div className="space-y-8">
      <Link
        to={`/teams/${player.team.id}`}
        className="inline-flex items-center gap-1.5 text-sm font-semibold text-slate-400 hover:text-emerald-400"
      >
        <ArrowLeft className="h-4 w-4" /> Back to {player.team.name}
      </Link>

      <section className="rounded-3xl bg-gradient-to-br from-[#0F172A] via-[#0B1120] to-[#062019] p-6 sm:p-8 ring-1 ring-slate-800 flex flex-col sm:flex-row gap-6 items-start sm:items-center">
        <SafeImage
          src={player.image_url}
          alt={player.name}
          className="h-36 w-32 rounded-2xl object-cover ring-2 ring-emerald-500/30 shrink-0"
        />
        <div className="space-y-3 flex-1">
          <div className="flex flex-wrap items-center gap-2.5">
            <h1 className="text-3xl font-extrabold text-white">{player.name}</h1>
            <span className="rounded-full bg-emerald-500/15 px-3 py-0.5 text-xs font-bold text-emerald-300 ring-1 ring-emerald-500/30">
              {player.role}
            </span>
          </div>

          <div className="flex flex-wrap items-center gap-3 text-sm text-slate-300">
            <Link to={`/teams/${player.team.id}`} className="inline-flex items-center gap-2 hover:text-emerald-400">
              <SafeImage src={player.team.logo_url} alt={player.team.name} className="h-6 w-6 rounded" />
              <span className="font-semibold">{player.country}</span>
            </Link>
          </div>

          <div className="grid gap-3 sm:grid-cols-2 pt-1 max-w-xl">
            <div className="rounded-xl bg-slate-900/80 p-3 ring-1 ring-slate-800">
              <p className="text-[11px] uppercase tracking-wider text-slate-400">Batting Style</p>
              <p className="text-sm font-semibold text-white mt-0.5">{player.batting_style}</p>
            </div>
            <div className="rounded-xl bg-slate-900/80 p-3 ring-1 ring-slate-800">
              <p className="text-[11px] uppercase tracking-wider text-slate-400">Bowling Style</p>
              <p className="text-sm font-semibold text-white mt-0.5">
                {player.bowling_style || 'Not a regular bowler'}
              </p>
            </div>
          </div>

          {player.bio && (
            <p className="text-sm text-slate-300 leading-relaxed max-w-2xl">{player.bio}</p>
          )}
        </div>
      </section>

      {player.gallery && player.gallery.length > 0 && (
        <section className="space-y-3">
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <Shield className="h-5 w-5 text-emerald-400" /> Featured Gallery Moments
          </h2>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {player.gallery.map((g) => (
              <div key={g.id} className="rounded-2xl bg-[#0B1120] overflow-hidden ring-1 ring-slate-800">
                <SafeImage src={g.image_url} alt={g.title} className="w-full h-44 object-cover" />
                <div className="p-3.5">
                  <p className="font-semibold text-white text-sm">{g.title}</p>
                  <p className="text-xs text-slate-400 mt-1">{g.description}</p>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  )
}

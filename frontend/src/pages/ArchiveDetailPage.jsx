import { useEffect, useState } from 'react'
import { ArrowLeft, Award, Loader2, Trophy } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'
import { portalApi } from '../services/api'

export function ArchiveDetailPage() {
  const { id } = useParams()
  const [archive, setArchive] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    setLoading(true)
    portalApi
      .archiveDetail(id)
      .then((data) => {
        setArchive(data)
        setError('')
      })
      .catch(() => setError('Archived match not found.'))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) {
    return (
      <div className="flex items-center justify-center py-16 text-sm text-slate-400 gap-2">
        <Loader2 className="h-5 w-5 animate-spin text-emerald-400" /> Loading historical scorecard...
      </div>
    )
  }

  if (error || !archive) {
    return (
      <div className="rounded-2xl bg-red-500/10 p-6 text-center text-sm text-red-300 ring-1 ring-red-500/30 space-y-3">
        <p>{error}</p>
        <Link to="/archives" className="inline-flex items-center gap-1.5 text-emerald-400 font-semibold">
          <ArrowLeft className="h-4 w-4" /> Back to Archives
        </Link>
      </div>
    )
  }

  const sc = archive.scorecard || {}

  return (
    <div className="space-y-6">
      <Link
        to="/archives"
        className="inline-flex items-center gap-1.5 text-sm font-semibold text-slate-400 hover:text-emerald-400"
      >
        <ArrowLeft className="h-4 w-4" /> All Archived Matches
      </Link>

      {/* Match Result Header */}
      <section className="rounded-2xl bg-gradient-to-br from-[#0F172A] via-[#0B1120] to-[#062019] p-6 ring-1 ring-slate-800 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-400">
          <span className="font-semibold text-emerald-400">{archive.tournament} &bull; {archive.format}</span>
          <span>{new Date(archive.match_date).toLocaleDateString()} &bull; {archive.venue}</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white">
          {archive.team_a.name} vs {archive.team_b.name}
        </h1>
        <div className="flex flex-wrap items-center gap-4 pt-1">
          <span className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500/15 px-3.5 py-1.5 text-sm font-bold text-emerald-300 ring-1 ring-emerald-500/30">
            <Trophy className="h-4 w-4" /> {archive.result}
          </span>
          {sc.player_of_the_match && (
            <span className="inline-flex items-center gap-1.5 rounded-xl bg-amber-500/15 px-3.5 py-1.5 text-sm font-semibold text-amber-300 ring-1 ring-amber-500/30">
              <Award className="h-4 w-4" /> Player of the Match: {sc.player_of_the_match}
            </span>
          )}
        </div>
      </section>

      {/* Innings Scorecards */}
      {(sc.innings || []).map((inn, idx) => (
        <section key={idx} className="rounded-2xl bg-[#0B1120] p-5 ring-1 ring-slate-800/90 space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 pb-3">
            <h2 className="text-lg font-bold text-white">{inn.team} Innings</h2>
            <span className="text-lg font-extrabold text-emerald-400 tabular-nums">{inn.score}</span>
          </div>

          {/* Batting Table */}
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-400">
                  <th className="py-2 pr-4">Batter</th>
                  <th className="py-2 pr-4">Dismissal</th>
                  <th className="py-2 px-2 text-right">R</th>
                  <th className="py-2 px-2 text-right">B</th>
                  <th className="py-2 px-2 text-right">4s</th>
                  <th className="py-2 px-2 text-right">6s</th>
                  <th className="py-2 pl-2 text-right">SR</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70">
                {(inn.batting || []).map((b) => (
                  <tr key={b.name}>
                    <td className="py-2.5 pr-4 font-semibold text-white">{b.name}</td>
                    <td className="py-2.5 pr-4 text-xs text-slate-400">{b.dismissal}</td>
                    <td className="py-2.5 px-2 text-right font-bold text-white tabular-nums">{b.runs}</td>
                    <td className="py-2.5 px-2 text-right text-slate-300 tabular-nums">{b.balls}</td>
                    <td className="py-2.5 px-2 text-right text-slate-300 tabular-nums">{b.fours}</td>
                    <td className="py-2.5 px-2 text-right text-slate-300 tabular-nums">{b.sixes}</td>
                    <td className="py-2.5 pl-2 text-right text-emerald-400 tabular-nums">{b.sr}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {inn.extras && (
            <p className="text-xs text-slate-400">
              <strong className="text-slate-200">Extras:</strong> {inn.extras}
            </p>
          )}

          {/* Bowling Table */}
          <div className="overflow-x-auto pt-2">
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
                {(inn.bowling || []).map((bw) => (
                  <tr key={bw.name}>
                    <td className="py-2.5 pr-4 font-semibold text-sky-300">{bw.name}</td>
                    <td className="py-2.5 px-2 text-right text-slate-300 tabular-nums">{bw.overs}</td>
                    <td className="py-2.5 px-2 text-right text-slate-300 tabular-nums">{bw.maidens}</td>
                    <td className="py-2.5 px-2 text-right text-slate-300 tabular-nums">{bw.runs}</td>
                    <td className="py-2.5 px-2 text-right font-bold text-white tabular-nums">{bw.wickets}</td>
                    <td className="py-2.5 pl-2 text-right text-emerald-400 tabular-nums">{bw.econ}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Fall of Wickets & Partnerships */}
          <div className="grid gap-4 sm:grid-cols-2 pt-2 border-t border-slate-800/80 text-xs">
            {inn.fall_of_wickets && inn.fall_of_wickets.length > 0 && (
              <div>
                <p className="font-bold uppercase tracking-wider text-slate-400 mb-1.5">Fall of Wickets</p>
                <p className="text-slate-300 leading-relaxed">{inn.fall_of_wickets.join(' • ')}</p>
              </div>
            )}
            {inn.partnerships && inn.partnerships.length > 0 && (
              <div>
                <p className="font-bold uppercase tracking-wider text-slate-400 mb-1.5">Key Partnerships</p>
                <p className="text-slate-300 leading-relaxed">{inn.partnerships.join(' • ')}</p>
              </div>
            )}
          </div>
        </section>
      ))}
    </div>
  )
}

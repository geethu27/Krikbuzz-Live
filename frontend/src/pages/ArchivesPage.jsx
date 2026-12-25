import { useEffect, useMemo, useState } from 'react'
import { Archive, ArrowRight, Loader2, Trophy } from 'lucide-react'
import { Link } from 'react-router-dom'
import { SafeImage } from '../components/SafeImage'
import { portalApi } from '../services/api'

const YEARS = ['All', '2026', '2025', '2024', '2023', '2022', '2020']
const TEAMS = [
  'All',
  'Mumbai Strikers',
  'Bengaluru Royals',
  'Chennai Kings',
  'Kolkata Knights',
  'Hyderabad Sunrisers',
  'Rajasthan Royals',
  'Delhi Capitals',
  'Gujarat Titans',
]
const FORMATS = ['All', 'Test', 'ODI', 'T20I']

export function ArchivesPage() {
  const [allArchives, setAllArchives] = useState([])
  const [standings, setStandings] = useState([])
  const [loading, setLoading] = useState(true)
  const [year, setYear] = useState('All')
  const [team, setTeam] = useState('All')
  const [format, setFormat] = useState('All')
  const [tournament, setTournament] = useState('')

  useEffect(() => {
    Promise.all([portalApi.archives({}), portalApi.standings()])
      .then(([archData, tableData]) => {
        setAllArchives(archData)
        setStandings(tableData)
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  const archives = useMemo(() => {
    const q = tournament.trim().toLowerCase()
    return allArchives.filter((a) => {
      if (year !== 'All' && String(new Date(a.match_date).getFullYear()) !== year) return false
      if (team !== 'All' && a.team_a.name !== team && a.team_b.name !== team) return false
      if (format !== 'All' && a.format.toLowerCase() !== format.toLowerCase()) return false
      if (q && !a.tournament.toLowerCase().includes(q)) return false
      return true
    })
  }, [allArchives, year, team, format, tournament])

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl sm:text-3xl font-bold text-white flex items-center gap-2.5">
          <Archive className="h-7 w-7 text-emerald-400" />
          Archives &amp; Points Table
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Completed matches are automatically archived here and update the Points Table (Win: 2 pts, Loss: 0 pts).
        </p>
      </div>

      {/* Tournament Points Table */}
      <section aria-label="Tournament Points Table" className="glass-card rounded-2xl p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <Trophy className="h-5 w-5 text-amber-400" />
            Points Table
          </h2>
          <span className="text-xs text-slate-400">Win = 2 pts &bull; Tie = 1 pt &bull; Loss = 0 pts</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-400">
                <th className="py-2.5 pr-3">#</th>
                <th className="py-2.5 pr-4">Team</th>
                <th className="py-2.5 px-2 text-right">P</th>
                <th className="py-2.5 px-2 text-right">W</th>
                <th className="py-2.5 px-2 text-right">L</th>
                <th className="py-2.5 px-2 text-right">T</th>
                <th className="py-2.5 pl-3 text-right">Pts</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {standings.map((row) => (
                <tr key={row.team_id} className="hover:bg-white/[0.02]">
                  <td className="py-2.5 pr-3 font-bold text-slate-400 tabular-nums">{row.position}</td>
                  <td className="py-2.5 pr-4">
                    <Link to={`/teams/${row.team_id}`} className="inline-flex items-center gap-2.5 hover:text-emerald-400">
                      <SafeImage src={row.logo_url} alt={row.team_name} className="h-7 w-7 rounded-lg" />
                      <span className="font-semibold text-white">{row.team_name}</span>
                    </Link>
                  </td>
                  <td className="py-2.5 px-2 text-right text-slate-300 tabular-nums">{row.played}</td>
                  <td className="py-2.5 px-2 text-right text-emerald-400 font-semibold tabular-nums">{row.won}</td>
                  <td className="py-2.5 px-2 text-right text-slate-400 tabular-nums">{row.lost}</td>
                  <td className="py-2.5 px-2 text-right text-slate-400 tabular-nums">{row.tied}</td>
                  <td className="py-2.5 pl-3 text-right font-extrabold text-amber-300 tabular-nums">{row.points}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Filters */}
      <div className="glass-card rounded-2xl p-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <div>
          <label className="block text-[11px] uppercase tracking-wider text-slate-400 mb-1">Year</label>
          <select
            value={year}
            onChange={(e) => setYear(e.target.value)}
            className="w-full rounded-xl bg-slate-900 px-3 py-2 text-sm text-white ring-1 ring-slate-700"
          >
            {YEARS.map((y) => (
              <option key={y} value={y}>{y === 'All' ? 'All Years' : y}</option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-[11px] uppercase tracking-wider text-slate-400 mb-1">Team</label>
          <select
            value={team}
            onChange={(e) => setTeam(e.target.value)}
            className="w-full rounded-xl bg-slate-900 px-3 py-2 text-sm text-white ring-1 ring-slate-700"
          >
            {TEAMS.map((t) => (
              <option key={t} value={t}>{t === 'All' ? 'All Teams' : t}</option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-[11px] uppercase tracking-wider text-slate-400 mb-1">Format</label>
          <select
            value={format}
            onChange={(e) => setFormat(e.target.value)}
            className="w-full rounded-xl bg-slate-900 px-3 py-2 text-sm text-white ring-1 ring-slate-700"
          >
            {FORMATS.map((f) => (
              <option key={f} value={f}>{f === 'All' ? 'All Formats' : f}</option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-[11px] uppercase tracking-wider text-slate-400 mb-1">Tournament</label>
          <input
            type="text"
            value={tournament}
            onChange={(e) => setTournament(e.target.value)}
            placeholder="e.g. Krikbuzz or League"
            className="w-full rounded-xl bg-slate-900 px-3 py-2 text-sm text-white placeholder-slate-500 ring-1 ring-slate-700"
          />
        </div>
      </div>

      {/* Archived Matches List */}
      {loading ? (
        <div className="flex items-center justify-center py-14 text-sm text-slate-400 gap-2">
          <Loader2 className="h-5 w-5 animate-spin text-emerald-400" /> Loading archives...
        </div>
      ) : archives.length === 0 ? (
        <div className="glass-card rounded-2xl p-8 text-center text-sm text-slate-400">
          No archived matches found for these filters.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {archives.map((a) => (
            <Link
              key={a.id}
              to={`/archives/${a.id}`}
              className="glass-card glass-card-hover rounded-2xl p-5 space-y-3"
            >
              <div className="flex items-center justify-between gap-2 text-xs">
                <span className="font-semibold text-emerald-400">{a.tournament}</span>
                <span className="rounded bg-slate-800 px-2 py-0.5 font-bold text-slate-200">{a.format}</span>
              </div>

              <div className="flex items-center justify-between gap-3">
                <div className="flex items-center gap-2.5">
                  <SafeImage src={a.team_a.logo_url} alt={a.team_a.name} className="h-9 w-9 rounded-lg" />
                  <span className="font-bold text-white">{a.team_a.name}</span>
                </div>
                <span className="text-xs text-slate-500 font-bold">VS</span>
                <div className="flex items-center gap-2.5">
                  <span className="font-bold text-white">{a.team_b.name}</span>
                  <SafeImage src={a.team_b.logo_url} alt={a.team_b.name} className="h-9 w-9 rounded-lg" />
                </div>
              </div>

              <div className="flex items-center justify-between pt-2 border-t border-slate-800/70 text-xs">
                <span className="inline-flex items-center gap-1.5 font-semibold text-amber-300">
                  <Trophy className="h-3.5 w-3.5" /> {a.result}
                </span>
                <span className="inline-flex items-center gap-1 text-emerald-400 font-semibold">
                  Scorecard <ArrowRight className="h-3.5 w-3.5" />
                </span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}

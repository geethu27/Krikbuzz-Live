import { useEffect, useMemo, useState } from 'react'
import { CalendarDays, Loader2, MapPin, X } from 'lucide-react'
import { Link } from 'react-router-dom'
import { SafeImage } from '../components/SafeImage'
import { portalApi } from '../services/api'

const TEAM_FILTERS = [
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
const FORMAT_FILTERS = ['All', 'Test', 'ODI', 'T20I']
const STATUS_FILTERS = ['All', 'Upcoming', 'Live', 'Completed']

export function SchedulePage() {
  const [allFixtures, setAllFixtures] = useState([])
  const [loading, setLoading] = useState(true)
  const [team, setTeam] = useState('All')
  const [format, setFormat] = useState('All')
  const [status, setStatus] = useState('All')
  const [selectedDetail, setSelectedDetail] = useState(null)
  const [detailLoading, setDetailLoading] = useState(false)

  useEffect(() => {
    portalApi
      .schedule({})
      .then((data) => setAllFixtures(data))
      .catch(() => setAllFixtures([]))
      .finally(() => setLoading(false))
  }, [])

  const fixtures = useMemo(() => {
    return allFixtures.filter((f) => {
      if (team !== 'All' && f.team_a.name !== team && f.team_b.name !== team) return false
      if (format !== 'All' && f.format.toLowerCase() !== format.toLowerCase()) return false
      if (status !== 'All' && f.status.toLowerCase() !== status.toLowerCase()) return false
      return true
    })
  }, [allFixtures, team, format, status])

  async function openFixture(id) {
    setDetailLoading(true)
    try {
      const detail = await portalApi.scheduleDetail(id)
      setSelectedDetail(detail)
    } finally {
      setDetailLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-white flex items-center gap-2.5">
            <CalendarDays className="h-7 w-7 text-emerald-400" />
            Match Schedule
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Sample international fixtures across all 8 teams. Click any match to view venue &amp; squad details.
          </p>
        </div>
        <span className="rounded-full bg-amber-500/10 px-3 py-1 text-xs font-semibold text-amber-300 ring-1 ring-amber-500/30">
          Sample Schedule Data
        </span>
      </div>

      {/* Filters */}
      <div className="rounded-2xl bg-[#0B1120] p-4 ring-1 ring-slate-800/90 space-y-3">
        <div className="flex flex-wrap gap-2">
          {TEAM_FILTERS.map((t) => (
            <button
              key={t}
              type="button"
              onClick={() => setTeam(t)}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition-colors ${
                team === t
                  ? 'bg-emerald-500 text-slate-950'
                  : 'bg-slate-900 text-slate-300 ring-1 ring-slate-800 hover:text-white'
              }`}
            >
              {t === 'All' ? 'All Teams' : t}
            </button>
          ))}
        </div>

        <div className="flex flex-wrap items-center gap-4 pt-1 border-t border-slate-800/70">
          <div className="flex flex-wrap items-center gap-1.5">
            <span className="text-xs text-slate-400 mr-1">Format:</span>
            {FORMAT_FILTERS.map((f) => (
              <button
                key={f}
                type="button"
                onClick={() => setFormat(f)}
                className={`rounded-lg px-2.5 py-1 text-xs font-semibold ${
                  format === f ? 'bg-sky-500 text-slate-950' : 'bg-slate-900 text-slate-300'
                }`}
              >
                {f}
              </button>
            ))}
          </div>

          <div className="flex flex-wrap items-center gap-1.5">
            <span className="text-xs text-slate-400 mr-1">Status:</span>
            {STATUS_FILTERS.map((s) => (
              <button
                key={s}
                type="button"
                onClick={() => setStatus(s)}
                className={`rounded-lg px-2.5 py-1 text-xs font-semibold ${
                  status === s ? 'bg-emerald-500/20 text-emerald-300 ring-1 ring-emerald-500/40' : 'bg-slate-900 text-slate-300'
                }`}
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Fixtures List */}
      {loading ? (
        <div className="flex items-center justify-center py-14 text-sm text-slate-400 gap-2">
          <Loader2 className="h-5 w-5 animate-spin text-emerald-400" /> Loading schedule...
        </div>
      ) : fixtures.length === 0 ? (
        <div className="rounded-2xl bg-[#0B1120] p-8 text-center text-sm text-slate-400 ring-1 ring-slate-800">
          No scheduled fixtures match your current filters.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {fixtures.map((f) => {
            const dt = new Date(f.match_date)
            return (
              <button
                key={f.id}
                type="button"
                onClick={() => openFixture(f.id)}
                className="text-left rounded-2xl bg-[#0B1120] p-5 ring-1 ring-slate-800/90 hover:ring-emerald-500/40 transition-all space-y-3"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="text-xs font-semibold text-emerald-400">{f.tournament}</span>
                  <div className="flex items-center gap-2">
                    <span className="rounded bg-slate-800 px-2 py-0.5 text-[11px] font-bold text-slate-200">
                      {f.format}
                    </span>
                    <span className="rounded bg-sky-500/15 px-2 py-0.5 text-[11px] font-bold text-sky-300">
                      {f.status}
                    </span>
                  </div>
                </div>

                <div className="flex items-center justify-between gap-3">
                  <div className="flex items-center gap-2.5">
                    <SafeImage src={f.team_a.logo_url} alt={f.team_a.name} className="h-9 w-9 rounded-lg" />
                    <span className="font-bold text-white">{f.team_a.name}</span>
                  </div>
                  <span className="text-xs font-bold text-slate-500">VS</span>
                  <div className="flex items-center gap-2.5">
                    <span className="font-bold text-white">{f.team_b.name}</span>
                    <SafeImage src={f.team_b.logo_url} alt={f.team_b.name} className="h-9 w-9 rounded-lg" />
                  </div>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-400 pt-1 border-t border-slate-800/70">
                  <span>{dt.toLocaleDateString()} &bull; {dt.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                  <span className="inline-flex items-center gap-1 truncate">
                    <MapPin className="h-3.5 w-3.5 text-slate-500" /> {f.venue}
                  </span>
                </div>
              </button>
            )
          })}
        </div>
      )}

      {/* Fixture Detail Modal */}
      {(selectedDetail || detailLoading) && (
        <div
          role="dialog"
          aria-modal="true"
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4"
        >
          <div className="max-h-[85vh] w-full max-w-2xl overflow-y-auto rounded-2xl bg-[#0B1120] p-6 ring-1 ring-slate-700 space-y-5">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-white">
                {detailLoading
                  ? 'Loading Fixture...'
                  : `${selectedDetail.team_a.name} vs ${selectedDetail.team_b.name}`}
              </h2>
              <button
                type="button"
                aria-label="Close fixture details"
                onClick={() => setSelectedDetail(null)}
                className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-white"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            {selectedDetail && (
              <>
                <div className="rounded-xl bg-slate-900/80 p-4 text-sm space-y-1.5">
                  <p className="font-semibold text-emerald-400">{selectedDetail.tournament} ({selectedDetail.format})</p>
                  <p className="text-slate-300">
                    {new Date(selectedDetail.match_date).toLocaleString()} &bull; Status: {selectedDetail.status}
                  </p>
                  <p className="text-slate-400 text-xs">{selectedDetail.venue}</p>
                </div>

                <div className="grid gap-4 sm:grid-cols-2">
                  {[
                    { team: selectedDetail.team_a, squad: selectedDetail.team_a_squad },
                    { team: selectedDetail.team_b, squad: selectedDetail.team_b_squad },
                  ].map(({ team: t, squad }) => (
                    <div key={t.id} className="rounded-xl bg-slate-900/70 p-4 ring-1 ring-slate-800 space-y-2.5">
                      <h3 className="font-bold text-white text-sm">{t.name} Squad</h3>
                      <ul className="space-y-1.5 text-xs">
                        {squad.map((p) => (
                          <li key={p.id}>
                            <Link
                              to={`/players/${p.id}`}
                              onClick={() => setSelectedDetail(null)}
                              className="flex items-center justify-between text-slate-300 hover:text-emerald-400"
                            >
                              <span>{p.name}</span>
                              <span className="text-slate-500">{p.role}</span>
                            </Link>
                          </li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

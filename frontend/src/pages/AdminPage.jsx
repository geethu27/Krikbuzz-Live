import { useCallback, useEffect, useState } from 'react'
import { Activity, Play, RefreshCw, Server, Shield } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { adminApi } from '../services/api'
import { formatOverBall } from '../utils/cricket'

export function AdminPage() {
  const { isAdmin } = useAuth()
  const [statusData, setStatusData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [triggering, setTriggering] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  const fetchStatus = useCallback(async () => {
    try {
      const data = await adminApi.status()
      setStatusData(data)
      setError('')
    } catch (err) {
      setError(err?.response?.data?.detail || 'Admin access required.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    if (isAdmin) {
      fetchStatus()
    } else {
      setLoading(false)
    }
  }, [isAdmin, fetchStatus])

  async function handleManualSimulate() {
    setTriggering(true)
    setMessage('')
    setError('')
    try {
      const res = await adminApi.simulate('demo')
      setMessage(`Simulated ball #${res.ball.seq} (${res.ball.total_runs} runs).`)
      await fetchStatus()
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to trigger simulation.')
    } finally {
      setTriggering(false)
    }
  }

  if (!isAdmin) {
    return (
      <div className="rounded-2xl bg-red-500/10 p-6 text-center ring-1 ring-red-500/30">
        <Shield className="h-8 w-8 text-red-400 mx-auto mb-2" />
        <h1 className="text-lg font-bold text-white">Restricted Area</h1>
        <p className="text-sm text-red-300 mt-1">
          Administrator privileges are required to access this dashboard.
        </p>
      </div>
    )
  }

  if (loading) {
    return <p className="text-sm text-slate-400">Loading admin diagnostics...</p>
  }

  const demo = statusData?.demo_match
  const sim = statusData?.simulator

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-2">
            <Shield className="h-6 w-6 text-amber-400" />
            Admin Control Centre
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Monitor simulator health, trigger manual deliveries, and inspect system metrics.
          </p>
        </div>

        <div className="flex gap-2">
          <button
            type="button"
            onClick={fetchStatus}
            className="inline-flex items-center gap-1.5 rounded-xl bg-slate-800 px-3.5 py-2 text-xs font-semibold text-slate-200 hover:bg-slate-700"
          >
            <RefreshCw className="h-3.5 w-3.5" /> Refresh
          </button>
          <button
            type="button"
            disabled={triggering}
            onClick={handleManualSimulate}
            className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2 text-xs font-bold text-slate-950 hover:bg-emerald-400 disabled:opacity-50"
          >
            <Play className="h-3.5 w-3.5" />
            {triggering ? 'Simulating...' : 'Simulate Next Ball'}
          </button>
        </div>
      </div>

      {message && (
        <div className="rounded-xl bg-emerald-500/10 px-4 py-3 text-sm text-emerald-300 ring-1 ring-emerald-500/30">
          {message}
        </div>
      )}
      {error && (
        <div className="rounded-xl bg-red-500/10 px-4 py-3 text-sm text-red-300 ring-1 ring-red-500/30">
          {error}
        </div>
      )}

      {/* Diagnostics Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-2xl bg-[#0B1120] p-4 ring-1 ring-slate-800">
          <p className="text-xs text-slate-400 uppercase tracking-wider">Match Status</p>
          <p className="mt-1 text-xl font-bold text-emerald-400">{demo?.status || '—'}</p>
          <p className="text-xs text-slate-400 mt-1">
            {demo?.total_runs}/{demo?.wickets} ({demo?.overs} ov)
          </p>
        </div>

        <div className="rounded-2xl bg-[#0B1120] p-4 ring-1 ring-slate-800">
          <p className="text-xs text-slate-400 uppercase tracking-wider">Simulator</p>
          <p className="mt-1 text-xl font-bold text-white">
            {sim?.running ? 'Running' : 'Stopped'}
          </p>
          <p className="text-xs text-slate-400 mt-1">
            Interval: {sim?.interval_seconds}s &bull; {sim?.balls_generated_session} balls
          </p>
        </div>

        <div className="rounded-2xl bg-[#0B1120] p-4 ring-1 ring-slate-800">
          <p className="text-xs text-slate-400 uppercase tracking-wider flex items-center gap-1">
            <Activity className="h-3.5 w-3.5 text-sky-400" /> Active Sockets
          </p>
          <p className="mt-1 text-xl font-bold text-white tabular-nums">
            {statusData?.websocket_connections ?? 0}
          </p>
          <p className="text-xs text-slate-400 mt-1">Connected WebSocket clients</p>
        </div>

        <div className="rounded-2xl bg-[#0B1120] p-4 ring-1 ring-slate-800">
          <p className="text-xs text-slate-400 uppercase tracking-wider flex items-center gap-1">
            <Server className="h-3.5 w-3.5 text-amber-400" /> System Health
          </p>
          <p className="mt-1 text-xl font-bold text-emerald-400 uppercase">
            {statusData?.health || 'ok'}
          </p>
          <p className="text-xs text-slate-400 mt-1">
            Gemini: {statusData?.gemini_configured ? 'Configured' : 'Fallback Mode'}
          </p>
        </div>
      </div>

      {/* Recent Ball Events */}
      <section className="rounded-2xl bg-[#0B1120] p-5 ring-1 ring-slate-800 space-y-3">
        <h2 className="text-base font-bold text-white">Recent Ball Events</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-400">
                <th className="py-2 pr-4">Seq</th>
                <th className="py-2 pr-4">Over</th>
                <th className="py-2 pr-4">Batter</th>
                <th className="py-2 pr-4">Bowler</th>
                <th className="py-2 pr-4">Runs</th>
                <th className="py-2">Event</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {[...(demo?.recent_balls || [])].reverse().map((b) => (
                <tr key={b.seq}>
                  <td className="py-2.5 pr-4 font-mono text-xs text-slate-400">#{b.seq}</td>
                  <td className="py-2.5 pr-4 text-white tabular-nums">{formatOverBall(b)}</td>
                  <td className="py-2.5 pr-4 text-slate-200">{b.batter}</td>
                  <td className="py-2.5 pr-4 text-slate-300">{b.bowler}</td>
                  <td className="py-2.5 pr-4 font-bold text-emerald-400 tabular-nums">{b.total_runs}</td>
                  <td className="py-2.5 text-xs text-slate-300">
                    {b.is_wicket ? 'WICKET' : b.extra_type ? b.extra_type.toUpperCase() : 'LEGAL'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  )
}

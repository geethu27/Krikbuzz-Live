import { useCallback, useEffect, useMemo, useState } from 'react'
import { CheckCircle2, Clock, Lock, Target } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useMatch } from '../context/MatchContext'
import { matchApi } from '../services/api'

const BUCKETS = [
  { id: '0-5', label: '0–5 runs', hint: 'Tight / Wicket Over' },
  { id: '6-10', label: '6–10 runs', hint: 'Balanced Over' },
  { id: '11+', label: '11+ runs', hint: 'Big Over' },
]

export function PredictionsPage() {
  const { isAuthenticated } = useAuth()
  const { match, balls, refreshMatch } = useMatch()

  const [predictions, setPredictions] = useState([])
  const [selectedBucket, setSelectedBucket] = useState('6-10')
  const [chosenOver, setChosenOver] = useState(null)
  const [loading, setLoading] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [feedback, setFeedback] = useState(null)

  const currentInnings = match?.current_innings || 1
  const legalBalls = match?.legal_balls || 0
  const currentOverInProgress = Math.floor(legalBalls / 6) + 1
  const ballsInCurrentOver = legalBalls % 6
  const ballsRemainingInCurrentOver = 6 - ballsInCurrentOver

  const latestBall = balls.length > 0 ? balls[balls.length - 1] : null
  const currentOverHasStarted = useMemo(() => {
    if (!latestBall) return false
    return (
      latestBall.innings === currentInnings &&
      latestBall.over_number === currentOverInProgress
    )
  }, [latestBall, currentInnings, currentOverInProgress])

  // First guaranteed-open over in the current innings
  const nextOpenOver = currentOverHasStarted
    ? currentOverInProgress + 1
    : currentOverInProgress

  const openOvers = useMemo(() => {
    const list = []
    for (let o = nextOpenOver; o <= Math.min(20, nextOpenOver + 2); o += 1) {
      list.push(o)
    }
    return list
  }, [nextOpenOver])

  // Keep chosenOver valid as overs advance
  const targetOver =
    chosenOver && openOvers.includes(chosenOver) ? chosenOver : openOvers[0] || nextOpenOver

  const loadPredictions = useCallback(async () => {
    if (!isAuthenticated) return
    setLoading(true)
    try {
      const data = await matchApi.myPredictions('demo')
      setPredictions(data)
    } catch {
      // Ignore silent refresh errors
    } finally {
      setLoading(false)
    }
  }, [isAuthenticated])

  useEffect(() => {
    loadPredictions()
  }, [loadPredictions, legalBalls])

  const existingForTarget = useMemo(
    () =>
      predictions.find(
        (p) => p.innings === currentInnings && p.over_number === targetOver
      ),
    [predictions, currentInnings, targetOver]
  )

  async function handleSubmit() {
    setFeedback(null)
    setSubmitting(true)
    try {
      await matchApi.submitPrediction('demo', {
        innings: currentInnings,
        over: targetOver,
        bucket: selectedBucket,
      })
      setFeedback({
        type: 'success',
        text: `Prediction locked in: ${selectedBucket} runs for Innings ${currentInnings}, Over ${targetOver}.`,
      })
      await loadPredictions()
    } catch (err) {
      const detail = err?.response?.data?.detail || 'Could not submit prediction.'
      if (err?.response?.status === 400 && detail.toLowerCase().includes('locked')) {
        await refreshMatch()
        const fallbackOver = Math.min(20, targetOver + 1)
        setChosenOver(fallbackOver)
        setFeedback({
          type: 'error',
          text: `${detail} Switched target to Over ${fallbackOver} — click Lock Prediction to submit for Over ${fallbackOver}.`,
        })
      } else {
        setFeedback({ type: 'error', text: detail })
      }
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-2">
            <Target className="h-6 w-6 text-emerald-400" />
            Prediction Centre
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Predict total runs for an upcoming over. Exact bucket: <strong className="text-emerald-400">10 pts</strong> &bull; Adjacent: <strong className="text-amber-300">3 pts</strong>.
          </p>
        </div>

        {match && (
          <div className="rounded-xl bg-[#0B1120] px-4 py-2.5 ring-1 ring-slate-800 text-sm">
            <span className="text-slate-400">Live Score: </span>
            <span className="font-bold text-white tabular-nums">
              {match.total_runs}/{match.wickets} ({match.overs} ov)
            </span>
          </div>
        )}
      </div>

      {/* Active Prediction Card */}
      <section className="rounded-2xl bg-[#0B1120] p-5 sm:p-6 ring-1 ring-slate-800/90 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800/80 pb-4">
          <div>
            <span className="text-xs font-semibold uppercase tracking-wider text-emerald-400">
              Select Upcoming Over
            </span>
            <div className="mt-1.5 flex flex-wrap items-center gap-2">
              {openOvers.map((ov) => (
                <button
                  key={ov}
                  type="button"
                  onClick={() => {
                    setChosenOver(ov)
                    setFeedback(null)
                  }}
                  className={`rounded-xl px-3.5 py-1.5 text-sm font-bold transition-colors ${
                    targetOver === ov
                      ? 'bg-emerald-500 text-slate-950'
                      : 'bg-slate-900 text-slate-300 ring-1 ring-slate-700 hover:text-white'
                  }`}
                >
                  Inn {currentInnings} &bull; Over {ov}
                </button>
              ))}
            </div>
          </div>

          <div className="inline-flex items-center gap-2 rounded-xl bg-slate-900 px-3.5 py-2 text-xs font-medium text-slate-300 ring-1 ring-slate-800">
            <Clock className="h-4 w-4 text-amber-400" />
            {currentOverHasStarted ? (
              <span>
                Over {currentOverInProgress}: {ballsInCurrentOver}/6 balls ({ballsRemainingInCurrentOver} left)
              </span>
            ) : (
              <span>Over {targetOver} open until 1st ball</span>
            )}
          </div>
        </div>

        {!isAuthenticated ? (
          <div className="rounded-xl bg-slate-900/70 p-6 text-center space-y-3">
            <p className="text-sm text-slate-300">
              Sign in as a fan to submit over predictions and earn leaderboard points.
            </p>
            <Link
              to="/login"
              className="inline-flex items-center rounded-xl bg-emerald-500 px-5 py-2.5 text-sm font-bold text-slate-950 hover:bg-emerald-400"
            >
              Sign In to Predict
            </Link>
          </div>
        ) : existingForTarget ? (
          <div className="rounded-xl bg-emerald-500/10 p-5 ring-1 ring-emerald-500/30 flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <CheckCircle2 className="h-6 w-6 text-emerald-400 shrink-0" />
              <div>
                <p className="text-sm font-bold text-white">
                  Prediction Submitted for Over {targetOver}:{' '}
                  <span className="text-emerald-300">{existingForTarget.bucket} runs</span>
                </p>
                <p className="text-xs text-slate-300">
                  Status: {existingForTarget.status} &bull; Points are awarded automatically when Over {targetOver} finishes.
                </p>
              </div>
            </div>
            <span className="inline-flex items-center gap-1.5 rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-semibold text-slate-300">
              <Lock className="h-3.5 w-3.5" /> 1 per over
            </span>
          </div>
        ) : (
          <div className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-3">
              {BUCKETS.map((b) => {
                const active = selectedBucket === b.id
                return (
                  <button
                    key={b.id}
                    type="button"
                    onClick={() => setSelectedBucket(b.id)}
                    className={`rounded-xl p-4 text-left transition-all ring-1 ${
                      active
                        ? 'bg-emerald-500/15 ring-emerald-400 text-white'
                        : 'bg-slate-900/70 ring-slate-800 text-slate-300 hover:ring-slate-700'
                    }`}
                  >
                    <p className="text-lg font-bold">{b.label}</p>
                    <p className="text-xs text-slate-400 mt-1">{b.hint}</p>
                  </button>
                )
              })}
            </div>

            {feedback && (
              <div
                role="alert"
                className={`rounded-xl px-4 py-3 text-sm ${
                  feedback.type === 'success'
                    ? 'bg-emerald-500/10 text-emerald-300 ring-1 ring-emerald-500/30'
                    : 'bg-red-500/10 text-red-300 ring-1 ring-red-500/30'
                }`}
              >
                {feedback.text}
              </div>
            )}

            <button
              type="button"
              disabled={submitting || targetOver > 20}
              onClick={handleSubmit}
              className="w-full sm:w-auto rounded-xl bg-emerald-500 px-6 py-3 text-sm font-bold text-slate-950 hover:bg-emerald-400 disabled:opacity-50 transition-colors"
            >
              {submitting
                ? 'Submitting...'
                : `Lock Prediction (${selectedBucket} runs for Over ${targetOver})`}
            </button>
          </div>
        )}
      </section>

      {/* Prediction History */}
      {isAuthenticated && (
        <section className="rounded-2xl bg-[#0B1120] p-5 sm:p-6 ring-1 ring-slate-800/90 space-y-4">
          <h2 className="text-lg font-bold text-white">Your Prediction History</h2>

          {loading && predictions.length === 0 ? (
            <p className="text-sm text-slate-400">Loading predictions...</p>
          ) : predictions.length === 0 ? (
            <p className="text-sm text-slate-400">
              You haven&apos;t submitted any predictions yet. Pick a bucket above to get started!
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-400">
                    <th className="py-2.5 pr-4">Innings</th>
                    <th className="py-2.5 pr-4">Over</th>
                    <th className="py-2.5 pr-4">Bucket</th>
                    <th className="py-2.5 pr-4">Status</th>
                    <th className="py-2.5 text-right">Points</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/70">
                  {predictions.map((p) => (
                    <tr key={p.id}>
                      <td className="py-3 pr-4 text-slate-300">Innings {p.innings}</td>
                      <td className="py-3 pr-4 font-medium text-white">Over {p.over_number}</td>
                      <td className="py-3 pr-4">
                        <span className="rounded-md bg-slate-800 px-2.5 py-1 text-xs font-semibold text-slate-200">
                          {p.bucket}
                        </span>
                      </td>
                      <td className="py-3 pr-4">
                        <span
                          className={`text-xs font-semibold ${
                            p.status === 'SCORED' ? 'text-emerald-400' : 'text-amber-300'
                          }`}
                        >
                          {p.status}
                        </span>
                      </td>
                      <td className="py-3 text-right font-bold tabular-nums text-white">
                        {p.status === 'SCORED' ? `+${p.points}` : '—'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}
    </div>
  )
}

export function formatOverBall(ball) {
  return `${ball.over_number - 1}.${ball.ball_number}`
}

export function getBallBadge(ball) {
  if (ball.is_wicket) {
    return {
      label: 'W',
      bg: 'bg-red-500/20 text-red-400 border-red-500/40',
      pill: 'bg-red-500 text-white',
      tag: 'WICKET',
    }
  }
  if (ball.extra_type === 'wide') {
    return {
      label: 'WD',
      bg: 'bg-purple-500/15 text-purple-300 border-purple-500/30',
      pill: 'bg-purple-600 text-white',
      tag: 'WIDE',
    }
  }
  if (ball.extra_type === 'noball') {
    return {
      label: ball.batter_runs > 0 ? `NB+${ball.batter_runs}` : 'NB',
      bg: 'bg-purple-500/15 text-purple-300 border-purple-500/30',
      pill: 'bg-purple-600 text-white',
      tag: 'NO BALL',
    }
  }
  if (ball.batter_runs === 6) {
    return {
      label: '6',
      bg: 'bg-sky-500/20 text-sky-300 border-sky-500/40',
      pill: 'bg-sky-500 text-slate-950 font-bold',
      tag: 'SIX',
    }
  }
  if (ball.batter_runs === 4) {
    return {
      label: '4',
      bg: 'bg-amber-500/20 text-amber-300 border-amber-500/40',
      pill: 'bg-amber-400 text-slate-950 font-bold',
      tag: 'FOUR',
    }
  }
  if (ball.batter_runs === 0) {
    return {
      label: '•',
      bg: 'bg-slate-800/80 text-slate-400 border-slate-700',
      pill: 'bg-slate-700 text-slate-300',
      tag: 'DOT',
    }
  }
  return {
    label: String(ball.batter_runs),
    bg: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
    pill: 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40',
    tag: `${ball.batter_runs} RUN${ball.batter_runs > 1 ? 'S' : ''}`,
  }
}

export function formatTime(iso) {
  if (!iso) return ''
  try {
    return new Date(iso).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })
  } catch {
    return ''
  }
}

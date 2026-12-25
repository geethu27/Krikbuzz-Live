import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'
import { getWsUrl, matchApi, portalApi } from '../services/api'

const MatchContext = createContext(null)

export function MatchProvider({ children }) {
  const [activeMatchId, setActiveMatchId] = useState('demo')
  const [matches, setMatches] = useState(() => {
    try {
      const cached = localStorage.getItem('krikbuzz_live_matches')
      return cached ? JSON.parse(cached) : []
    } catch {
      return []
    }
  })
  const [match, setMatch] = useState(() => {
    try {
      const cached = localStorage.getItem('krikbuzz_live_matches')
      const arr = cached ? JSON.parse(cached) : []
      return arr.find((m) => m.id === 'demo') || arr[0] || null
    } catch {
      return null
    }
  })
  const [balls, setBalls] = useState([])
  const [chatMessages, setChatMessages] = useState([])
  const [inningsSummary, setInningsSummary] = useState(null)
  const [wicketAlerts, setWicketAlerts] = useState(false)
  const [connectionStatus, setConnectionStatus] = useState('Reconnecting')
  const [loading, setLoading] = useState(() => !localStorage.getItem('krikbuzz_live_matches'))
  const [error, setError] = useState(null)

  const wicketAlertsRef = useRef(false)
  useEffect(() => {
    wicketAlertsRef.current = wicketAlerts
  }, [wicketAlerts])

  const toggleWicketAlerts = useCallback(async () => {
    if (wicketAlerts) {
      setWicketAlerts(false)
      return
    }
    if (typeof Notification !== 'undefined') {
      const perm = Notification.permission === 'granted' ? 'granted' : await Notification.requestPermission()
      if (perm === 'granted') {
        setWicketAlerts(true)
      }
    } else {
      setWicketAlerts(true)
    }
  }, [wicketAlerts])

  const lastSeqRef = useRef(0)
  const seenSeqsRef = useRef(new Set())
  const wsRef = useRef(null)
  const reconnectTimerRef = useRef(null)
  const retryAttemptRef = useRef(0)

  const selectMatch = useCallback((id) => {
    const nextId = id || 'demo'
    setActiveMatchId(nextId)
  }, [])

  const refreshMatch = useCallback(async () => {
    try {
      const listRes = await matchApi.list()
      const all = listRes.matches || []
      if (all.length > 0) {
        setMatches(all)
        try {
          localStorage.setItem('krikbuzz_live_matches', JSON.stringify(all))
        } catch {
          // ignore storage quota
        }
        const current = all.find((m) => m.id === activeMatchId) || all[0]
        setMatch(current)
      }
      setError(null)
    } catch (err) {
      setError(err?.response?.data?.detail || 'Unable to load live match data.')
    }
  }, [activeMatchId])

  // Hydrate live score immediately (never blocked by balls or chat history)
  useEffect(() => {
    let mounted = true

    matchApi
      .list()
      .then((listData) => {
        if (!mounted) return
        const all = listData.matches || []
        setMatches(all)
        try {
          localStorage.setItem('krikbuzz_live_matches', JSON.stringify(all))
        } catch {
          // ignore
        }
        const active = all.find((m) => m.id === activeMatchId) || all[0] || null
        setMatch(active)
        setError(null)
      })
      .catch((err) => {
        if (mounted) {
          setError(err?.response?.data?.detail || 'Failed to connect to Krikbuzz Live server.')
        }
      })
      .finally(() => {
        if (mounted) setLoading(false)
      })

    // Load balls & chat in parallel without blocking the live score render
    Promise.allSettled([
      matchApi.balls(activeMatchId, 0),
      matchApi.chatHistory(activeMatchId),
    ]).then(([ballsRes, chatRes]) => {
      if (!mounted) return
      if (ballsRes.status === 'fulfilled') {
        const initialBalls = ballsRes.value.balls || []
        const seen = new Set()
        let maxSeq = 0
        for (const b of initialBalls) {
          seen.add(b.seq)
          if (b.seq > maxSeq) maxSeq = b.seq
        }
        seenSeqsRef.current = seen
        lastSeqRef.current = maxSeq
        setBalls(initialBalls)
      }
      if (chatRes.status === 'fulfilled') {
        setChatMessages(chatRes.value.messages || [])
      }
    })

    // Warm portal cache in background
    Promise.allSettled([
      portalApi.teams(),
      portalApi.schedule({}),
      portalApi.archives({}),
      portalApi.gallery(),
    ])

    return () => {
      mounted = false
    }
  }, [activeMatchId])

  // Keep all 4 live matches' scores updated smoothly every 3.5s
  useEffect(() => {
    const timer = setInterval(() => {
      matchApi
        .list()
        .then((res) => {
          const all = res.matches || []
          if (all.length > 0) {
            setMatches(all)
            try {
              sessionStorage.setItem('krikbuzz_live_matches', JSON.stringify(all))
            } catch {
              // ignore
            }
          }
        })
        .catch(() => {})
    }, 3500)
    return () => clearInterval(timer)
  }, [])

  // WebSocket connection for activeMatchId with sequence-based replay
  useEffect(() => {
    let unmounted = false

    function connect() {
      if (unmounted) return
      const since = lastSeqRef.current
      const url = getWsUrl(activeMatchId, since)
      setConnectionStatus('Reconnecting')

      const ws = new WebSocket(url)
      wsRef.current = ws

      ws.onopen = () => {
        if (unmounted) return
        retryAttemptRef.current = 0
        setConnectionStatus('Connected')
      }

      ws.onmessage = (event) => {
        if (unmounted) return
        try {
          const payload = JSON.parse(event.data)
          if (payload.type === 'ball' && payload.ball) {
            const b = payload.ball
            if (b.match_id && b.match_id !== activeMatchId) return
            if (!seenSeqsRef.current.has(b.seq)) {
              seenSeqsRef.current.add(b.seq)
              if (b.seq > lastSeqRef.current) {
                lastSeqRef.current = b.seq
              }
              setBalls((prev) => [...prev, b].sort((a, c) => a.seq - c.seq))
              if (b.is_wicket && wicketAlertsRef.current && typeof Notification !== 'undefined' && Notification.permission === 'granted') {
                new Notification('WICKET! — Krikbuzz Live', {
                  body: `${b.bowler} dismisses ${b.batter} (${b.over_number - 1}.${b.ball_number} ov)`,
                })
              }
            }
            if (payload.match) {
              setMatch(payload.match)
              setMatches((prev) =>
                prev.map((m) => (m.id === payload.match.id ? payload.match : m))
              )
            } else {
              refreshMatch()
            }
          } else if (payload.type === 'commentary') {
            setBalls((prev) =>
              prev.map((item) =>
                item.seq === payload.seq ? { ...item, commentary: payload.commentary } : item
              )
            )
          } else if (payload.type === 'innings_summary') {
            setInningsSummary({
              innings: payload.innings,
              team: payload.team,
              score: payload.score,
              highlights: payload.highlights || [],
            })
          } else if (payload.type === 'chat' && payload.message) {
            const msg = payload.message
            setChatMessages((prev) => {
              if (prev.some((m) => m.id === msg.id)) return prev
              return [...prev, msg]
            })
          }
        } catch {
          // Ignore malformed frames
        }
      }

      ws.onerror = () => {
        if (!unmounted) {
          setConnectionStatus(navigator.onLine ? 'Reconnecting' : 'Offline')
        }
      }

      ws.onclose = () => {
        if (unmounted) return
        setConnectionStatus(navigator.onLine ? 'Reconnecting' : 'Offline')
        const delay = Math.min(1000 * 2 ** retryAttemptRef.current, 10000)
        retryAttemptRef.current += 1
        reconnectTimerRef.current = setTimeout(connect, delay)
      }
    }

    connect()

    const handleOnline = () => {
      if (wsRef.current?.readyState !== WebSocket.OPEN) {
        clearTimeout(reconnectTimerRef.current)
        retryAttemptRef.current = 0
        connect()
      }
    }
    const handleOffline = () => setConnectionStatus('Offline')

    window.addEventListener('online', handleOnline)
    window.addEventListener('offline', handleOffline)

    return () => {
      unmounted = true
      clearTimeout(reconnectTimerRef.current)
      window.removeEventListener('online', handleOnline)
      window.removeEventListener('offline', handleOffline)
      if (wsRef.current) {
        wsRef.current.close()
      }
    }
  }, [activeMatchId, refreshMatch])

  return (
    <MatchContext.Provider
      value={{
        activeMatchId,
        selectMatch,
        matches,
        match,
        balls,
        chatMessages,
        inningsSummary,
        wicketAlerts,
        toggleWicketAlerts,
        connectionStatus,
        loading,
        error,
        refreshMatch,
      }}
    >
      {children}
    </MatchContext.Provider>
  )
}

export function useMatch() {
  const ctx = useContext(MatchContext)
  if (!ctx) throw new Error('useMatch must be used within MatchProvider')
  return ctx
}

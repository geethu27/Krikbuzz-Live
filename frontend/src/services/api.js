import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE_URL || ''

export const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('krikbuzz_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export function getWsUrl(matchId = 'demo', since = 0) {
  const wsBase = import.meta.env.VITE_WS_BASE_URL
  if (wsBase) {
    return `${wsBase.replace(/\/$/, '')}/ws?matchId=${encodeURIComponent(matchId)}&since=${since}`
  }
  if (API_BASE) {
    const derived = API_BASE.replace(/^http/, 'ws').replace(/\/$/, '')
    return `${derived}/ws?matchId=${encodeURIComponent(matchId)}&since=${since}`
  }
  const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  return `${proto}//${window.location.host}/ws?matchId=${encodeURIComponent(matchId)}&since=${since}`
}

export const authApi = {
  signup: (payload) => api.post('/api/auth/signup', payload).then((r) => r.data),
  login: (payload) => api.post('/api/auth/login', payload).then((r) => r.data),
  me: () => api.get('/api/auth/me').then((r) => r.data),
}

export const matchApi = {
  list: () => api.get('/api/matches').then((r) => r.data),
  live: () => api.get('/api/matches/live').then((r) => r.data),
  get: (id = 'demo') => api.get(`/api/matches/${id}`).then((r) => r.data),
  balls: (id = 'demo', since = 0) =>
    api.get(`/api/matches/${id}/balls`, { params: { since } }).then((r) => r.data),
  submitPrediction: (id = 'demo', payload) =>
    api.post(`/api/matches/${id}/predictions`, payload).then((r) => r.data),
  myPredictions: (id = 'demo') =>
    api.get(`/api/matches/${id}/predictions`).then((r) => r.data),
  leaderboard: (id = 'demo') =>
    api.get(`/api/matches/${id}/leaderboard`).then((r) => r.data),
  chatHistory: (id = 'demo') =>
    api.get(`/api/matches/${id}/chat`).then((r) => r.data),
  sendChat: (id = 'demo', text) =>
    api.post(`/api/matches/${id}/chat`, { text }).then((r) => r.data),
  askAi: (id = 'demo', question) =>
    api.post(`/api/matches/${id}/ask`, { question }).then((r) => r.data),
}

const _portalCache = new Map()
const CACHE_TTL_MS = 60_000

async function cachedGet(key, fetcher) {
  const hit = _portalCache.get(key)
  if (hit && Date.now() - hit.ts < CACHE_TTL_MS) {
    return hit.data
  }
  const data = await fetcher()
  _portalCache.set(key, { data, ts: Date.now() })
  return data
}

export const portalApi = {
  teams: () => cachedGet('teams', () => api.get('/api/teams').then((r) => r.data)),
  teamDetail: (id) =>
    cachedGet(`team:${id}`, () => api.get(`/api/teams/${id}`).then((r) => r.data)),
  players: (params = {}) =>
    cachedGet(`players:${JSON.stringify(params)}`, () =>
      api.get('/api/players', { params }).then((r) => r.data)
    ),
  playerDetail: (id) =>
    cachedGet(`player:${id}`, () => api.get(`/api/players/${id}`).then((r) => r.data)),
  schedule: (params = {}) =>
    cachedGet(`schedule:${JSON.stringify(params)}`, () =>
      api.get('/api/schedule', { params }).then((r) => r.data)
    ),
  scheduleDetail: (id) =>
    cachedGet(`scheduleDetail:${id}`, () => api.get(`/api/schedule/${id}`).then((r) => r.data)),
  archives: (params = {}) =>
    cachedGet(`archives:${JSON.stringify(params)}`, () =>
      api.get('/api/archives', { params }).then((r) => r.data)
    ),
  archiveDetail: (id) =>
    cachedGet(`archiveDetail:${id}`, () => api.get(`/api/archives/${id}`).then((r) => r.data)),
  gallery: (category) =>
    cachedGet(`gallery:${category || 'all'}`, () =>
      api.get('/api/gallery', { params: category ? { category } : {} }).then((r) => r.data)
    ),
  standings: () => api.get('/api/standings').then((r) => r.data),
}

export const adminApi = {
  status: () => api.get('/api/admin/status').then((r) => r.data),
  simulate: (id = 'demo') =>
    api.post(`/api/matches/${id}/simulate`).then((r) => r.data),
}

import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { authApi } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem('krikbuzz_user')
      return saved ? JSON.parse(saved) : null
    } catch {
      return null
    }
  })
  const [token, setToken] = useState(() => localStorage.getItem('krikbuzz_token'))
  const [loading, setLoading] = useState(Boolean(localStorage.getItem('krikbuzz_token')))

  const persistSession = useCallback((nextToken, nextUser) => {
    localStorage.setItem('krikbuzz_token', nextToken)
    localStorage.setItem('krikbuzz_user', JSON.stringify(nextUser))
    setToken(nextToken)
    setUser(nextUser)
  }, [])

  const logout = useCallback(() => {
    localStorage.removeItem('krikbuzz_token')
    localStorage.removeItem('krikbuzz_user')
    setToken(null)
    setUser(null)
  }, [])

  useEffect(() => {
    let active = true
    if (!token) {
      setLoading(false)
      return
    }
    authApi
      .me()
      .then((profile) => {
        if (active) {
          setUser(profile)
          localStorage.setItem('krikbuzz_user', JSON.stringify(profile))
        }
      })
      .catch(() => {
        if (active) logout()
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [token, logout])

  const login = useCallback(
    async (email, password) => {
      const data = await authApi.login({ email, password })
      persistSession(data.token, data.user)
      return data.user
    },
    [persistSession]
  )

  const signup = useCallback(
    async (name, email, password) => {
      const data = await authApi.signup({ name, email, password })
      persistSession(data.token, data.user)
      return data.user
    },
    [persistSession]
  )

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        loading,
        isAuthenticated: Boolean(token && user),
        isAdmin: user?.role === 'admin',
        login,
        signup,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}

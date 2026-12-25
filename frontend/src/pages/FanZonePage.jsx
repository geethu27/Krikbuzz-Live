import { useEffect, useRef, useState } from 'react'
import { Loader2, MessageCircle, Send, ShieldAlert } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useMatch } from '../context/MatchContext'
import { matchApi } from '../services/api'
import { formatTime } from '../utils/cricket'

export function FanZonePage() {
  const { isAuthenticated, user } = useAuth()
  const { chatMessages, loading } = useMatch()

  const [text, setText] = useState('')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState('')
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [chatMessages.length])

  async function handleSend(e) {
    e.preventDefault()
    const trimmed = text.trim()
    if (!trimmed) return
    setError('')
    setSending(true)
    try {
      await matchApi.sendChat('demo', trimmed)
      setText('')
    } catch (err) {
      setError(
        err?.response?.data?.detail || 'Unable to send message. Please check your input.'
      )
    } finally {
      setSending(false)
    }
  }

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2">
          <MessageCircle className="h-6 w-6 text-emerald-400" />
          Fan Zone — Live Chat
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Real-time match discussion protected by AI content moderation and rate limiting (5 msgs / 10s).
        </p>
      </div>

      <section className="rounded-2xl bg-[#0B1120] ring-1 ring-slate-800/90 flex flex-col h-[540px]">
        {/* Messages Area */}
        <div className="flex-1 overflow-y-auto p-4 sm:p-5 space-y-3">
          {loading ? (
            <div className="flex items-center justify-center h-full text-sm text-slate-400 gap-2">
              <Loader2 className="h-4 w-4 animate-spin" /> Loading fan chat...
            </div>
          ) : chatMessages.length === 0 ? (
            <div className="flex items-center justify-center h-full text-sm text-slate-400 text-center px-4">
              No messages yet. Be the first fan to cheer on your team!
            </div>
          ) : (
            chatMessages.map((msg) => {
              const isMine = user && msg.user_id === user.id
              return (
                <div
                  key={msg.id}
                  className={`flex flex-col ${isMine ? 'items-end' : 'items-start'}`}
                >
                  <div
                    className={`max-w-[85%] sm:max-w-[70%] rounded-2xl px-4 py-2.5 text-sm ${
                      isMine
                        ? 'bg-emerald-500/15 text-slate-100 ring-1 ring-emerald-500/30'
                        : 'bg-slate-900 text-slate-200 ring-1 ring-slate-800'
                    }`}
                  >
                    <div className="flex items-center gap-2 text-[11px] mb-1">
                      <span className={`font-bold ${isMine ? 'text-emerald-300' : 'text-sky-300'}`}>
                        {msg.user_name}
                      </span>
                      <span className="text-slate-500">{formatTime(msg.created_at)}</span>
                    </div>
                    <p className="break-words leading-relaxed">{msg.text}</p>
                  </div>
                </div>
              )
            })
          )}
          <div ref={bottomRef} />
        </div>

        {/* Error / Moderation Banner */}
        {error && (
          <div
            role="alert"
            className="mx-4 mb-2 flex items-center gap-2 rounded-xl bg-red-500/10 px-3.5 py-2.5 text-xs sm:text-sm text-red-300 ring-1 ring-red-500/30"
          >
            <ShieldAlert className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* Chat Input */}
        <div className="border-t border-slate-800 p-3 sm:p-4">
          {!isAuthenticated ? (
            <div className="flex flex-wrap items-center justify-between gap-2 text-sm text-slate-400">
              <span>Sign in to join the live fan discussion.</span>
              <Link
                to="/login"
                className="rounded-xl bg-emerald-500 px-4 py-2 text-xs font-bold text-slate-950 hover:bg-emerald-400"
              >
                Sign In
              </Link>
            </div>
          ) : (
            <form onSubmit={handleSend} className="flex gap-2">
              <input
                type="text"
                maxLength={500}
                value={text}
                onChange={(e) => setText(e.target.value)}
                placeholder="Share your reaction to the match..."
                className="flex-1 rounded-xl bg-slate-900 px-4 py-2.5 text-sm text-white placeholder-slate-500 ring-1 ring-slate-700 focus:outline-none focus:ring-2 focus:ring-emerald-500"
              />
              <button
                type="submit"
                disabled={sending || !text.trim()}
                className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-bold text-slate-950 hover:bg-emerald-400 disabled:opacity-50 transition-colors"
              >
                {sending ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
                <span className="hidden sm:inline">Send</span>
              </button>
            </form>
          )}
        </div>
      </section>
    </div>
  )
}

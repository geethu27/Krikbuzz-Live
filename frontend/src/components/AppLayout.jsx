import {
  Activity,
  Archive,
  CalendarDays,
  Image as ImageIcon,
  Radio,
  Shield,
  User,
  Users,
} from 'lucide-react'
import { Link, NavLink, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useMatch } from '../context/MatchContext'
import { BrandLogo } from './BrandLogo'
import { ConnectionBadge } from './ConnectionBadge'

const MAIN_NAV = [
  { to: '/live-scores', label: 'Live Scores', icon: Activity, aliases: ['/live'] },
  { to: '/teams', label: 'Teams', icon: Users },
  { to: '/schedule', label: 'Schedule', icon: CalendarDays },
  { to: '/archives', label: 'Archives', icon: Archive },
  { to: '/images', label: 'Images', icon: ImageIcon },
]

export function AppLayout({ children }) {
  const { user, isAuthenticated, isAdmin } = useAuth()
  const { match, connectionStatus } = useMatch()
  const location = useLocation()

  const isNavActive = (item) => {
    if (location.pathname.startsWith(item.to)) return true
    if (item.aliases?.some((a) => location.pathname.startsWith(a))) return true
    return false
  }

  return (
    <div className="min-h-screen flex flex-col text-slate-100">
      {/* Studio-Grade Sticky Glass Header */}
      <header className="sticky top-0 z-40 border-b border-white/[0.07] bg-[#060A13]/85 backdrop-blur-xl">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between gap-4 px-4 sm:px-6">
          <BrandLogo showTagline />

          {/* 5 Primary Portal Navigation Items */}
          <nav aria-label="Primary" className="hidden lg:flex items-center gap-1 rounded-2xl bg-slate-900/70 p-1 ring-1 ring-white/[0.06]">
            {MAIN_NAV.map((item) => {
              const Icon = item.icon
              const active = isNavActive(item)
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  aria-current={active ? 'page' : undefined}
                  className={`inline-flex items-center gap-2 rounded-xl px-3.5 py-2 text-sm font-semibold transition-all ${
                    active
                      ? 'bg-emerald-500 text-slate-950 shadow-sm shadow-emerald-500/25'
                      : 'text-slate-300 hover:bg-white/[0.05] hover:text-white'
                  }`}
                >
                  <Icon className="h-4 w-4" aria-hidden="true" />
                  <span>{item.label}</span>
                </NavLink>
              )
            })}
          </nav>

          {/* Right: Live Mini Ticker + Connection + User Profile / Login */}
          <div className="flex items-center gap-2.5">
            {match && (
              <Link
                to="/live"
                className="hidden xl:inline-flex items-center gap-2 rounded-xl bg-slate-900/90 px-3 py-1.5 text-xs font-semibold text-slate-200 ring-1 ring-white/[0.08] hover:ring-emerald-500/40 transition-colors"
              >
                <Radio className="h-3.5 w-3.5 text-red-400 animate-pulse" />
                <span className="text-emerald-400 font-bold">
                  {match.batting_team === match.team_a ? match.team_a_short : match.team_b_short}
                </span>
                <span className="tabular-nums font-bold text-white">
                  {match.total_runs}/{match.wickets}
                </span>
                <span className="text-slate-400 tabular-nums">({match.overs})</span>
              </Link>
            )}

            <div className="hidden sm:block">
              <ConnectionBadge status={connectionStatus} />
            </div>

            {isAdmin && (
              <Link
                to="/admin"
                className="hidden sm:inline-flex items-center gap-1.5 rounded-xl bg-amber-500/15 px-3 py-2 text-xs font-semibold text-amber-300 ring-1 ring-amber-500/30 hover:bg-amber-500/25"
              >
                <Shield className="h-3.5 w-3.5" />
                Admin
              </Link>
            )}

            {isAuthenticated ? (
              <Link
                to="/profile"
                className="inline-flex items-center gap-2 rounded-xl bg-slate-800/90 px-3.5 py-2 text-xs sm:text-sm font-semibold text-slate-100 ring-1 ring-white/[0.1] hover:ring-emerald-500/40 transition-colors"
              >
                <User className="h-4 w-4 text-emerald-400" />
                <span>{user?.name?.split(' ')[0] || 'Profile'}</span>
              </Link>
            ) : (
              <Link
                to="/login"
                className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2 text-xs sm:text-sm font-bold text-slate-950 hover:bg-emerald-400 transition-colors shadow-sm shadow-emerald-500/25"
              >
                Sign In
              </Link>
            )}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 pb-24 sm:px-6 lg:pb-10">
        {children}
      </main>

      {/* Desktop Footer */}
      <footer className="hidden lg:block border-t border-white/[0.06] bg-[#050811]/90 py-6 text-sm text-slate-400">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6">
          <div>
            <span className="font-bold text-white tracking-tight">KRIKBUZZ LIVE</span>{' '}
            <span className="text-slate-500">&mdash; Every Ball. Every Moment. Live.</span>
          </div>
          <div className="flex items-center gap-5 text-xs font-medium">
            <Link to="/live-scores" className="hover:text-emerald-400 transition-colors">Live Scores</Link>
            <Link to="/teams" className="hover:text-emerald-400 transition-colors">Teams</Link>
            <Link to="/schedule" className="hover:text-emerald-400 transition-colors">Schedule</Link>
            <Link to="/archives" className="hover:text-emerald-400 transition-colors">Archives</Link>
            <Link to="/images" className="hover:text-emerald-400 transition-colors">Images</Link>
          </div>
        </div>
      </footer>

      {/* Mobile Bottom Navigation (5 Primary Sections) */}
      <nav
        aria-label="Mobile Navigation"
        className="fixed bottom-0 inset-x-0 z-40 border-t border-white/[0.08] bg-[#060A13]/95 backdrop-blur-xl lg:hidden"
      >
        <div className="grid grid-cols-5">
          {MAIN_NAV.map((item) => {
            const Icon = item.icon
            const active = isNavActive(item)
            return (
              <NavLink
                key={item.to}
                to={item.to}
                aria-current={active ? 'page' : undefined}
                className={`flex flex-col items-center justify-center gap-1 py-2.5 text-[11px] font-semibold transition-colors ${
                  active ? 'text-emerald-400' : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                <Icon className="h-5 w-5" aria-hidden="true" />
                <span className="truncate max-w-full px-1">{item.label}</span>
              </NavLink>
            )
          })}
        </div>
      </nav>
    </div>
  )
}

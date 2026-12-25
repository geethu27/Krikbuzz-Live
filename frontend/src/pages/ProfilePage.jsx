import { LogOut, Shield, User } from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export function ProfilePage() {
  const { user, isAuthenticated, isAdmin, logout } = useAuth()
  const navigate = useNavigate()

  if (!isAuthenticated) {
    return (
      <div className="mx-auto max-w-md py-10">
        <div className="rounded-2xl bg-[#0B1120] p-6 sm:p-8 ring-1 ring-slate-800 text-center space-y-4">
          <User className="h-10 w-10 text-emerald-400 mx-auto" />
          <h1 className="text-xl font-bold text-white">Fan Profile</h1>
          <p className="text-sm text-slate-400">
            Sign in or create a free fan account to save predictions and join live chat.
          </p>
          <div className="flex justify-center gap-3 pt-2">
            <Link
              to="/login"
              className="rounded-xl bg-emerald-500 px-5 py-2.5 text-sm font-bold text-slate-950 hover:bg-emerald-400"
            >
              Sign In
            </Link>
            <Link
              to="/signup"
              className="rounded-xl bg-slate-800 px-5 py-2.5 text-sm font-semibold text-white ring-1 ring-slate-700 hover:bg-slate-700"
            >
              Sign Up
            </Link>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-xl space-y-6">
      <div className="rounded-2xl bg-[#0B1120] p-6 ring-1 ring-slate-800 space-y-5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3.5">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-emerald-500/15 text-lg font-bold text-emerald-300 ring-1 ring-emerald-500/30">
              {user.name?.charAt(0).toUpperCase()}
            </div>
            <div>
              <h1 className="text-xl font-bold text-white">{user.name}</h1>
              <p className="text-sm text-slate-400">{user.email}</p>
            </div>
          </div>
          <span
            className={`rounded-full px-3 py-1 text-xs font-bold uppercase tracking-wider ${
              isAdmin
                ? 'bg-amber-500/15 text-amber-300 ring-1 ring-amber-500/30'
                : 'bg-emerald-500/15 text-emerald-300 ring-1 ring-emerald-500/30'
            }`}
          >
            {user.role}
          </span>
        </div>

        <div className="flex flex-wrap gap-3 border-t border-slate-800 pt-4">
          {isAdmin && (
            <Link
              to="/admin"
              className="inline-flex items-center gap-2 rounded-xl bg-amber-500/15 px-4 py-2.5 text-sm font-semibold text-amber-300 ring-1 ring-amber-500/30 hover:bg-amber-500/25"
            >
              <Shield className="h-4 w-4" />
              Open Admin Dashboard
            </Link>
          )}
          <button
            type="button"
            onClick={() => {
              logout()
              navigate('/')
            }}
            className="inline-flex items-center gap-2 rounded-xl bg-slate-800 px-4 py-2.5 text-sm font-semibold text-slate-200 hover:bg-slate-700"
          >
            <LogOut className="h-4 w-4" />
            Sign Out
          </button>
        </div>
      </div>
    </div>
  )
}

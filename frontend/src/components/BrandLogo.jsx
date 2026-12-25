import { Link } from 'react-router-dom'

export function BrandLogo({ showTagline = false }) {
  return (
    <Link to="/" className="inline-flex items-center gap-2.5 group focus:outline-none">
      <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-emerald-500 to-teal-600 shadow-sm shadow-emerald-500/20 ring-1 ring-emerald-400/30">
        <svg
          viewBox="0 0 24 24"
          className="h-5 w-5 text-slate-950"
          fill="none"
          stroke="currentColor"
          strokeWidth="2.2"
          strokeLinecap="round"
          strokeLinejoin="round"
          aria-hidden="true"
        >
          <path d="M7 20V6" />
          <path d="M12 20V4" />
          <path d="M17 20V6" />
          <path d="M6 6h12" />
          <circle cx="17" cy="14" r="3" fill="currentColor" stroke="none" />
        </svg>
      </span>
      <span className="flex flex-col leading-tight">
        <span className="text-base sm:text-lg font-bold tracking-tight text-white group-hover:text-emerald-300 transition-colors">
          Krikbuzz <span className="text-emerald-400">Live</span>
        </span>
        {showTagline && (
          <span className="text-[11px] font-medium text-slate-400 tracking-wide">
            Every Ball. Every Moment. Live.
          </span>
        )}
      </span>
    </Link>
  )
}

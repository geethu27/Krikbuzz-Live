import { Wifi, WifiOff, RefreshCw } from 'lucide-react'

export function ConnectionBadge({ status }) {
  if (status === 'Connected') {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-500/10 px-2.5 py-1 text-xs font-medium text-emerald-400 ring-1 ring-emerald-500/30">
        <span className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
        <Wifi className="h-3.5 w-3.5" aria-hidden="true" />
        <span>Connected</span>
      </span>
    )
  }
  if (status === 'Offline') {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full bg-red-500/10 px-2.5 py-1 text-xs font-medium text-red-400 ring-1 ring-red-500/30">
        <WifiOff className="h-3.5 w-3.5" aria-hidden="true" />
        <span>Offline</span>
      </span>
    )
  }
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full bg-amber-500/10 px-2.5 py-1 text-xs font-medium text-amber-300 ring-1 ring-amber-500/30">
      <RefreshCw className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />
      <span>Reconnecting</span>
    </span>
  )
}

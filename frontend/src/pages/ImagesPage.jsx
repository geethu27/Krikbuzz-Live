import { useEffect, useMemo, useState } from 'react'
import { Image as ImageIcon, Loader2, X } from 'lucide-react'
import { SafeImage } from '../components/SafeImage'
import { portalApi } from '../services/api'

const CATEGORIES = [
  'All',
  'International Cricket',
  'Team Photos',
  'Player Portraits',
  'Stadiums',
  'Batting Moments',
  'Bowling Moments',
  'Celebrations',
  'Match Highlights',
]

export function ImagesPage() {
  const [allImages, setAllImages] = useState([])
  const [category, setCategory] = useState('All')
  const [loading, setLoading] = useState(true)
  const [selected, setSelected] = useState(null)

  useEffect(() => {
    portalApi
      .gallery()
      .then((data) => setAllImages(data))
      .catch(() => setAllImages([]))
      .finally(() => setLoading(false))
  }, [])

  const images = useMemo(() => {
    if (category === 'All') return allImages
    return allImages.filter((img) => img.category.toLowerCase() === category.toLowerCase())
  }, [allImages, category])

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl sm:text-3xl font-bold text-white flex items-center gap-2.5">
          <ImageIcon className="h-7 w-7 text-emerald-400" />
          Cricket Gallery
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Browse international cricket moments, stadiums, team photos, and player portraits.
        </p>
      </div>

      {/* Category Pills */}
      <div className="flex flex-wrap gap-2">
        {CATEGORIES.map((cat) => (
          <button
            key={cat}
            type="button"
            onClick={() => setCategory(cat)}
            className={`rounded-full px-3.5 py-1.5 text-xs font-semibold transition-colors ${
              category === cat
                ? 'bg-emerald-500 text-slate-950'
                : 'bg-[#0B1120] text-slate-300 ring-1 ring-slate-800 hover:text-white'
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* Responsive Grid */}
      {loading ? (
        <div className="flex items-center justify-center py-14 text-sm text-slate-400 gap-2">
          <Loader2 className="h-5 w-5 animate-spin text-emerald-400" /> Loading gallery...
        </div>
      ) : images.length === 0 ? (
        <div className="rounded-2xl bg-[#0B1120] p-8 text-center text-sm text-slate-400 ring-1 ring-slate-800">
          No images found in this category.
        </div>
      ) : (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {images.map((img) => (
            <button
              key={img.id}
              type="button"
              onClick={() => setSelected(img)}
              className="glass-card glass-card-hover group text-left rounded-2xl overflow-hidden"
            >
              <div className="overflow-hidden">
                <SafeImage
                  src={img.image_url}
                  alt={img.title}
                  className="h-48 w-full object-cover group-hover:scale-[1.02] transition-transform duration-300"
                />
              </div>
              <div className="p-4 space-y-1">
                <span className="text-[11px] font-bold uppercase tracking-wider text-emerald-400">
                  {img.category}
                </span>
                <h2 className="text-base font-bold text-white">{img.title}</h2>
                <p className="text-xs text-slate-400 line-clamp-2">{img.description}</p>
              </div>
            </button>
          ))}
        </div>
      )}

      {/* Lightbox Viewer */}
      {selected && (
        <div
          role="dialog"
          aria-modal="true"
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/85 p-4"
        >
          <div className="w-full max-w-3xl rounded-2xl bg-[#0B1120] overflow-hidden ring-1 ring-slate-700">
            <div className="relative">
              <SafeImage
                src={selected.image_url}
                alt={selected.title}
                className="w-full max-h-[65vh] object-contain bg-slate-950"
              />
              <button
                type="button"
                aria-label="Close image viewer"
                onClick={() => setSelected(null)}
                className="absolute top-3 right-3 rounded-xl bg-slate-900/90 p-2 text-slate-200 ring-1 ring-slate-700 hover:bg-slate-800"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            <div className="p-5 space-y-2">
              <div className="flex flex-wrap items-center gap-2 text-xs">
                <span className="rounded-full bg-emerald-500/15 px-2.5 py-0.5 font-bold text-emerald-300">
                  {selected.category}
                </span>
                {selected.team_name && (
                  <span className="rounded-full bg-slate-800 px-2.5 py-0.5 text-slate-200">
                    Team: {selected.team_name}
                  </span>
                )}
                {selected.player_name && (
                  <span className="rounded-full bg-slate-800 px-2.5 py-0.5 text-slate-200">
                    Player: {selected.player_name}
                  </span>
                )}
              </div>
              <h2 className="text-xl font-bold text-white">{selected.title}</h2>
              <p className="text-sm text-slate-300">{selected.description}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

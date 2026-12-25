import { useEffect, useState } from 'react'

export function SafeImage({ src, alt, className = '', fallback = '/images/fallback-cricket.svg' }) {
  const [imgSrc, setImgSrc] = useState(src || fallback)

  useEffect(() => {
    setImgSrc(src || fallback)
  }, [src, fallback])

  return (
    <img
      src={imgSrc}
      alt={alt}
      decoding="async"
      onError={() => {
        if (imgSrc !== fallback) setImgSrc(fallback)
      }}
      className={className}
    />
  )
}

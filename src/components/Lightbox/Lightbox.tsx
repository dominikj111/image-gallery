import { useEffect, useState } from 'react'
import type { ImageItem } from '../../types/gallery.types'
import './Lightbox.css'

interface LightboxProps {
  images: ImageItem[]
  activeId: string
  onClose: () => void
}

export function Lightbox({ images, activeId, onClose }: LightboxProps) {
  const base = import.meta.env.BASE_URL
  const initialIndex = images.findIndex(img => img.id === activeId)
  const [index, setIndex] = useState(initialIndex >= 0 ? initialIndex : 0)

  const prev = () => setIndex(i => (i - 1 + images.length) % images.length)
  const next = () => setIndex(i => (i + 1) % images.length)

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
      else if (e.key === 'ArrowLeft') prev()
      else if (e.key === 'ArrowRight') next()
    }
    window.addEventListener('keydown', handler)
    return () => {
      window.removeEventListener('keydown', handler)
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [images.length])

  if (images.length === 0) return null

  const current = images[index]
  const fullSrc = `${base}images/full/${current.filename}`

  const formattedDate = new Intl.DateTimeFormat('en-GB', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  }).format(new Date(current.date + 'T12:00:00'))

  return (
    <div
      className="lightbox"
      role="dialog"
      aria-modal="true"
      aria-label={current.title}
    >
      {/* Backdrop */}
      <div className="lightbox__backdrop" onClick={onClose} />

      {/* Content */}
      <div className="lightbox__content">
        <img
          key={current.id}
          src={fullSrc}
          alt={current.title}
          className="lightbox__img"
        />
        <div className="lightbox__caption">
          <p className="lightbox__title">{current.title}</p>
          <p className="lightbox__date">{formattedDate}</p>
          <p className="lightbox__counter">{index + 1} / {images.length}</p>
        </div>
      </div>

      {/* Prev / Next */}
      {images.length > 1 && (
        <>
          <button className="lightbox__nav lightbox__nav--prev" onClick={prev} aria-label="Previous">‹</button>
          <button className="lightbox__nav lightbox__nav--next" onClick={next} aria-label="Next">›</button>
        </>
      )}

      {/* Close */}
      <button className="lightbox__close" onClick={onClose} aria-label="Close">✕</button>
    </div>
  )
}

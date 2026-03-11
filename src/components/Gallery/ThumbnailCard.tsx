import type { ImageItem } from '../../types/gallery.types'
import './ThumbnailCard.css'

const ACCENTS = ['pink', 'purple', 'yellow', 'coral', 'mint', 'sky'] as const

interface ThumbnailCardProps {
  item: ImageItem
  onClick: () => void
  animationDelay?: number
}

export function ThumbnailCard({ item, onClick, animationDelay = 0 }: ThumbnailCardProps) {
  const accent = ACCENTS[item.order % ACCENTS.length]
  const base = import.meta.env.BASE_URL
  const thumbSrc = `${base}images/${item.thumbnail}`

  const formattedDate = new Intl.DateTimeFormat('en-GB', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  }).format(new Date(item.date + 'T12:00:00'))

  return (
    <button
      className={`thumb-card thumb-card--${accent}`}
      onClick={onClick}
      style={{ animationDelay: `${animationDelay}ms` }}
      aria-label={`Open ${item.title}`}
    >
      <div className="thumb-card__img-wrap">
        <img
          src={thumbSrc}
          alt={item.title}
          loading="lazy"
          className="thumb-card__img"
        />
        <span className="thumb-card__sparkle" aria-hidden="true">✦</span>
      </div>
      <div className="thumb-card__info">
        <p className="thumb-card__title">{item.title}</p>
        <p className="thumb-card__date">{formattedDate}</p>
      </div>
    </button>
  )
}

import type { ImageItem } from '../../types/gallery.types'
import { ThumbnailCard } from './ThumbnailCard'
import './Gallery.css'

interface GalleryProps {
  images: ImageItem[]
  onImageClick: (id: string) => void
}

export function Gallery({ images, onImageClick }: GalleryProps) {
  if (images.length === 0) {
    return (
      <div className="gallery-empty">
        <span aria-hidden="true">🎨</span>
        <p>No drawings yet — check back soon!</p>
      </div>
    )
  }

  return (
    <div className="gallery">
      {images.map((item, i) => (
        <ThumbnailCard
          key={item.id}
          item={item}
          onClick={() => onImageClick(item.id)}
          animationDelay={i * 60}
        />
      ))}
    </div>
  )
}

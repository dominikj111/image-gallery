import { useEffect, useRef } from 'react'
import type { ImageItem } from '../../types/gallery.types'
import { useSlideshow } from '../../hooks/useSlideshow'
import './Slideshow.css'

interface SlideshowProps {
  images: ImageItem[]
  onExit: () => void
}

export function Slideshow({ images, onExit }: SlideshowProps) {
  const { index, setIndex, paused, setPaused } = useSlideshow(images.length)
  const containerRef = useRef<HTMLDivElement>(null)
  const base = import.meta.env.BASE_URL

  // Enter fullscreen on mount
  useEffect(() => {
    const el = containerRef.current
    if (el && el.requestFullscreen) {
      el.requestFullscreen().catch(() => {/* ignore – browser may block */})
    }
    return () => {
      if (document.fullscreenElement) {
        document.exitFullscreen().catch(() => {})
      }
    }
  }, [])

  // ESC exits slideshow
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onExit()
      } else if (e.key === 'ArrowRight') {
        setIndex(i => (i + 1) % images.length)
      } else if (e.key === 'ArrowLeft') {
        setIndex(i => (i - 1 + images.length) % images.length)
      }
    }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [images.length, onExit, setIndex])

  // Also handle fullscreen exit via browser (F11 / Esc from browser)
  useEffect(() => {
    const handler = () => {
      if (!document.fullscreenElement) onExit()
    }
    document.addEventListener('fullscreenchange', handler)
    return () => document.removeEventListener('fullscreenchange', handler)
  }, [onExit])

  if (images.length === 0) {
    return (
      <div className="slideshow slideshow--empty" ref={containerRef}>
        <p>No drawings to show yet!</p>
        <button className="slideshow__exit-btn" onClick={onExit}>✕ Exit</button>
      </div>
    )
  }

  const current = images[index]
  const fullSrc = `${base}images/full/${current.filename}`

  return (
    <div
      className="slideshow"
      ref={containerRef}
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
    >
      {/* Image */}
      <div className="slideshow__img-wrap" key={current.id}>
        <img
          src={fullSrc}
          alt={current.title}
          className="slideshow__img"
        />
      </div>

      {/* Title overlay */}
      <div className="slideshow__title-bar">
        <span className="slideshow__title">{current.title}</span>
        {paused && <span className="slideshow__paused-badge">⏸ Paused</span>}
      </div>

      {/* Dot navigation */}
      <div className="slideshow__dots" role="tablist" aria-label="Image navigation">
        {images.map((img, i) => (
          <button
            key={img.id}
            className={`slideshow__dot${i === index ? ' slideshow__dot--active' : ''}`}
            onClick={() => setIndex(i)}
            role="tab"
            aria-selected={i === index}
            aria-label={`Go to drawing ${i + 1}`}
          />
        ))}
      </div>

      {/* Prev / Next buttons */}
      <button
        className="slideshow__nav slideshow__nav--prev"
        onClick={() => setIndex(i => (i - 1 + images.length) % images.length)}
        aria-label="Previous drawing"
      >‹</button>
      <button
        className="slideshow__nav slideshow__nav--next"
        onClick={() => setIndex(i => (i + 1) % images.length)}
        aria-label="Next drawing"
      >›</button>

      {/* Exit button */}
      <button className="slideshow__exit-btn" onClick={onExit} aria-label="Exit slideshow">
        ✕
      </button>
    </div>
  )
}

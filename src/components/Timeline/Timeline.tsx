import { useEffect, useRef, useState } from 'react'
import type { ImageItem } from '../../types/gallery.types'
import './Timeline.css'

interface TimelineProps {
  images: ImageItem[]
  onImageClick: (id: string) => void
}

function groupByYear(images: ImageItem[]): [string, ImageItem[]][] {
  const map = new Map<string, ImageItem[]>()
  for (const img of images) {
    const year = img.date.slice(0, 4)
    if (!map.has(year)) map.set(year, [])
    map.get(year)!.push(img)
  }
  return Array.from(map.entries()).sort(([a], [b]) => a.localeCompare(b))
}

function formatDate(dateStr: string) {
  return new Intl.DateTimeFormat('en-GB', {
    day: 'numeric',
    month: 'long',
  }).format(new Date(dateStr + 'T12:00:00'))
}

const ACCENT_COLORS = ['#FF6EB4', '#B57BFF', '#FFD93D', '#FF8C69', '#7DDFB8', '#7AC8F5']

const STEPANKA_BIRTH = new Date('2017-06-28')

function ageInYear(year: string): number {
  return parseInt(year) - STEPANKA_BIRTH.getFullYear()
}

function yearSectionId(year: string) {
  return `timeline-year-${year}`
}

export function Timeline({ images, onImageClick }: TimelineProps) {
  const groups = groupByYear(images)
  const years = groups.map(([y]) => y)
  const [activeYear, setActiveYear] = useState<string>(years[0] ?? '')
  const observerRef = useRef<IntersectionObserver | null>(null)

  useEffect(() => {
    if (years.length === 0) return
    observerRef.current?.disconnect()

    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top)
        if (visible.length > 0) {
          const year = visible[0].target.getAttribute('data-year')
          if (year) setActiveYear(year)
        }
      },
      { threshold: 0, rootMargin: '0px 0px -60% 0px' }
    )

    years.forEach((year) => {
      const el = document.getElementById(yearSectionId(year))
      if (el) observer.observe(el)
    })

    observerRef.current = observer
    return () => observer.disconnect()
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [years.join(',')])

  const scrollToYear = (year: string) => {
    const el = document.getElementById(yearSectionId(year))
    if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }

  const base = import.meta.env.BASE_URL

  if (images.length === 0) {
    return (
      <div className="timeline-empty">
        <span>📅</span>
        <p>No drawings yet — check back soon!</p>
      </div>
    )
  }

  return (
    <div className="timeline">
      {groups.map(([year, items]) => (
        <section
          key={year}
          id={yearSectionId(year)}
          data-year={year}
          className="timeline-year"
        >
          <h2 className="timeline-year__heading">
            <span className="timeline-year__badge">{year}</span>
            <span className="timeline-year__age">age {ageInYear(year)}</span>
          </h2>
          <div className="timeline-entries">
            {items.map((item, i) => {
              const color = ACCENT_COLORS[item.order % ACCENT_COLORS.length]
              const thumbSrc = `${base}images/${item.thumbnail}`
              return (
                <article
                  key={item.id}
                  className="timeline-entry"
                  style={{ animationDelay: `${i * 80}ms` }}
                >
                  <div className="timeline-entry__dot" style={{ background: color }} />
                  <button
                    className="timeline-entry__card"
                    onClick={() => onImageClick(item.id)}
                    aria-label={`Open ${item.title}`}
                  >
                    <div className="timeline-entry__img-wrap">
                      <img
                        src={thumbSrc}
                        alt={item.title}
                        loading="lazy"
                        className="timeline-entry__img"
                      />
                    </div>
                    <div className="timeline-entry__info">
                      <span className="timeline-entry__date" style={{ color }}>
                        {formatDate(item.date)}
                      </span>
                      <h3 className="timeline-entry__title">{item.title}</h3>
                    </div>
                  </button>
                </article>
              )
            })}
          </div>
        </section>
      ))}

      {/* Floating per-year jump buttons */}
      <nav className="timeline-nav" aria-label="Jump to year">
        {years.map((year) => (
          <button
            key={year}
            className={`timeline-nav__btn${activeYear === year ? ' timeline-nav__btn--active' : ''}`}
            onClick={() => scrollToYear(year)}
            aria-label={`Jump to ${year}`}
          >
            {year}
          </button>
        ))}
      </nav>
    </div>
  )
}

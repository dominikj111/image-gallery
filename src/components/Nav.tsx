import type { ViewMode } from '../types/gallery.types'
import './Nav.css'

interface NavProps {
  currentView: ViewMode
  onViewChange: (view: ViewMode) => void
}

const VIEWS: { mode: ViewMode; label: string; icon: string }[] = [
  { mode: 'gallery',   label: 'Gallery',   icon: '🖼️' },
  { mode: 'timeline',  label: 'Timeline',  icon: '📅' },
  { mode: 'slideshow', label: 'Slideshow', icon: '▶️' },
]

export function Nav({ currentView, onViewChange }: NavProps) {
  return (
    <nav className="nav">
      {VIEWS.map(({ mode, label, icon }) => (
        <button
          key={mode}
          className={`nav-btn${currentView === mode ? ' nav-btn--active' : ''}`}
          onClick={() => onViewChange(mode)}
          aria-current={currentView === mode ? 'page' : undefined}
        >
          <span className="nav-btn__icon" aria-hidden="true">{icon}</span>
          <span className="nav-btn__label">{label}</span>
        </button>
      ))}
    </nav>
  )
}

import { useState } from 'react'
import type { ViewMode } from './types/gallery.types'
import { useManifest } from './hooks/useManifest'
import { Nav } from './components/Nav'
import { Gallery } from './components/Gallery/Gallery'
import { Timeline } from './components/Timeline/Timeline'
import { Slideshow } from './components/Slideshow/Slideshow'
import { Lightbox } from './components/Lightbox/Lightbox'
import { LoadingSpinner } from './components/ui/LoadingSpinner'
import { ErrorMessage } from './components/ui/ErrorMessage'
import './App.css'

export default function App() {
  const [view, setView] = useState<ViewMode>('gallery')
  const [lightboxId, setLightboxId] = useState<string | null>(null)
  const { manifest, loading, error } = useManifest()

  const images = manifest?.images ?? []

  return (
    <div className="app">
      <header className="app-header">
        <div className="app-header__top">
          <h1 className="app-title">
            <span className="app-title__star" aria-hidden="true">✦</span>
            Štěpanka's Gallery
            <span className="app-title__star" aria-hidden="true">✦</span>
          </h1>
          <p className="app-subtitle">My drawings & sketches</p>
        </div>
        <Nav currentView={view} onViewChange={setView} />
      </header>

      <main className="app-main">
        {loading && <LoadingSpinner />}
        {error && <ErrorMessage message={error} />}
        {!loading && !error && (
          <>
            {view === 'gallery'   && <Gallery   images={images} onImageClick={setLightboxId} />}
            {view === 'timeline'  && <Timeline  images={images} onImageClick={setLightboxId} />}
            {view === 'slideshow' && (
              <Slideshow images={images} onExit={() => setView('gallery')} />
            )}
          </>
        )}
      </main>

      {lightboxId && (
        <Lightbox
          images={images}
          activeId={lightboxId}
          onClose={() => setLightboxId(null)}
        />
      )}
    </div>
  )
}

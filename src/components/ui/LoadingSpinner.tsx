import './LoadingSpinner.css'

export function LoadingSpinner() {
  return (
    <div className="loading-spinner" role="status" aria-label="Loading…">
      <div className="loading-spinner__ring" />
      <p className="loading-spinner__text">Loading drawings…</p>
    </div>
  )
}

import { useState, useEffect } from 'react'
import type { Manifest } from '../types/gallery.types'

interface UseManifestResult {
  manifest: Manifest | null
  loading: boolean
  error: string | null
}

export function useManifest(): UseManifestResult {
  const [manifest, setManifest] = useState<Manifest | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const url = `${import.meta.env.BASE_URL}metadata.json`
    fetch(url)
      .then(res => {
        if (!res.ok) throw new Error(`Could not load metadata.json (${res.status})`)
        return res.json() as Promise<Manifest>
      })
      .then(data => {
        const sorted = [...data.images].sort((a, b) => a.order - b.order)
        setManifest({ ...data, images: sorted })
        setLoading(false)
      })
      .catch(err => {
        setError(err instanceof Error ? err.message : String(err))
        setLoading(false)
      })
  }, [])

  return { manifest, loading, error }
}

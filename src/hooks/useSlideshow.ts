import { useState, useEffect } from 'react'

export const SLIDESHOW_INTERVAL_MS = 5000

interface UseSlideshowResult {
  index: number
  setIndex: React.Dispatch<React.SetStateAction<number>>
  paused: boolean
  setPaused: React.Dispatch<React.SetStateAction<boolean>>
}

export function useSlideshow(count: number): UseSlideshowResult {
  const [index, setIndex] = useState(0)
  const [paused, setPaused] = useState(false)

  useEffect(() => {
    if (paused || count === 0) return
    const id = setInterval(() => {
      setIndex(i => (i + 1) % count)
    }, SLIDESHOW_INTERVAL_MS)
    return () => clearInterval(id)
  }, [count, paused])

  // Reset to 0 when count changes (new images loaded)
  useEffect(() => {
    setIndex(0)
  }, [count])

  return { index, setIndex, paused, setPaused }
}

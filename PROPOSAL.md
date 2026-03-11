# Architectural Proposal — Štěpanka's Gallery

> Reference document. Describes the design decisions made during initial planning.
> Implementation date: 2025-03-10

---

## Context

Build a colourful, child-friendly portfolio SPA for an 8-year-old girl to display her hand-drawn images.
The app is a static site (no server) deployed to GitHub Pages at `/portfolio-stepanka/`,
mirroring the `eduapps` deployment pattern.
Images are loaded at runtime from `public/images/` (not bundled by Vite),
and a Python script handles image processing and metadata generation.

---

## Deployment flow

```bash
# 1. Process raw images
python3 scripts/process_images.py  # → public/images/ + public/metadata.json

# 2. Build SPA
pnpm build                          # → dist/ with base /portfolio-stepanka/

# 3. Publish
cp -r dist/* ../my-github-pages/public/portfolio-stepanka/
cd ../my-github-pages && git add . && git commit -m "Deploy" && git push
```

---

## Architecture

### No routing library

Three views are managed with a single `useState<ViewMode>` in `App.tsx`.
React Router would add bundle weight and hash-route complexity for only three screens — unnecessary here.

### No state management library

`App.tsx` owns `view` and `lightboxId`. Data flows down via props.
Zustand/Redux would be over-engineering for this scale.

### CSS custom properties, not a framework

Design tokens live in `src/styles/theme.css`. Component styles are co-located (`Component.css`).
This mirrors the `eduapps` pattern exactly and keeps the bundle small.

### Images not bundled by Vite

Images live in `public/images/full/` and `public/images/thumbs/`.
The app fetches `public/metadata.json` at runtime via `useManifest`.
All image/manifest URLs are constructed with `import.meta.env.BASE_URL`
so they resolve correctly both in dev (`/`) and production (`/portfolio-stepanka/`).

### Python script for image processing

Pillow handles JPEG/PNG resize, EXIF date extraction, and thumbnail generation.
The script is self-contained, has no external dependencies beyond Pillow,
and outputs directly to `public/images/` so the dev workflow is frictionless:
add images → run script → `pnpm dev` shows them immediately.

---

## Design tokens

```css
--color-pink:   #FF6EB4;
--color-purple: #B57BFF;
--color-yellow: #FFD93D;
--color-coral:  #FF8C69;
--color-mint:   #7DDFB8;
--color-sky:    #7AC8F5;

--bg-page:    #FFF5FB;   /* warm soft white */
--font-display: 'Fredoka One', cursive;
--font-body:    'Nunito', sans-serif;
```

Card accent colours rotate: `ACCENTS[item.order % 6]`

---

## Data model

```json
{
  "generated": "2025-03-10T12:00:00Z",
  "images": [
    {
      "id": "unicorn-rainbow",
      "filename": "unicorn-rainbow.jpg",
      "thumbnail": "thumbs/unicorn-rainbow.jpg",
      "title": "Unicorn Rainbow",
      "date": "2024-02-15",
      "order": 1,
      "width": 1200,
      "height": 900
    }
  ]
}
```

The `thumbnail` field is a path relative to `public/images/`.
The app builds full URLs as:

```ts
const base = import.meta.env.BASE_URL;
const fullSrc  = `${base}images/full/${item.filename}`;
const thumbSrc = `${base}images/${item.thumbnail}`;
```

---

## Component tree

```
App
├── Nav                        (3 buttons: Gallery / Timeline / Slideshow)
├── Gallery                    (view === 'gallery')
│   └── ThumbnailCard × N
├── Timeline                   (view === 'timeline')
├── Slideshow                  (view === 'slideshow', fixed overlay)
└── Lightbox                   (lightboxId !== null, fixed overlay)
```

---

## Python script design

- Input: directory of JPG/PNG files
- Reads EXIF `DateTimeOriginal` (tag 0x9003) → fallback `DateTime` (0x0132) → file mtime
- Title: strip extension, replace `_`/`-` with spaces, `title()` → `"Unicorn Rainbow"`
- Full output: max 1920 px longest edge, LANCZOS, JPEG quality 88
- Thumbnails: `Image.thumbnail((400, 300))`, quality 80
- Sorts records by date → assigns `order` (1-based)
- Writes `public/images/metadata.json` and copies to `public/metadata.json`

---

## Key file paths

| File | Purpose |
| ---- | ------- |
| `vite.config.ts` | `base` path switch (prod / dev) |
| `src/styles/theme.css` | All CSS custom properties |
| `src/types/gallery.types.ts` | `ImageItem`, `Manifest`, `ViewMode` |
| `src/hooks/useManifest.ts` | Fetch + sort metadata.json |
| `src/hooks/useSlideshow.ts` | `setInterval` auto-advance, pause on hover |
| `src/components/Slideshow/Slideshow.tsx` | Fullscreen API, keyboard nav |
| `src/components/Lightbox/Lightbox.tsx` | Overlay, arrow keys, backdrop close |
| `scripts/process_images.py` | Image pipeline |
| `public/metadata.json` | Runtime manifest (generated) |

---

## Alternatives considered

| Decision | Alternative | Why rejected |
| -------- | ----------- | ------------ |
| `useState` view switching | React Router | Overkill for 3 views; adds bundle weight |
| Pure CSS | Tailwind | Extra tooling; CSS vars are sufficient |
| Images in `public/` | Bundled via `import` | Can't add images without rebuild |
| Pillow Python | Sharp (Node) | Simpler standalone script, no extra build step |

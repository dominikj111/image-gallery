export interface ImageItem {
  id: string;
  filename: string;
  thumbnail: string; // relative to public/images/, e.g. "thumbs/unicorn.jpg"
  title: string;
  date: string;      // ISO date "YYYY-MM-DD"
  order: number;
  width: number;
  height: number;
}

export interface Manifest {
  generated: string;
  images: ImageItem[];
}

export type ViewMode = 'gallery' | 'timeline' | 'slideshow';

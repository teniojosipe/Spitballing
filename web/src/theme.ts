// Colors and backdrop, in the Meadow Journal template's palette.
// Swap these to restyle the whole site.
export const PALETTE = {
  panel: "#7b8fc6", // periwinkle: the big header panels
  deep: "#33321f", // bark: dark cards and the active nav pill
  olive: "#73714a", // olive: secondary cards
  ink: "#1c2036", // small caps text on the panels
}

// Put a photo URL here (e.g. an Unsplash basketball court) to use a photo
// behind the site instead of the drawn court.
export const BACKDROP_IMAGE: string | null = null

// Percentile colors, low to high: pale periwinkle -> periwinkle -> olive -> bark.
const STOPS = [
  [0, [190, 200, 232]],
  [40, [123, 143, 198]],
  [75, [115, 113, 74]],
  [100, [51, 50, 31]],
] as const

export function pctColor(v: number): string {
  const x = Math.max(0, Math.min(100, v))
  for (let i = 1; i < STOPS.length; i++) {
    const [p1, c1] = STOPS[i - 1]
    const [p2, c2] = STOPS[i]
    if (x <= p2) {
      const t = (x - p1) / (p2 - p1)
      const c = c1.map((a, j) => Math.round(a + (c2[j] - a) * t))
      return `rgb(${c.join(",")})`
    }
  }
  return "rgb(51,50,31)"
}

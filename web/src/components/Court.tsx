// The drawn basketball court behind the site (used when BACKDROP_IMAGE is null).
export default function Court() {
  const line = { fill: "none", stroke: "rgba(255,255,255,.75)", strokeWidth: 6 }
  return (
    <svg className="fm-court" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice" aria-hidden>
      <defs>
        <linearGradient id="wood" x1="0" x2="1" y1="0" y2="1">
          <stop offset="0" stopColor="#e2b27a" />
          <stop offset="1" stopColor="#c48a52" />
        </linearGradient>
        <pattern id="planks" width="120" height="40" patternUnits="userSpaceOnUse">
          <rect width="120" height="40" fill="url(#wood)" />
          <path d="M0 39.5H120M60 0V40" stroke="rgba(90,50,20,.13)" strokeWidth="1.5" />
        </pattern>
        <radialGradient id="light" cx=".3" cy=".2" r=".9">
          <stop offset="0" stopColor="rgba(255,250,235,.45)" />
          <stop offset="1" stopColor="rgba(40,20,10,.25)" />
        </radialGradient>
      </defs>
      <rect width="1600" height="1000" fill="url(#planks)" />
      {/* paint areas */}
      <rect x="40" y="330" width="380" height="340" fill="rgba(123,143,198,.55)" />
      <rect x="1180" y="330" width="380" height="340" fill="rgba(123,143,198,.55)" />
      <circle cx="800" cy="500" r="120" fill="rgba(123,143,198,.45)" />
      {/* lines */}
      <rect x="40" y="60" width="1520" height="880" {...line} />
      <line x1="800" y1="60" x2="800" y2="940" {...line} />
      <circle cx="800" cy="500" r="120" {...line} />
      <circle cx="800" cy="500" r="40" {...line} />
      <rect x="40" y="330" width="380" height="340" {...line} />
      <rect x="1180" y="330" width="380" height="340" {...line} />
      <path d="M420 380A120 120 0 0 1 420 620" {...line} />
      <path d="M1180 380A120 120 0 0 0 1180 620" {...line} />
      <path d="M40 110H180A400 400 0 0 1 180 890H40" {...line} />
      <path d="M1560 110H1420A400 400 0 0 0 1420 890H1560" {...line} />
      <rect width="1600" height="1000" fill="url(#light)" />
    </svg>
  )
}

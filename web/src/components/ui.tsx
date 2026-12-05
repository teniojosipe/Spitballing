// Small building blocks shared by every page, in the template's style.
import { useState, type ReactNode } from "react"
import { Link } from "react-router-dom"
import { pctColor } from "../theme"
import type { Bar, Player } from "../api"

/** The big periwinkle header panel at the top of each page. */
export function Panel({ credit, title, children }: { credit?: string; title: ReactNode; children?: ReactNode }) {
  return (
    <section className="fm-panel">
      {credit && <div className="fm-credit">{credit}</div>}
      <h1 className="fm-h1">{title}</h1>
      {children}
    </section>
  )
}

/** A card: white (default), deep (bark) or olive. */
export function Card({ tone = "white", title, children, className = "" }:
  { tone?: "white" | "deep" | "olive"; title?: ReactNode; children?: ReactNode; className?: string }) {
  return (
    <section className={`fm-card fm-card-${tone} ${className}`}>
      {title && <div className="fm-card-head">{title}</div>}
      {children}
    </section>
  )
}

export function Meta({ children }: { children: ReactNode }) {
  return <div className="fm-meta">{children}</div>
}

/** Text with **bold ink** words, like the template's diary entries. */
export function Ink({ text }: { text: string }) {
  return <>{text.split("**").map((part, i) => (i % 2 ? <b key={i}>{part}</b> : part))}</>
}

export function Bars({ items }: { items: Bar[] }) {
  return (
    <div className="fm-bars">
      {items.map((b) => (
        <div className="fm-bar" key={b.label}>
          <span>{b.label}</span>
          <div className="fm-track"><div className="fm-fill" style={{ width: `${b.value}%`, background: pctColor(b.value) }} /></div>
          <b style={{ color: pctColor(b.value) }}>{Math.round(b.value)}</b>
        </div>
      ))}
    </div>
  )
}

export function Pills({ options, value, onChange, small }:
  { options: string[]; value: string; onChange: (v: string) => void; small?: boolean }) {
  return (
    <div className={`fm-pills ${small ? "fm-pills-sm" : ""}`} role="tablist">
      {options.map((o) => (
        <button key={o} role="tab" aria-selected={o === value} onClick={() => onChange(o)}>{o}</button>
      ))}
    </div>
  )
}

export function Chip({ children }: { children: ReactNode }) {
  return <span className="fm-chip">{children}</span>
}

export function Watch({ href, label = "Watch" }: { href: string; label?: string }) {
  return (
    <a className="fm-watch" href={href} target="_blank" rel="noreferrer">
      <svg viewBox="0 0 24 24" aria-hidden><path d="M8 5v14l11-7z" fill="currentColor" /></svg>{label}
    </a>
  )
}

export const playerLink = (name: string) => `/player/${encodeURIComponent(name)}`

/** A list of players: name links to their profile, optional score bar and extra columns. */
export function PlayerRows({ rows, score, extra = [], showSeason }:
  { rows: Player[]; score?: string; extra?: string[]; showSeason?: boolean }) {
  if (!rows.length) return <p className="fm-muted">No players to show.</p>
  return (
    <ol className="fm-rows">
      {rows.map((r, i) => (
        <li key={`${r.name}-${r.season}`} className="fm-row">
          <span className="fm-rank">{i + 1}</span>
          <div className="fm-who">
            <Link to={playerLink(r.name)} className="fm-name">{r.name}</Link>
            <div className="fm-sub">
              {r.team}{showSeason && r.season ? ` · ${r.season}` : ""}
              {r.archetype ? <> · <span className="fm-arch">{r.archetype}</span></> : null}
            </div>
          </div>
          {extra.map((k) => <div key={k} className="fm-extra"><small>{k}</small>{String(r[k] ?? "")}</div>)}
          {score && (
            <div className="fm-score">
              <div className="fm-track"><div className="fm-fill" style={{ width: `${r[score]}%`, background: pctColor(Number(r[score])) }} /></div>
              <b>{Math.round(Number(r[score]))}</b>
            </div>
          )}
          <Watch href={r.highlights} />
        </li>
      ))}
    </ol>
  )
}

/** Gold sticker star: click it to spin, like the template's stickers. */
export function Star({ style }: { style?: React.CSSProperties }) {
  const [spin, setSpin] = useState(0)
  return (
    <button className="fm-star" style={{ ...style, transform: `rotate(${spin}deg)` }}
      onClick={() => setSpin((s) => s + 360)} aria-label="Spin the star">
      <svg viewBox="0 0 24 24"><path d="M12 2l2.9 6.6 7.1.7-5.4 4.8 1.6 7-6.2-3.7-6.2 3.7 1.6-7L2 9.3l7.1-.7z" /></svg>
    </button>
  )
}

export function Loading({ error }: { error?: string | null }) {
  return <p className="fm-muted">{error ? `Couldn't load: ${error}` : "Loading…"}</p>
}

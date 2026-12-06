// The frame around every page: backdrop, floating nav dock, data menu, footer.
import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from "react"
import { NavLink, useLocation } from "react-router-dom"
import Court from "./Court"
import { BACKDROP_IMAGE } from "../theme"
import { useData } from "../data"

const NAV = [
  ["/", "Home"], ["/quiz", "Quiz"], ["/archetypes", "Archetypes"], ["/similar", "Similar"],
  ["/player", "Players"], ["/start", "Start here"], ["/about", "How it works"],
] as const

function DataMenu() {
  const { meta, setChoice } = useData()
  const [open, setOpen] = useState(false)
  const box = useRef<HTMLDivElement>(null)
  useEffect(() => {
    const close = (e: MouseEvent) => !box.current?.contains(e.target as Node) && setOpen(false)
    document.addEventListener("mousedown", close)
    return () => document.removeEventListener("mousedown", close)
  }, [])
  if (!meta) return null
  const label = meta.view === "Career averages" ? "Career" : `${meta.view === "3-year average" ? "3-yr" : "Season"} · ${meta.season}`
  return (
    <div className="fm-status" ref={box}>
      <span className="fm-status-on"><i className="fm-dot" />{label}</span>
      <button className="fm-status-more" onClick={() => setOpen(!open)} aria-expanded={open}>data ▾</button>
      {open && (
        <div className="fm-menu">
          <div className="fm-menu-label">Which numbers?</div>
          {meta.views.map((v) => (
            <button key={v} aria-pressed={v === meta.view}
              onClick={() => setChoice(v, meta.season ?? meta.seasons[0])}>{v}</button>
          ))}
          {meta.view !== "Career averages" && (
            <>
              <div className="fm-menu-label">{meta.view === "Single season" ? "Season" : "Ending with season"}</div>
              <select value={meta.season ?? ""} onChange={(e) => setChoice(meta.view, e.target.value)}>
                {meta.seasons.map((s) => <option key={s}>{s}</option>)}
              </select>
            </>
          )}
          <p className="fm-menu-note">Source: {meta.source}</p>
        </div>
      )}
    </div>
  )
}

function Tabs() {
  const loc = useLocation()
  const wrap = useRef<HTMLDivElement>(null)
  const [pill, setPill] = useState({ left: 0, width: 0 })
  const active = NAV.find(([to]) => (to === "/" ? loc.pathname === "/" : loc.pathname.startsWith(to)))?.[0]
  useLayoutEffect(() => {
    const el = wrap.current?.querySelector<HTMLElement>('[aria-current="page"]')
    if (el) setPill({ left: el.offsetLeft, width: el.offsetWidth })
  }, [active])
  return (
    <nav className="fm-tabs" ref={wrap}>
      <span className="fm-tabs-pill" style={{ left: pill.left, width: pill.width }} />
      {NAV.map(([to, label]) => (
        <NavLink key={to} to={to} end={to === "/"} className="fm-tab">{label}</NavLink>
      ))}
    </nav>
  )
}

export default function Shell({ children }: { children: ReactNode }) {
  const loc = useLocation()
  useEffect(() => { window.scrollTo({ top: 0 }) }, [loc.pathname])
  return (
    <div className="fm-root">
      <div className="fm-sky" aria-hidden>
        <div className="fm-sky-layer">
          {BACKDROP_IMAGE ? <img src={BACKDROP_IMAGE} alt="" className="fm-media" /> : <Court />}
        </div>
      </div>
      <header className="fm-dock">
        <NavLink to="/" className="fm-logo"><span className="fm-ball" />ball<b>knower</b></NavLink>
        <Tabs />
        <DataMenu />
      </header>
      <main className="fm-board" key={loc.pathname}>{children}</main>
      <footer className="fm-footer">
        <b>See you courtside.</b>
        <span>Stats from NBA.com via nba_api · Highlights open on YouTube</span>
      </footer>
    </div>
  )
}

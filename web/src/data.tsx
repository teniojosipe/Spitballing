// The site-wide "Data" choice (3-year average / single season / career),
// remembered in the browser between visits.
import { createContext, useContext, useEffect, useState, type ReactNode } from "react"
import { get } from "./api"

export type Meta = {
  source: string; views: string[]; seasons: string[]; view: string; season: string | null
  era: string; players: string[]; teams: string[]; cities: string[]; traits: Record<string, string>; count: number
  quiz: { excites: string[]; your_game: string[]; size: string[] }
  archetypes: Record<string, Record<string, { desc: string; approx: boolean; measures: string[] }>>
}

type Ctx = {
  view?: string; season?: string; meta: Meta | null
  setChoice: (view: string, season?: string) => void
}
const DataCtx = createContext<Ctx>({ meta: null, setChoice: () => {} })
export const useData = () => useContext(DataCtx)

export function DataProvider({ children }: { children: ReactNode }) {
  const saved = JSON.parse(localStorage.getItem("fm-data") ?? "{}")
  const [view, setView] = useState<string | undefined>(saved.view)
  const [season, setSeason] = useState<string | undefined>(saved.season)
  const [meta, setMeta] = useState<Meta | null>(null)

  useEffect(() => {
    get<Meta>("meta", { view, season }).then(setMeta)
  }, [view, season])

  const setChoice = (v: string, s?: string) => {
    setView(v); setSeason(s)
    localStorage.setItem("fm-data", JSON.stringify({ view: v, season: s }))
  }
  return <DataCtx.Provider value={{ view, season, meta, setChoice }}>{children}</DataCtx.Provider>
}

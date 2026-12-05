// Small helpers for talking to the Python API (api.py).
import { useEffect, useState } from "react"
import { useData } from "./data"

export type Player = {
  name: string; team: string; pos?: string; season?: string; archetype?: string
  highlights: string; [key: string]: string | number | undefined
}
export type Bar = { label: string; value: number }

async function call<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(path, init)
  if (!res.ok) throw new Error((await res.json().catch(() => null))?.detail ?? res.statusText)
  return res.json()
}

export function get<T>(path: string, params: Record<string, string | number | undefined>) {
  const qs = new URLSearchParams()
  Object.entries(params).forEach(([k, v]) => v !== undefined && v !== "" && qs.set(k, String(v)))
  return call<T>(`/api/${path}?${qs}`)
}

export function post<T>(path: string, body: unknown) {
  return call<T>(`/api/${path}`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  })
}

/** Fetch an endpoint with the current Data choice; refetches when anything changes. */
export function useApi<T>(path: string | null, params: Record<string, string | number | undefined> = {}) {
  const { view, season } = useData()
  const [data, setData] = useState<T | null>(null)
  const [error, setError] = useState<string | null>(null)
  const key = JSON.stringify([path, params, view, season])
  useEffect(() => {
    if (!path) return
    let live = true
    setError(null)
    get<T>(path, { ...params, view, season })
      .then((d) => live && setData(d))
      .catch((e) => live && setError(String(e.message ?? e)))
    return () => { live = false }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key])
  return { data, error }
}

// A search box with suggestions for picking a player.
import { useId } from "react"

export default function PlayerPicker({ players, value, onChange }:
  { players: string[]; value: string; onChange: (name: string) => void }) {
  const id = useId()
  return (
    <div className="fm-search">
      <svg viewBox="0 0 24 24" aria-hidden><circle cx="11" cy="11" r="7" /><path d="M20 20l-4-4" /></svg>
      <input list={id} defaultValue={value} key={value} placeholder="Search players"
        onChange={(e) => players.includes(e.target.value) && onChange(e.target.value)}
        onFocus={(e) => e.target.select()} />
      <datalist id={id}>{players.map((p) => <option key={p} value={p} />)}</datalist>
    </div>
  )
}

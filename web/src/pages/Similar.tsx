import { useState } from "react"
import { Link } from "react-router-dom"
import { useApi, type Bar, type Player } from "../api"
import { useData } from "../data"
import { Bars, Card, Chip, Loading, Panel, Pills, PlayerRows, playerLink } from "../components/ui"
import PlayerPicker from "../components/PlayerPicker"

type Sim = { era: string; range: string; profile: Bar[]; results: Player[] }

export default function Similar() {
  const { meta } = useData()
  const [name, setName] = useState(localStorage.getItem("fm-player") ?? "Stephen Curry")
  const [scope, setScope] = useState("All of history")
  const { data, error } = useApi<Sim>("similar", { name, scope: scope === "All of history" ? "history" : "today" })
  if (!meta) return <Loading />
  const pick = (n: string) => { setName(n); localStorage.setItem("fm-player", n) }

  return (
    <>
      <Panel credit="Similar players" title={<>Who plays like <b>{name}?</b></>}>
        <div className="fm-navrow">
          <PlayerPicker players={meta.players} value={name} onChange={pick} />
          <Pills options={["All of history", "Today's players"]} value={scope} onChange={setScope} />
        </div>
      </Panel>
      {!data ? <Loading error={error} /> : (
        <div className="fm-split">
          <Card tone="olive" title={<Link to={playerLink(name)}>{name} →</Link>}>
            <p className="fm-on-sub">The profile we match on · {data.era}</p>
            <Bars items={data.profile} />
          </Card>
          <Card title={<>Plays most like {name} <Chip>{data.range}</Chip></>}>
            <PlayerRows rows={data.results} score="Similarity" extra={["Difference"]} showSeason />
            <p className="fm-muted">Each player appears once, with the season that matched best. 90+ means near
              twins (rare), 80+ clearly similar, 60 to 80 some overlap. Stats are compared within each season,
              so eras are compared fairly.</p>
          </Card>
        </div>
      )}
    </>
  )
}

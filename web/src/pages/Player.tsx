import { useNavigate, useParams } from "react-router-dom"
import { useApi, type Bar, type Player } from "../api"
import { useData } from "../data"
import { Bars, Card, Chip, Loading, Panel, PlayerRows, Watch, playerLink } from "../components/ui"
import PlayerPicker from "../components/PlayerPicker"

type Profile = {
  era: string; name: string; team: string; pos: string; group: string; archetype: string; season: string
  stats: Record<string, number>; traits: Bar[]; fits: Bar[]; highlights: string
}

export default function PlayerPage() {
  const { meta } = useData()
  const params = useParams()
  const nav = useNavigate()
  const name = params.name ? decodeURIComponent(params.name) : localStorage.getItem("fm-player") ?? meta?.players[0] ?? ""
  const { data, error } = useApi<Profile>(name ? "player" : null, { name })
  const sim = useApi<{ results: Player[] }>(name ? "similar" : null, { name, top_n: 5 })
  if (!meta) return <Loading />
  const go = (n: string) => { localStorage.setItem("fm-player", n); nav(playerLink(n)) }

  return (
    <>
      <Panel credit="Player" title={<b>{name}</b>}>
        <div className="fm-navrow">
          <PlayerPicker players={meta.players} value={name} onChange={go} />
          {data && <div className="fm-chips">
            <Chip>{data.team}</Chip><Chip>{data.group}</Chip><Chip>{data.archetype}</Chip><Chip>{data.season}</Chip>
          </div>}
        </div>
      </Panel>
      {!data ? <Loading error={error} /> : (
        <>
          <Card tone="deep">
            <div className="fm-statline">
              {Object.entries(data.stats).map(([k, v]) => (
                <div key={k}><small>{k}</small><b>{k === "GP" ? Math.round(v) : v}</b></div>
              ))}
              <Watch href={data.highlights} label="Highlights" />
            </div>
            <p className="fm-on-sub">Per game, {data.era}</p>
          </Card>
          <div className="fm-split fm-even">
            <Card title="Playstyle traits"><Bars items={data.traits} /></Card>
            <Card tone="olive" title={`Archetype fit among ${data.group.toLowerCase()}`}><Bars items={data.fits} /></Card>
          </div>
          <Card title={<>Players like {name} <Chip>all of history</Chip></>}>
            {sim.data ? <PlayerRows rows={sim.data.results} score="Similarity" extra={["Difference"]} showSeason />
              : <Loading error={sim.error} />}
          </Card>
        </>
      )}
    </>
  )
}

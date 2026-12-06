import { useEffect, useState } from "react"
import { useApi, type Player } from "../api"
import { useData } from "../data"
import { Card, Chip, Loading, Panel, Pills, PlayerRows } from "../components/ui"

export default function Archetypes() {
  const { meta } = useData()
  const groups = meta ? Object.keys(meta.archetypes) : []
  const [group, setGroup] = useState("Guards")
  const names = meta ? Object.keys(meta.archetypes[group] ?? {}) : []
  const [name, setName] = useState("")
  useEffect(() => { if (names.length && !names.includes(name)) setName(names[0]) }, [group, meta]) // eslint-disable-line
  const { data, error } = useApi<{ era: string; results: Player[] }>(name ? "archetype" : null, { group, name })
  if (!meta) return <Loading />
  const info = meta.archetypes[group]?.[name]

  return (
    <>
      <Panel credit="Archetypes" title={<>Find players by <b>the role they play.</b></>}>
        <Pills options={groups} value={group} onChange={setGroup} />
        <Pills small options={names} value={name} onChange={setName} />
      </Panel>
      {info && (
        <Card tone="deep" title={name}>
          <p className="fm-on-text">{info.desc}</p>
          <div className="fm-measures">Measured by {info.measures.map((m) => <Chip key={m}>{m}</Chip>)}</div>
          {info.approx && <p className="fm-on-sub">Rough guess: box-score stats don't capture this role well yet.</p>}
        </Card>
      )}
      <Card title={<>Best fits {data && <Chip>{data.era}</Chip>}</>}>
        {data ? <PlayerRows rows={data.results} score="Fit" /> : <Loading error={error} />}
        <p className="fm-muted">Fit is compared only with other {group.toLowerCase()}. The tag under each name is
          the role that player stands out in most.</p>
      </Card>
    </>
  )
}

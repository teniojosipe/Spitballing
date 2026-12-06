import { Link } from "react-router-dom"
import { useApi } from "../api"
import { Card, Loading, Panel, Watch, playerLink } from "../components/ui"

type Pick = { trait: string; name: string; team: string; meaning: string; highlights: string }

export default function Starter() {
  const { data, error } = useApi<{ era: string; results: Pick[] }>("starter")
  return (
    <>
      <Panel credit="Start here" title={<>New to the game? <b>Watch one of each.</b></>}>
        <p className="fm-post">The best player at each part of the game. Watch a few, notice which ones you keep
          rewatching, then take the quiz.</p>
      </Panel>
      {!data ? <Loading error={error} /> : (
        <div className="fm-grid">
          {data.results.map((p, i) => (
            <Card key={p.trait} tone={(["deep", "olive", "white"] as const)[i % 3]}>
              <div className="fm-kicker">{p.trait}</div>
              <Link to={playerLink(p.name)} className="fm-big">{p.name}</Link>
              <p className="fm-card-text">{p.team} · {p.meaning}</p>
              <Watch href={p.highlights} />
            </Card>
          ))}
        </div>
      )}
    </>
  )
}

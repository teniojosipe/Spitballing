import { useEffect, useState } from "react"
import { Link } from "react-router-dom"
import { useApi, type Player } from "../api"
import { useData } from "../data"
import { Card, Chip, Ink, Loading, Meta, PlayerRows, Star, Watch, playerLink } from "../components/ui"

type HomeData = {
  era: string; count: number; top_scorers: Player[]
  spotlight: { name: string; team: string; archetype: string; pts: number; highlights: string }
}

function Clock() {
  const [now, setNow] = useState(new Date())
  useEffect(() => { const t = setInterval(() => setNow(new Date()), 1000); return () => clearInterval(t) }, [])
  const h = now.getHours() % 12 || 12
  const mm = String(now.getMinutes()).padStart(2, "0")
  return <div className="fm-clock">{h}<i>:</i>{mm}<small>{now.getHours() < 12 ? "am" : "pm"}</small></div>
}

const TOOLS = [
  ["/quiz", "Fan quiz", "Six questions, ten players you should **start watching**."],
  ["/archetypes", "Archetypes", "Lob threats, stretch bigs, **primary ball handlers**."],
  ["/similar", "Similar players", "Who **played like** your favorite, across history."],
  ["/start", "Start here", "New to the game? The **best at each skill**."],
]

export default function Home() {
  const { data, error } = useApi<HomeData>("home")
  const { meta } = useData()
  return (
    <>
      <section className="fm-panel fm-hero-panel">
        <div className="fm-credit">BallKnower <b>basketball</b></div>
        <div className="fm-hello">
          <h1 className="fm-h1">Hello, <b>hooper!</b></h1>
          <Clock />
        </div>
        <Meta><span>Today</span><i />{data?.era ?? "…"}</Meta>
        <p className="fm-post">
          <Ink text="Tell us what you **love about the game**, or how you play it, and we'll tell you **who to watch** next." />
        </p>
        <div className="fm-foot">
          <span className="fm-likes"><b>{meta?.count ?? "…"} players</b> · 22 archetypes · 10 playstyle traits</span>
          <Link to="/quiz" className="fm-cta">Take the quiz →</Link>
        </div>
        <Star style={{ position: "absolute", right: "9%", bottom: "-14px" }} />
      </section>

      {!data ? <Loading error={error} /> : (
        <div className="fm-cards">
          <Card tone="deep" title="Spotlight" className="fm-spot">
            <div>
              <div className="fm-big">{data.spotlight.name}</div>
              <div className="fm-on-sub">{data.spotlight.team} · {data.spotlight.archetype}</div>
            </div>
            <div className="fm-big-num">{data.spotlight.pts}<small> pts / game</small></div>
            <div className="fm-row-btns">
              <Link className="fm-ghost" to={playerLink(data.spotlight.name)}>Profile</Link>
              <Watch href={data.spotlight.highlights} label="Highlights" />
            </div>
          </Card>
          <div className="fm-mid">
            {TOOLS.slice(0, 2).map(([to, title, text], i) => (
              <Link key={to} to={to} className={`fm-card fm-card-${i ? "white" : "olive"} fm-tool`}>
                <div className="fm-card-head">{title} <span>→</span></div>
                <p><Ink text={text} /></p>
              </Link>
            ))}
          </div>
          <div className="fm-mid">
            {TOOLS.slice(2).map(([to, title, text], i) => (
              <Link key={to} to={to} className={`fm-card fm-card-${i ? "olive" : "white"} fm-tool`}>
                <div className="fm-card-head">{title} <span>→</span></div>
                <p><Ink text={text} /></p>
              </Link>
            ))}
          </div>
        </div>
      )}

      {data && (
        <Card title={<>Top scorers <Chip>{data.era}</Chip></>}>
          <PlayerRows rows={data.top_scorers} extra={["PTS", "AST", "REB"]} />
        </Card>
      )}
    </>
  )
}

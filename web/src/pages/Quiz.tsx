import { useEffect, useState } from "react"
import { post, type Bar, type Player } from "../api"
import { useData } from "../data"
import { Bars, Card, Chip, Loading, Panel, Pills, PlayerRows } from "../components/ui"

type Result = {
  era: string; results: Player[]; likes: { trait: string; value: number }[]
  hometown: { teams: string[]; message: string }
}

export default function Quiz() {
  const { meta, view, season } = useData()
  const [hometown, setHometown] = useState("")
  const [excites, setExcites] = useState<string[]>([])
  const [yourGame, setYourGame] = useState("")
  const [size, setSize] = useState("Doesn't matter to me")
  const [offense, setOffense] = useState(60)
  const [stars, setStars] = useState(60)
  const [res, setRes] = useState<Result | null>(null)

  useEffect(() => {
    if (meta && !excites.length && !yourGame) {
      setExcites([meta.quiz.excites[0]]); setYourGame(meta.quiz.your_game[0])
    }
  }, [meta]) // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (!yourGame) return
    const t = setTimeout(() => {
      post<Result>("quiz", { view, season, hometown, excites, your_game: yourGame, size, offense, stars }).then(setRes)
    }, 250)
    return () => clearTimeout(t)
  }, [view, season, hometown, excites, yourGame, size, offense, stars])

  if (!meta) return <Loading />
  const toggle = (e: string) => setExcites(excites.includes(e) ? excites.filter((x) => x !== e) : [...excites, e])
  const likes: Bar[] = res?.likes.map((l) => ({ label: l.trait, value: l.value })) ?? []

  return (
    <>
      <Panel credit="Fan quiz" title={<>Find <b>your players.</b></>}>
        <p className="fm-post">Six questions. Your matches update as you answer.</p>
      </Panel>
      <div className="fm-split">
        <Card title="Your answers" className="fm-form">
          <label><span>1. Where are you from? <small className="fm-optional">optional</small></span>
            <input className="fm-input" list="fm-cities" value={hometown} placeholder="City, state (e.g. Austin, TX)"
              onChange={(e) => setHometown(e.target.value)} />
            <datalist id="fm-cities">{meta.cities.map((c) => <option key={c} value={c} />)}</datalist>
            {res?.hometown.message && <span className="fm-hint">{res.hometown.message}</span>}
          </label>
          <div className="fm-q">2. What gets you out of your seat?
            <div className="fm-pills fm-pills-sm fm-wrap">
              {meta.quiz.excites.map((e) => (
                <button key={e} aria-selected={excites.includes(e)} onClick={() => toggle(e)}>{e}</button>
              ))}
            </div>
          </div>
          <label>3. How do you play (or would play)?
            <select value={yourGame} onChange={(e) => setYourGame(e.target.value)}>
              {meta.quiz.your_game.map((g) => <option key={g}>{g}</option>)}
            </select>
          </label>
          <div className="fm-q">4. How tall are you?
            <Pills small options={meta.quiz.size} value={size} onChange={setSize} />
          </div>
          <label><span>5. Defense <span className="fm-range-v">{offense}</span> Offense</span>
            <input type="range" min={0} max={100} value={offense} onChange={(e) => setOffense(+e.target.value)} />
          </label>
          <label><span>6. Hidden gems <span className="fm-range-v">{stars}</span> Superstars</span>
            <input type="range" min={0} max={100} value={stars} onChange={(e) => setStars(+e.target.value)} />
          </label>
        </Card>
        <div className="fm-stack">
          <Card title={<>Your top 10 {res && <Chip>{res.era}</Chip>}</>}>
            {res ? <PlayerRows rows={res.results} score="Match" /> : <Loading />}
          </Card>
          <Card tone="olive" title="What the quiz thinks you like">
            <Bars items={likes} />
          </Card>
        </div>
      </div>
    </>
  )
}

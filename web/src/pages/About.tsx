import { useData } from "../data"
import { Card, Loading, Panel } from "../components/ui"

export default function About() {
  const { meta } = useData()
  if (!meta) return <Loading />
  return (
    <>
      <Panel credit="How it works" title={<>What the <b>numbers</b> mean.</>}>
        <p className="fm-post">Data: {meta.source}. Switch between 3-year averages, one season and careers with the
          data button at the top.</p>
      </Panel>
      <div className="fm-grid fm-grid-2">
        <Card title="Traits">
          <p>Every player gets a 0 to 100 score on each trait. 90 means better than 90% of players in the pool
            you picked. Colors run from pale blue (low) to dark bark (high).</p>
          <ul className="fm-list">{Object.entries(meta.traits).map(([t, d]) => <li key={t}><b>{t}:</b> {d}</li>)}</ul>
        </Card>
        <Card tone="olive" title="Efficiency">
          <p>Efficiency rewards scoring efficiently on real volume: points added over an average shooter taking the
            same shots, blended with shot volume, so a backup big on five dunks a game doesn't outrank a star.
            Tune it with VOLUME_WEIGHT in ballknower/traits.py.</p>
        </Card>
        <Card title="The quiz">
          <p>Your answers decide how much each trait matters to you. Your match score mixes playstyle fit (65%),
            star power or hidden gem (20%) and size fit (15%). Your hometown team gets a small bonus.</p>
        </Card>
        <Card tone="deep" title="Archetypes">
          <p>Each archetype is a recipe of stats per 36 minutes, compared only with players at the same position.
            A player's tag is the role they stand out in most. Transition and switchability are rough guesses
            from box-score stats. Recipes live in ballknower/archetypes.py.</p>
        </Card>
        <Card tone="olive" title="Similar players">
          <p>Compares a player with every player-season since 1996-97, using percentiles within each season so
            eras are fair. The score is 100 minus twice the average gap in percentile points: 90+ near twins,
            80+ clearly similar. Weights live in ballknower/similarity.py.</p>
        </Card>
        <Card title="3-year, season or career">
          <p>The 3-year average combines each player's last 3 seasons, weighted by games played (82+ games).
            Career mode compares everyone across every season you downloaded (150+ games).</p>
        </Card>
      </div>
    </>
  )
}

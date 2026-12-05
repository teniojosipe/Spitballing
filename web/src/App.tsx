import { Route, Routes } from "react-router-dom"
import Shell from "./components/Shell"
import Home from "./pages/Home"
import Quiz from "./pages/Quiz"
import Archetypes from "./pages/Archetypes"
import Similar from "./pages/Similar"
import PlayerPage from "./pages/Player"
import Starter from "./pages/Starter"
import About from "./pages/About"

export default function App() {
  return (
    <Shell>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/quiz" element={<Quiz />} />
        <Route path="/archetypes" element={<Archetypes />} />
        <Route path="/similar" element={<Similar />} />
        <Route path="/player" element={<PlayerPage />} />
        <Route path="/player/:name" element={<PlayerPage />} />
        <Route path="/start" element={<Starter />} />
        <Route path="/about" element={<About />} />
      </Routes>
    </Shell>
  )
}

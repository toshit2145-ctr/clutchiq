import { useEffect, useState } from 'react'
import Assistant from './Assistant'

const API = 'http://127.0.0.1:8000'

const SITE_COLORS: Record<string, string> = { A: '#ff4655', B: '#22d3ee', C: '#facc15' }
const COLOR_A = '#ff4655'
const COLOR_B = '#22d3ee'

const css = `
* { box-sizing: border-box; }
body { margin: 0; background: #0b0f17; color: #e6e9ef; font-family: Inter, system-ui, Segoe UI, Roboto, sans-serif; }
#root { max-width: none; margin: 0; padding: 0; text-align: left; }
.app { max-width: 1100px; margin: 0 auto; padding: 24px 20px 60px; }
.topbar { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; margin-bottom: 20px; }
.brand { font-size: 26px; font-weight: 800; letter-spacing: 1px; }
.brand span { color: #ff4655; }
.tag { color: #8b94a7; font-size: 13px; }
select { background: #141a26; color: #e6e9ef; border: 1px solid #2a3347; border-radius: 8px; padding: 10px 14px; font-size: 15px; }
.tabs { display: flex; gap: 8px; margin-bottom: 20px; flex-wrap: wrap; }
.tab { background: #141a26; color: #8b94a7; border: 1px solid #222b3d; border-radius: 8px; padding: 9px 16px; font-size: 14px; font-weight: 600; cursor: pointer; }
.tab.active { background: #ff4655; border-color: #ff4655; color: #fff; }
.summary { display: flex; gap: 14px; flex-wrap: wrap; margin-bottom: 22px; }
.stat { background: #141a26; border: 1px solid #222b3d; border-radius: 12px; padding: 14px 18px; min-width: 150px; }
.stat b { display: block; font-size: 24px; }
.stat small { color: #8b94a7; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 16px; align-items: start; }
.card { background: #141a26; border: 1px solid #222b3d; border-radius: 14px; padding: 18px; cursor: pointer; transition: border-color .15s; }
.card:hover { border-color: #ff4655; }
.card.strong { border-color: #ff4655; }
.card-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; gap: 8px; }
.map-name { font-size: 20px; font-weight: 700; text-transform: capitalize; }
.badge { font-size: 11px; font-weight: 700; padding: 4px 9px; border-radius: 20px; white-space: nowrap; }
.badge.strong { background: #ff4655; color: #fff; }
.badge.none { background: #222b3d; color: #8b94a7; }
.big { font-size: 15px; margin-bottom: 10px; }
.big b { font-size: 28px; color: #ff4655; margin-right: 6px; }
.bar { position: relative; height: 10px; background: #222b3d; border-radius: 6px; margin: 6px 0 4px; }
.bar .fill { position: absolute; left: 0; top: 0; bottom: 0; background: #ff4655; border-radius: 6px; }
.bar .league { position: absolute; top: -3px; bottom: -3px; width: 2px; background: #fff; }
.legend { color: #8b94a7; font-size: 12px; margin-bottom: 10px; }
.meta { display: flex; gap: 8px; flex-wrap: wrap; font-size: 12px; color: #8b94a7; }
.chip { background: #0b0f17; border: 1px solid #222b3d; border-radius: 6px; padding: 3px 8px; }
.chip.High { color: #4ade80; }
.chip.Medium { color: #facc15; }
.chip.Low { color: #f87171; }
.detail { margin-top: 14px; border-top: 1px solid #222b3d; padding-top: 12px; font-size: 13px; cursor: default; }
.detail p { margin: 0 0 8px; }
.evidence { max-height: 150px; overflow-y: auto; background: #0b0f17; border-radius: 8px; padding: 8px; font-size: 12px; color: #aeb7c8; }
.evidence div { padding: 2px 0; }
.mapbox { position: relative; width: 100%; aspect-ratio: 1 / 1; background: #0b0f17; border-radius: 10px; overflow: hidden; margin: 6px 0 10px; }
.mapbox img { width: 100%; height: 100%; display: block; object-fit: contain; }
.dot { position: absolute; width: 9px; height: 9px; border-radius: 50%; transform: translate(-50%, -50%); border: 1px solid rgba(0,0,0,.7); opacity: .75; }
.dot:hover { opacity: 1; transform: translate(-50%, -50%) scale(1.8); z-index: 5; }
.sitelegend { display: flex; gap: 14px; font-size: 12px; color: #aeb7c8; margin-bottom: 10px; }
.sitelegend i { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 5px; }
.note { margin-top: 28px; color: #8b94a7; font-size: 12px; line-height: 1.5; }
.msg { color: #8b94a7; padding: 30px 0; }
.err { color: #f87171; }
.pickers { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; margin-bottom: 20px; }
.pickers span { color: #8b94a7; font-weight: 700; }
.cmpmap { background: #141a26; border: 1px solid #222b3d; border-radius: 14px; padding: 18px; margin-bottom: 16px; }
.cmphead { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 10px; }
.cmpteams { display: flex; gap: 14px; flex-wrap: wrap; font-size: 12px; color: #aeb7c8; margin-bottom: 8px; }
.cmpteams i { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 6px; }
.siterow { margin: 12px 0; }
.sitelabel { font-size: 13px; font-weight: 700; margin-bottom: 4px; }
.brow { display: flex; align-items: center; gap: 8px; margin: 3px 0; font-size: 12px; color: #aeb7c8; }
.brow .nm { width: 110px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.track { position: relative; flex: 1; height: 10px; background: #222b3d; border-radius: 6px; }
.track .f { position: absolute; left: 0; top: 0; bottom: 0; border-radius: 6px; }
.track .lg { position: absolute; top: -3px; bottom: -3px; width: 2px; background: #fff; }
.brow .pc { width: 48px; text-align: right; }
.cmpnotes { margin: 12px 0 0; padding: 12px; background: #0b0f17; border-radius: 8px; font-size: 13px; line-height: 1.5; }
.cmpnotes div { padding: 2px 0; }
.lowwarn { color: #facc15; font-size: 12px; margin-top: 8px; }
`

type TeamRow = { team: string; plants: number; matches: number }
type MapRow = {
  map: string
  top_site: string
  share_percent: number
  league_share_percent: number
  strong_tendency: boolean
  p_value: number
  plants_analysed: number
  matches_analysed: number
  confidence: string
}
type Overview = { team: string; total_plants: number; total_matches: number; maps: MapRow[] }
type Evidence = { series_id: number; round: number; opponent: string; event: string }
type Report = {
  pattern: string
  coaching_implication: string
  plants_supporting: number
  evidence: Evidence[]
}
type Point = { x: number; y: number; site: string; round: number; series_id: number; opponent: string }
type PlantData = { image: string; points: Point[] }

type OpPlayer = {
  player: string
  kills: number
  operator_kills: number
  operator_share_percent: number
  matches: number
  matches_with_operator: number
  p_value: number
  specialist: boolean
  top_maps: { map: string; operator_kills: number; kills_on_map: number }[]
  evidence: { series_id: number; opponent: string; operator_kills: number }[]
}
type OpData = { team: string; league_operator_share_percent: number; players: OpPlayer[] }

type CmpTeamInfo = { plants: number; matches: number; confidence: string; strong: boolean }
type CmpMap = {
  map: string
  sites: { site: string; team_a_percent: number; team_b_percent: number; league_percent: number }[]
  team_a: CmpTeamInfo
  team_b: CmpTeamInfo
  notes: string[]
}
type CmpData = { team_a: string; team_b: string; maps: CmpMap[] }

function MapCard({ team, row }: { team: string; row: MapRow }) {
  const [open, setOpen] = useState(false)
  const [report, setReport] = useState<Report | null>(null)
  const [plants, setPlants] = useState<PlantData | null>(null)

  useEffect(() => {
    if (open && !report) {
      fetch(`${API}/api/tendencies?team=${encodeURIComponent(team)}&map_name=${row.map}`)
        .then((r) => r.json())
        .then(setReport)
        .catch(() => setReport(null))
    }
    if (open && !plants) {
      fetch(`${API}/api/plants?team=${encodeURIComponent(team)}&map_name=${row.map}`)
        .then((r) => r.json())
        .then(setPlants)
        .catch(() => setPlants(null))
    }
  }, [open, report, plants, team, row.map])

  const sitesOnMap = plants ? Array.from(new Set(plants.points.map((p) => p.site))).sort() : []

  return (
    <div className={`card ${row.strong_tendency ? 'strong' : ''}`} onClick={() => setOpen(!open)}>
      <div className="card-head">
        <span className="map-name">{row.map}</span>
        <span className={`badge ${row.strong_tendency ? 'strong' : 'none'}`}>
          {row.strong_tendency ? 'STRONG TENDENCY' : 'NO STRONG PREFERENCE'}
        </span>
      </div>

      <div className="big">
        <b>Site {row.top_site}</b>
        {row.share_percent}% of plants
      </div>

      <div className="bar">
        <div className="fill" style={{ width: `${row.share_percent}%` }} />
        <div className="league" style={{ left: `${row.league_share_percent}%` }} />
      </div>
      <div className="legend">White line = league average ({row.league_share_percent}%)</div>

      <div className="meta">
        <span className={`chip ${row.confidence}`}>Confidence: {row.confidence}</span>
        <span className="chip">{row.plants_analysed} plants</span>
        <span className="chip">{row.matches_analysed} matches</span>
        <span className="chip">p = {row.p_value}</span>
      </div>

      {open && (
        <div className="detail" onClick={(e) => e.stopPropagation()}>
          {!report && <p>Loading evidence...</p>}
          {report && (
            <>
              <p><b>Pattern:</b> {report.pattern}</p>
              <p><b>Coaching implication:</b> {report.coaching_implication}</p>
            </>
          )}

          {plants && (
            <>
              <div className="sitelegend">
                {sitesOnMap.map((s) => (
                  <span key={s}>
                    <i style={{ background: SITE_COLORS[s] || '#fff' }} />Site {s}
                  </span>
                ))}
              </div>
              <div className="mapbox">
                <img src={plants.image} alt={row.map} />
                {plants.points.map((p, i) => (
                  <div
                    key={i}
                    className="dot"
                    style={{
                      left: `${p.x * 100}%`,
                      top: `${p.y * 100}%`,
                      background: SITE_COLORS[p.site] || '#fff',
                    }}
                    title={`Site ${p.site} · Series ${p.series_id} · Round ${p.round} · vs ${p.opponent}`}
                  />
                ))}
              </div>
            </>
          )}

          {report && (
            <>
              <p><b>Evidence</b> ({report.plants_supporting} plants on site {row.top_site}):</p>
              <div className="evidence">
                {report.evidence.map((e, i) => (
                  <div key={i}>
                    Series {e.series_id} · Round {e.round} · vs {e.opponent}
                  </div>
                ))}
              </div>
            </>
          )}
        </div>
      )}
    </div>
  )
}

function PlayerCard({ p, league }: { p: OpPlayer; league: number }) {
  const [open, setOpen] = useState(false)
  const barMax = Math.max(30, p.operator_share_percent, league)
  return (
    <div className={`card ${p.specialist ? 'strong' : ''}`} onClick={() => setOpen(!open)}>
      <div className="card-head">
        <span className="map-name">{p.player}</span>
        <span className={`badge ${p.specialist ? 'strong' : 'none'}`}>
          {p.specialist ? 'OPERATOR SPECIALIST' : 'NO OPERATOR PATTERN'}
        </span>
      </div>

      <div className="big">
        <b>{p.operator_kills}</b>
        Operator kills ({p.operator_share_percent}% of {p.kills})
      </div>

      <div className="bar">
        <div className="fill" style={{ width: `${(p.operator_share_percent / barMax) * 100}%` }} />
        <div className="league" style={{ left: `${(league / barMax) * 100}%` }} />
      </div>
      <div className="legend">White line = league average ({league}%)</div>

      <div className="meta">
        <span className="chip">{p.matches} matches</span>
        <span className="chip">Operator in {p.matches_with_operator} matches</span>
        <span className="chip">p {p.p_value < 0.0001 ? '< 0.0001' : '= ' + p.p_value}</span>
      </div>

      {open && (
        <div className="detail" onClick={(e) => e.stopPropagation()}>
          {p.top_maps.length > 0 ? (
            <>
              <p><b>Best Operator maps:</b></p>
              <div className="evidence" style={{ marginBottom: 10 }}>
                {p.top_maps.map((m) => (
                  <div key={m.map} style={{ textTransform: 'capitalize' }}>
                    {m.map}: {m.operator_kills} of {m.kills_on_map} kills
                  </div>
                ))}
              </div>
              <p><b>Evidence</b> (Operator kills per match):</p>
              <div className="evidence">
                {p.evidence.map((e, i) => (
                  <div key={i}>
                    Series {e.series_id} · vs {e.opponent || 'n/a'} · {e.operator_kills}{' '}
                    {e.operator_kills === 1 ? 'kill' : 'kills'}
                  </div>
                ))}
              </div>
            </>
          ) : (
            <p>No Operator kills recorded for this player.</p>
          )}
        </div>
      )}
    </div>
  )
}

function CompareMap({ m, a, b }: { m: CmpMap; a: string; b: string }) {
  const lowA = m.team_a.plants < 15 || m.team_a.matches < 3
  const lowB = m.team_b.plants < 15 || m.team_b.matches < 3
  return (
    <div className="cmpmap">
      <div className="cmphead">
        <span className="map-name">{m.map}</span>
        <div className="meta">
          <span className={`chip ${m.team_a.confidence}`}>{a}: {m.team_a.confidence}</span>
          <span className={`chip ${m.team_b.confidence}`}>{b}: {m.team_b.confidence}</span>
        </div>
      </div>

      <div className="cmpteams">
        <span><i style={{ background: COLOR_A }} />{a} ({m.team_a.plants} plants, {m.team_a.matches} matches)</span>
        <span><i style={{ background: COLOR_B }} />{b} ({m.team_b.plants} plants, {m.team_b.matches} matches)</span>
        <span>White line = league average</span>
      </div>

      {m.sites.map((s) => (
        <div className="siterow" key={s.site}>
          <div className="sitelabel">Site {s.site}</div>
          <div className="brow">
            <span className="nm">{a}</span>
            <div className="track">
              <div className="f" style={{ width: `${s.team_a_percent}%`, background: COLOR_A }} />
              <div className="lg" style={{ left: `${s.league_percent}%` }} />
            </div>
            <span className="pc">{s.team_a_percent}%</span>
          </div>
          <div className="brow">
            <span className="nm">{b}</span>
            <div className="track">
              <div className="f" style={{ width: `${s.team_b_percent}%`, background: COLOR_B }} />
              <div className="lg" style={{ left: `${s.league_percent}%` }} />
            </div>
            <span className="pc">{s.team_b_percent}%</span>
          </div>
        </div>
      ))}

      <div className="cmpnotes">
        {m.notes.map((n, i) => (
          <div key={i}>{n}</div>
        ))}
      </div>

      {(lowA || lowB) && (
        <div className="lowwarn">
          Small sample: {lowA ? a : ''}
          {lowA && lowB ? ' and ' : ''}
          {lowB ? b : ''} has under 15 plants or under 3 matches on this map, so treat the bars as a
          rough guide only.
        </div>
      )}
    </div>
  )
}

export default function App() {
  const [teams, setTeams] = useState<TeamRow[]>([])
  const [team, setTeam] = useState('')
  const [tab, setTab] = useState<'sites' | 'operators' | 'compare' | 'ask'>('sites')
  const [data, setData] = useState<Overview | null>(null)
  const [ops, setOps] = useState<OpData | null>(null)
  const [error, setError] = useState('')

  const [cmpA, setCmpA] = useState('')
  const [cmpB, setCmpB] = useState('')
  const [cmp, setCmp] = useState<CmpData | null>(null)
  const [cmpErr, setCmpErr] = useState('')

  useEffect(() => {
    fetch(`${API}/api/teams?min_plants=50`)
      .then((r) => r.json())
      .then((t: TeamRow[]) => {
        setTeams(t)
        if (t.length) setTeam(t[0].team)
        const a = t.find((x) => x.team === 'Cloud9') ? 'Cloud9' : t[0]?.team || ''
        const b = t.find((x) => x.team !== a)?.team || ''
        setCmpA(a)
        setCmpB(b)
      })
      .catch(() => setError('Backend se connect nahi ho paya. Kya uvicorn chal raha hai?'))
  }, [])

  useEffect(() => {
    if (!team) return
    setData(null)
    setOps(null)
    fetch(`${API}/api/overview?team=${encodeURIComponent(team)}`)
      .then((r) => r.json())
      .then(setData)
      .catch(() => setError('Overview load nahi hua.'))
    fetch(`${API}/api/operators?team=${encodeURIComponent(team)}`)
      .then((r) => r.json())
      .then(setOps)
      .catch(() => setOps(null))
  }, [team])

  useEffect(() => {
    if (tab !== 'compare' || !cmpA || !cmpB) return
    setCmp(null)
    setCmpErr('')
    if (cmpA === cmpB) {
      setCmpErr('Do alag teams chuno.')
      return
    }
    fetch(`${API}/api/compare?team_a=${encodeURIComponent(cmpA)}&team_b=${encodeURIComponent(cmpB)}`)
      .then(async (r) => {
        const j = await r.json()
        if (!r.ok) throw new Error(j.detail || 'Comparison load nahi hua.')
        return j as CmpData
      })
      .then(setCmp)
      .catch((e: Error) => setCmpErr(e.message))
  }, [tab, cmpA, cmpB])

  const strongCount = data ? data.maps.filter((m) => m.strong_tendency).length : 0
  const specialists = ops ? ops.players.filter((p) => p.specialist).length : 0

  return (
    <div className="app">
      <style>{css}</style>
      <div className="topbar">
        <div>
          <div className="brand">CLUTCH<span>IQ</span></div>
          <div className="tag">Evidence-backed VALORANT scouting</div>
        </div>
        {(tab === 'sites' || tab === 'operators') && (
          <select value={team} onChange={(e) => setTeam(e.target.value)}>
            {teams.map((t) => (
              <option key={t.team} value={t.team}>
                {t.team} ({t.matches} matches)
              </option>
            ))}
          </select>
        )}
      </div>

      <div className="tabs">
        <button className={`tab ${tab === 'sites' ? 'active' : ''}`} onClick={() => setTab('sites')}>
          Site tendencies
        </button>
        <button className={`tab ${tab === 'operators' ? 'active' : ''}`} onClick={() => setTab('operators')}>
          Operator profiler
        </button>
        <button className={`tab ${tab === 'compare' ? 'active' : ''}`} onClick={() => setTab('compare')}>
          Team comparison
        </button>
        <button className={`tab ${tab === 'ask' ? 'active' : ''}`} onClick={() => setTab('ask')}>
          Coach assistant
        </button>
      </div>

      {error && <div className="msg err">{error}</div>}

      {tab === 'sites' && (
        <>
          {!data && !error && <div className="msg">Loading...</div>}
          {data && (
            <>
              <div className="summary">
                <div className="stat"><b>{data.total_matches}</b><small>Matches analysed</small></div>
                <div className="stat"><b>{data.total_plants}</b><small>Bomb plants</small></div>
                <div className="stat"><b>{data.maps.length}</b><small>Maps covered</small></div>
                <div className="stat"><b>{strongCount}</b><small>Strong tendencies</small></div>
              </div>

              <div className="grid">
                {data.maps.map((m) => (
                  <MapCard key={team + m.map} team={team} row={m} />
                ))}
              </div>

              <div className="note">
                Based on GRID match data (VCT Americas 2025 and Masters Toronto). Insights cover rounds
                where a plant happened, so they show where a team plants, not every attack attempt.
                "Strong tendency" means the team differs from the league average beyond chance
                (binomial test, p &lt; 0.05, at least 3 matches). Map images from valorant-api.com.
              </div>
            </>
          )}
        </>
      )}

      {tab === 'operators' && (
        <>
          {!ops && !error && <div className="msg">Loading...</div>}
          {ops && (
            <>
              <div className="summary">
                <div className="stat"><b>{ops.players.length}</b><small>Players profiled</small></div>
                <div className="stat"><b>{specialists}</b><small>Operator specialists</small></div>
                <div className="stat"><b>{ops.league_operator_share_percent}%</b><small>League Operator kill share</small></div>
              </div>

              <div className="grid">
                {ops.players.map((p) => (
                  <PlayerCard key={team + p.player} p={p} league={ops.league_operator_share_percent} />
                ))}
              </div>

              <div className="note">
                Share of a player's kills made with the Operator, compared with the league average.
                These are kills, not purchases, so it shows who gets results with the Operator rather
                than who buys it. "Operator specialist" needs at least 15 Operator kills in at least 3
                matches, and a share above the league average beyond chance (binomial test, p &lt; 0.05).
              </div>
            </>
          )}
        </>
      )}

      {tab === 'compare' && (
        <>
          <div className="pickers">
            <select value={cmpA} onChange={(e) => setCmpA(e.target.value)}>
              {teams.map((t) => (
                <option key={t.team} value={t.team}>{t.team}</option>
              ))}
            </select>
            <span>vs</span>
            <select value={cmpB} onChange={(e) => setCmpB(e.target.value)}>
              {teams.map((t) => (
                <option key={t.team} value={t.team}>{t.team}</option>
              ))}
            </select>
          </div>

          {cmpErr && <div className="msg err">{cmpErr}</div>}
          {!cmp && !cmpErr && <div className="msg">Loading...</div>}
          {cmp && (
            <>
              {cmp.maps.map((m) => (
                <CompareMap key={m.map} m={m} a={cmp.team_a} b={cmp.team_b} />
              ))}
              <div className="note">
                Bars show how often each team plants on each site, compared with the league average
                (white line). Notes use the same statistical test as the site tendencies tab, so a
                small sample never produces a confident recommendation. Only maps both teams have
                played are shown, and the data covers rounds where a plant happened.
              </div>
            </>
          )}
        </>
      )}

      {tab === 'ask' && <Assistant />}
    </div>
  )
}
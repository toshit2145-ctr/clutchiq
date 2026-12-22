import { useState } from 'react'

const API = 'http://127.0.0.1:8000'

type Answer = { answer: string; evidence: string[] }
type Msg = { q: string; a?: Answer; err?: string }

const EXAMPLES = {
  en: [
    'Where does G2 Esports plant on Haven?',
    'Who is the Operator player for MIBR?',
    'Compare Cloud9 vs G2 on Haven',
    'What are the strong tendencies of Sentinels?',
  ],
  hi: [
    'G2 Haven pe kahan plant karta hai?',
    'MIBR ka Operator player kaun hai?',
    'Cloud9 vs G2 Haven pe compare karo',
    'Sentinels ki strong tendencies kya hain?',
  ],
}

const css = `
.ask { max-width: 760px; }
.asktop { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; }
.langs { display: flex; gap: 6px; }
.lang { background: #141a26; color: #8b94a7; border: 1px solid #222b3d; border-radius: 8px; padding: 7px 14px; font-size: 13px; font-weight: 600; cursor: pointer; }
.lang.on { background: #22d3ee; border-color: #22d3ee; color: #0b0f17; }
.chips { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; }
.sugg { background: #0b0f17; color: #aeb7c8; border: 1px solid #2a3347; border-radius: 20px; padding: 6px 12px; font-size: 12px; cursor: pointer; }
.sugg:hover { border-color: #ff4655; color: #fff; }
.askrow { display: flex; gap: 8px; margin-bottom: 18px; }
.askrow input { flex: 1; background: #141a26; color: #e6e9ef; border: 1px solid #2a3347; border-radius: 8px; padding: 11px 14px; font-size: 14px; }
.askrow button { background: #ff4655; color: #fff; border: 0; border-radius: 8px; padding: 0 20px; font-weight: 700; cursor: pointer; }
.askrow button:disabled { opacity: .5; cursor: default; }
.bubbleq { background: #222b3d; border-radius: 12px; padding: 10px 14px; margin: 14px 0 8px auto; max-width: 85%; width: fit-content; font-size: 14px; }
.bubblea { background: #141a26; border: 1px solid #222b3d; border-radius: 12px; padding: 14px; font-size: 14px; line-height: 1.55; }
.bubblea details { margin-top: 10px; font-size: 12px; color: #aeb7c8; }
.bubblea summary { cursor: pointer; color: #22d3ee; }
.bubblea .evl { max-height: 160px; overflow-y: auto; background: #0b0f17; border-radius: 8px; padding: 8px; margin-top: 6px; }
.bubblea .evl div { padding: 2px 0; }
.asknote { margin-top: 22px; color: #8b94a7; font-size: 12px; line-height: 1.5; }
`

export default function Assistant() {
  const [lang, setLang] = useState<'en' | 'hi'>('en')
  const [text, setText] = useState('')
  const [msgs, setMsgs] = useState<Msg[]>([])
  const [busy, setBusy] = useState(false)

  const ask = (q: string) => {
    const question = q.trim()
    if (!question || busy) return
    setBusy(true)
    setText('')
    fetch(`${API}/api/ask?question=${encodeURIComponent(question)}&lang=${lang}`)
      .then((r) => r.json())
      .then((a: Answer) => setMsgs((m) => [...m, { q: question, a }]))
      .catch(() =>
        setMsgs((m) => [...m, { q: question, err: 'Could not reach the backend. Is uvicorn running?' }]),
      )
      .finally(() => setBusy(false))
  }

  return (
    <div className="ask">
      <style>{css}</style>

      <div className="asktop">
        <b>Ask the coach assistant</b>
        <div className="langs">
          <button className={`lang ${lang === 'en' ? 'on' : ''}`} onClick={() => setLang('en')}>
            English
          </button>
          <button className={`lang ${lang === 'hi' ? 'on' : ''}`} onClick={() => setLang('hi')}>
            Hinglish
          </button>
        </div>
      </div>

      <div className="chips">
        {EXAMPLES[lang].map((s) => (
          <button key={s} className="sugg" onClick={() => ask(s)}>
            {s}
          </button>
        ))}
      </div>

      <div className="askrow">
        <input
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') ask(text)
          }}
          placeholder={lang === 'en' ? 'Ask about a team, map or player...' : 'Team, map ya player ke baare mein pucho...'}
        />
        <button disabled={busy} onClick={() => ask(text)}>
          {busy ? '...' : lang === 'en' ? 'Ask' : 'Pucho'}
        </button>
      </div>

      {msgs.map((m, i) => (
        <div key={i}>
          <div className="bubbleq">{m.q}</div>
          <div className="bubblea">
            {m.err && <span style={{ color: '#f87171' }}>{m.err}</span>}
            {m.a && (
              <>
                {m.a.answer}
                {m.a.evidence.length > 0 && (
                  <details>
                    <summary>{lang === 'en' ? 'Show evidence' : 'Evidence dekho'} ({m.a.evidence.length})</summary>
                    <div className="evl">
                      {m.a.evidence.map((e, j) => (
                        <div key={j}>{e}</div>
                      ))}
                    </div>
                  </details>
                )}
              </>
            )}
          </div>
        </div>
      ))}

      <div className="asknote">
        Answers are built from ClutchIQ's calculated numbers (site shares, Operator kills, league averages
        and statistical tests), not from a language model, so nothing is made up. The language button
        applies to the next question you ask.
      </div>
    </div>
  )
}
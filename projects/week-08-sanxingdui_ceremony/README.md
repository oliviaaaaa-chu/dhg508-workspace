# Week 8 · A Historical Simulation — the night the bronzes were buried

Coursework: `508-coursework/week-08/instructions.md` (prepare by Wed 28 Oct 2026)

## Situation (the two-sentence version required by the brief)

You are a young apprentice priest at the sacrificial ceremony of Pit 2 at
Sanxingdui, late Shang period, on the night the temple's old bronzes —
including the 2.62 m Bronze Standing Figure of your Week 7 work — are
broken, burned, and given to the pit. The Great Diviner (大巫) leads the
rite; you fetch, carry, and can ask him anything, and he answers as best
he sees. The simulation ends when the pit is full, and you understand why
the figure in the museum is in pieces.

## The historical lesson

The Pit 2 objects were **deliberately broken and burned before burial**
(Bagley 1988). No writing survives from ancient Shu; everything known is
read from broken things. The lesson: an archaeological find is the
leftover of a rite, not a snapshot of daily life.

## Why not a film?

- A film shows the accepted reconstruction once. Here the world *enforces*
  the evidence: try to place an unbroken bronze in the pit and the rite
  refuses. You learn the rule by failing at it — you cannot fail at a film.
- The museum figure's broken waist becomes *your* act, not footage.
- The priest is agentic: you can ask him what the figure held, what the
  rite is for — and his answers are one honest reading of the evidence,
  not a script's single answer.

## Architecture — the four pieces from earlier weeks

| Piece | Source this term | Where here |
| --- | --- | --- |
| agent | Weeks 3–5 skill + agent | `code/simulation/character.py` (card, marked) |
| tool calls (model, instructions, tools, loop) | Week 4 | `server.py` action loop |
| knowledge base | Weeks 3–4 databases | `sources/` + `research/notes/sources-and-status.md` |
| real API call | Week 5 app (DeepSeek) | `server.py` `call_deepseek()` |

The model proposes one action as JSON; **the server's world rules decide**
what happens (positions, weights, break→burn→place). The model cannot
claim an outcome; it is told the result.

## Index

| Path | Contents |
| --- | --- |
| `research/design/design_doc.md` | full design: scene, rules, agent protocol |
| `research/notes/sources-and-status.md` | sources + evidenced/inferred/invented table |
| `research/journal/2026-10-27.md` | journal: prompts, runs, costs, difficulties |
| `code/sanxingdui_simulation.py` | **everything in one file**: character card, world state and rules, DeepSeek loop, cost log, and the web page embedded |
| `artifacts/api-log.jsonl` | every API call: tokens, latency, cost (git-ignored) |

## Deliverables checklist

- [ ] Situation chosen, 2–3 sentences (above)
- [ ] Sources with provenance + status table (evidenced / inferred / invented)
- [ ] One agentic person with goals + memory; perception-only input; JSON actions
- [ ] World decides outcomes; log every call and cost
- [ ] Simulation runs (link or screen recording)
- [ ] "Why not a film?" answer
- [ ] What each tool did / what the AI did / what I checked
- [ ] At least one real difficulty, with example
- [ ] `questions.md` kept up to date

## Run

In a new terminal (so `DEEPSEEK_API_KEY` is set):

```sh
py code/sanxingdui_simulation.py    # then open http://localhost:8000
```

(If `py` is not found, try `python`.)

The Week 7 object used here: `../week-07-sanxingdui_figure/` — its fact-check
(`research/notes/fact-check.md`) is the source of the Pit 2 material.

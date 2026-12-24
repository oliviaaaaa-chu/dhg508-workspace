# Week 8 · A Historical Simulation — the emperor will not study

Coursework: `508-coursework/week-08/instructions.md` (prepare by Wed 28 Oct 2026)
Companion case to `../week-08-sanxingdui_ceremony/` — same brief, same
architecture, different century.

## Situation (the two-sentence version required by the brief)

You are Reginald Johnston, and this morning at Yuqing Palace (毓庆宫) you
will try to teach the sixteen-year-old Puyi his English — inside the
Forbidden City, where you are the only person with no power at all. The
emperor may refuse you, change the subject, summon a eunuch, or end the
lesson, and no one, least of all you, can stop him.

## The historical lesson

After the 1912 abdication the monarchy survived *inside the walls*: the
court kept the emperor, the eunuchs, and the rules of deference, and the
tutor — the one man whose job was to change him — could command nothing.
The lesson is authority without power, and power without responsibility.

## Why not a film?

A film fixes what the boy does. Here he may refuse you, and the world
enforces his refusal (no one can make the Son of Heaven study); you must
find what actually reaches him — curiosity, dignity, boredom — by trying.
And neither of you knows what comes after 1924; the simulation keeps it
that way.

## Architecture — same four pieces as the Sanxingdui case

| Piece | Source this term | Where here |
| --- | --- | --- |
| agent | Weeks 3–5 skill + agent | the Puyi card inside `code/puyi_johnston_simulation.py` |
| tool calls (model, instructions, tools, loop) | Week 4 | the action loop in the same file |
| knowledge base | Weeks 3–4 + Week 2 notes | `sources-and-status.md`, fed by `../../week-02-johnston_puyi_tutor/` |
| real API call | Week 5 app (DeepSeek) | `call_deepseek()` in the same file |

One **agentic** character: Puyi. One **scripted** prop: the eunuch, who
obey only the emperor — scripted on purpose, because the contrast between
mechanical obedience and the boy's own will is the lesson.

## Index

| Path | Contents |
| --- | --- |
| `research/design/design_doc.md` | full design: scene, rules, agent protocol |
| `research/notes/sources-and-status.md` | sources + evidenced/inferred/invented table |
| `research/journal/2026-10-27.md` | journal: decisions, runs, costs, difficulties |
| `code/puyi_johnston_simulation.py` | **everything in one file**: card, world, rules, DeepSeek loop, cost log, embedded page |

## Deliverables checklist

- [x] Situation chosen, 2–3 sentences (above)
- [ ] Sources with provenance + status table (evidenced / inferred / invented)
- [ ] One agentic person with goals + memory; perception-only input; JSON actions
- [ ] World decides outcomes; log every call and cost
- [ ] Simulation runs (link or screen recording)
- [ ] "Why not a film?" answer
- [ ] What each tool did / what the AI did / what I checked
- [ ] At least one real difficulty, with example
- [ ] `questions.md` kept up to date

## Run

In a new terminal (so `DEEPSEEK_API_KEY` is set), from this folder:

```sh
py code/puyi_johnston_simulation.py    # then open http://localhost:8000
```

(If `py` is not found, try `python`.)

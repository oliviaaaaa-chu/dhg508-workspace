# Design doc — the night the bronzes were buried

Drafted 27 Oct 2026. Companion to `../notes/sources-and-status.md`, where
every part carries its evidentiary status.

## 1. Scene

Night. The temple ground of a city on the Duck River (鸭子河). Three named
places:

- **祭坛 the altar** — the Bronze Standing Figure stands here (whole, for
  now), with the tusks, a pile of bronze vessels, and a jade zhang.
- **火 the fire** — a bed of embers where offerings are burned.
- **坑 the pit** — the open sacrificial pit, waiting to be filled.

Two people besides the visitor: the **Great Diviner (大巫)**, who leads the
rite, and the **visitor**, a young apprentice priest (the player). The
figure is not a person; it is the thing the whole night is about.

## 2. Who does what

### The visitor (the player) can, each turn, one action:

- **say** anything (a text box);
- **look at** one of: the figure, the tusk, the bronzes, the jade, the
  fire, the pit, the Diviner;
- **walk to** one of the three places;
- **do** one of: `carry`, `break`, `burn`, `place` on an object in hand.

### The world's rules (the server decides; the model cannot claim otherwise)

| # | Rule | Status | Because |
| --- | --- | --- | --- |
| W1 | To be placed in the pit, an object must be **broken, then burned**. | evidenced | Bagley 1988: contents deliberately broken and burned before ritual burial |
| W2 | The fire only receives objects; objects burn only at the fire. | invented | nothing in the sources about procedure; needed so the game is a game |
| W3 | The tusk, bronzes, and jade can be carried by one person. | inferred | tusk ~60+ in Pit 2, handled somehow; weight unknown |
| W4 | The Standing Figure (~180 kg) needs **two people**; the visitor must ask the Diviner, and he must agree to help. | inferred | weight ~180 kg (人民网; 四川省文物局) — no one carries it alone; his agreeing is the agent's own judgement, not scripted |
| W5 | The figure, if placed, is found in 1986 snapped at the waist, head deformed. | evidenced | 人民网 2021; excavation report — the breaking moment itself is inferred (below) |
| W6 | When all four objects are placed, the rite is complete. | invented | the shape of the evening, so the simulation ends |

The refusal messages carry their tags, so the player sees, in play, which
rules are evidence and which are the designer's scaffolding.

### The Great Diviner (agentic)

- **Goals**: see the rite done correctly; keep the meaning of the objects
  alive; the apprentice's safety and learning.
- **Memory**: his card (who he is, what each object is, what must happen)
  + the last 8 events of the evening.
- **Perception**: only his current place — who is near, what was just
  said, the objects there and their state (whole / broken / burned /
  placed). He does not see the fire from the altar.
- **Protocol**: he receives his card + perception + the list of actions he
  may propose, and answers with **one JSON action**:

```json
{"say": "…optional words…", "action":
  {"walk_to": "altar|fire|pit"} |
  {"look_at": "…"} |
  {"do": {"verb": "carry|help_carry|break|burn|place", "object": "…"}}}
```

- He may say nothing (empty `say`). He judges for himself whether to help
  carry the figure; nothing scripts him to answer the player.
- **Kept out of his mouth**: dynasty names, dates, "Sanxingdui",
  "museum", any knowledge of excavation or the future. If the player
  speaks of these, he does not understand them. (Enforced by prompt, not
  by code — recorded as a limitation.)

### What is deliberately *not* simulated

The breaking of the figure on screen. The narration stops at the sound.
Marked as a choice, not an omission: the fragmentary record is the point.

## 3. Honesty conventions

- The Diviner answers in the language the player writes in. He would
  really have spoken a language no one can reconstruct — the sim says so.
- Every refusal, and every piece of narration that states a fact about
  the world, carries a badge: **evidenced / inferred / invented**,
  pointing at `sources-and-status.md`.
- Nothing the Diviner says is evidence. He is a reading of the sources,
  played by a language model.

## 4. API economics

- Model: `deepseek-chat`, temperature 0.7, max_tokens 300, one call per
  player turn, full history trimmed to the last 8 events.
- Every call logged to `artifacts/api-log.jsonl`: timestamp, tokens,
  latency, estimated cost (rates in `server.py`, to be checked against
  current DeepSeek pricing before class).
- Target: a whole ten-minute play costs a few cents (instructions say
  this is achievable if only what changed is sent).

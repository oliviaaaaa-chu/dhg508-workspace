# Design doc — the emperor will not study

Drafted 27 Oct 2026. Companion to `../notes/sources-and-status.md`, where
every part carries its evidentiary status.

## 1. Scene

Morning, spring 1922. Yuqing Palace (毓庆宫), inside the Forbidden City.
Three named places:

- **毓庆宫 the study** — the desk, the picture book, the boy emperor at
  his books, an eunuch at the door.
- **the courtyard** — the thresholds and the empty morning.
- **the gate** — the way out; beyond it is the Republic, which neither
  of you can see from here.

Three people: **Puyi** (agentic), **the eunuch** (scripted prop), and
**the visitor** — Reginald Johnston, the tutor (the player).

## 2. Who does what

### The visitor (the player) can, each turn, one action:

- **say** anything (a text box);
- **look at** one of: the emperor, the eunuch, the picture book, the
  courtyard, the gate;
- **walk to** one of the three places;
- **do** one of: `show_picture` (the book must be to hand),
  `give_task` (set an exercise), `end_lesson`.

### The world's rules (the server decides; the model cannot claim otherwise)

| # | Rule | Status | Because |
| --- | --- | --- | --- |
| W1 | No one can make the emperor study. A `give_task` is *set*; whether the emperor does it is the emperor's next action. | evidenced | Articles of Favorable Treatment (title and court retained, 1912); Johnston, *Twilight in the Forbidden City*, on his own lack of authority over the pupil |
| W2 | The emperor may end the lesson by leaving; no one stops him. | evidenced | his autonomy inside the walls — autobiography, *From Emperor to Citizen* |
| W3 | Eunuchs obey only the emperor. | evidenced | court practice; autobiography |
| W4 | The older tutors distrust novel teaching. | inferred | *Twilight* records the court's suspicion of new methods |
| W5 | The emperor has a bicycle and a telephone, and is curious about the world outside the walls. | evidenced | autobiography (bicycle: thresholds sawed off; telephone: installed 1922, he rang Hu Shi) |
| W6 | Neither knows anything after this morning. | rule | the brief: keep out of the agent's mouth the history he could not have known |

The refusal messages carry their tags, so the player sees, in play,
which rules are evidence and which are the designer's scaffolding.

### Puyi (agentic)

- **Goals**: escape what bores him; ask about the outside world; test
  his authority over the tutor; be, for one hour, a boy who is also the
  Son of Heaven.
- **Memory**: his card (who he is, what he has, what the walls mean) +
  the last 8 events of the morning.
- **Perception**: only his current place — who is near, what was just
  said, what he can see.
- **Protocol**: one JSON action per turn:

```json
{"say": "…optional words…", "action":
  null  (to only speak / stay silent) |
  {"walk_to": "study" | "courtyard" | "gate"} |
  {"look_at": "…"} |
  {"do": {"verb": "call_eunuch" | "leave"}}}
```

- He may say nothing. Nothing scripts him to obey the tutor.
- **Kept out of his mouth**: the expulsion of 1924, Manchukuo, his later
  life, museums, memoirs, and the word "film". If the tutor speaks of
  such things, he does not understand them (enforced by prompt only —
  recorded as a limitation in `questions.md`).

### The eunuch (scripted, on purpose)

Stands at the door; when the emperor calls, he comes. Nothing else.
Reason: he is the court's machinery, and the contrast — the eunuch's
mechanical obedience against the boy's own will — is the historical
lesson in miniature.

## 3. Honesty conventions

- Puyi answers in the language the tutor writes in. His real English in
  1922 was a beginner's; the convention is stated openly in the page.
- Every refusal, and every piece of narration that states a fact about
  the world, carries a badge: **evidenced / inferred / invented**,
  pointing at `sources-and-status.md`.
- Nothing Puyi says is evidence. He is a reading of the sources, played
  by a language model.

## 4. API economics

Identical to the Sanxingdui case: `deepseek-chat`, temperature 0.7,
max_tokens 300, one call per player turn, last 8 events, every call
logged with tokens, latency, cost, prompt and reply to
`artifacts/api-log.jsonl` (git-ignored). Rates in the file are from
memory and must be checked before class.

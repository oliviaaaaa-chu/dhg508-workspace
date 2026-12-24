# Week 8 code

- `puyi_johnston_simulation.py` — **everything in one file**: Puyi's card
  (all the model may know), the world (Yuqing Palace: study / courtyard /
  gate; the picture book; the eunuch as scripted prop), the rules (no one
  can make the emperor study; the emperor may end the lesson; eunuchs
  obey only him), the DeepSeek call (JSON mode, temperature 0.7), and the
  cost log (`artifacts/api-log.jsonl`).

Run from this folder's project root:

```sh
py code/puyi_johnston_simulation.py    # then open http://localhost:8000
```

No packages to install; Python 3 stdlib only. `DEEPSEEK_API_KEY` must be
set in the environment.

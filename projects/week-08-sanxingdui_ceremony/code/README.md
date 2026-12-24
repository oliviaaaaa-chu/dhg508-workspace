# Week 8 code

- `simulation/character.py` — the Great Diviner's card (all the model may
  know), with evidentiary marks per line.
- `simulation/server.py` — the world: places, objects, rules
  (broken → burned → placed), the shared `act()` executor for player and
  priest, the DeepSeek call (JSON mode, temperature 0.7), and the cost log
  (`artifacts/api-log.jsonl`).
- `simulation/static/index.html` — the page: text box, look/walk/act
  buttons, transcript with evidence badges.

Run from this folder's project root:

```sh
python code/simulation/server.py    # then open http://localhost:8000
```

No packages to install; Python 3 stdlib only. `DEEPSEEK_API_KEY` must be
set in the environment.

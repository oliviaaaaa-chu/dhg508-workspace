# Week 7 step 4 — mini-game: "What did the Standing Figure hold?"

A browser game built on the Tripo 3D model. You stand before the
青铜大立人像 and present five votive objects to his empty ring-hands —
ivory tusk, jade zhang, jade cong, gold sceptre, or empty gesture. Each
offering reveals what real scholarship says about it, with the scholars
and sources behind every position. After all five: the honest ending —
there is no consensus, and that IS the lesson.

## Run

    cd code/game
    python3 server.py          (or Blender's Python — see server.py docstring)

then open  http://localhost:8000/code/game/

Controls: drag to orbit, scroll to zoom, click an offering (or keys 1–5).
First load fetches three.js from jsdelivr and the model from
`/artifacts/tripo-figure.glb`, so run the server from this project.

## Files

- `index.html` — page, panels, styling
- `main.js` — Three.js scene: loads `artifacts/tripo-figure.glb`,
  normalizes to the real 2.62 m, five votive objects, reveal panels
- `server.py` — stdlib static server for the project root

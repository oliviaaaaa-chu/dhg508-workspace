# Tool / AI / self checklist (bring to class)

| Task | Tool | What the AI/tool did | What I (or sources) checked/did |
| --- | --- | --- | --- |
| Source search | Web search (AI-assisted) | Found museum page, news, scholarship | I picked authoritative ones; cross-checked facts across ≥2 sources |
| Fact-checking | Reading the sources | — | Verified heights, excavation story, hand theories; found the task premise was slightly wrong (figure is on the 2013 third batch prohibited list, not the 2002 first batch) |
| Reference photos | Wikimedia Commons | — | Downloaded 8 CC0/CC BY-SA/PD photos; recorded author+license for each (`research/references/links.md`); hit and worked around HTTP 429 rate limits |
| Prompt writing | AI assistant drafted from my sources | Drafted prompts A and B | I approved/edited; ran both in the same generator (Lingnan gateway) with no other changes |
| Image A | Lingnan gateway image generator | Produced research-based image | Compared against line drawing + photos; noted inventions (hand size, crown, ornament) |
| Image B | Lingnan gateway image generator | Produced generic image (words only) | Served as the no-research control; came out as a Han-style figurine |
| Comparison | AI assistant wrote `comparison.md` from the images | Organised the 3 answers | I supplied both images; verified every claim against the sources |
| 3D model v1 (Tripo) | Tripo (my free new-account credits) | Image-to-3D from my corrected input picture | First attempt used image-A but it had too many errors, so I regenerated the input picture and re-ran Tripo — input image to be archived in `sources/processed/` |
| 3D model v2 (Blender) | Blender 5.2 + AI-written script | Built stylized procedural model at true 2.62 m scale, exported GLB, rendered stills | I checked renders against source photos; fixed real bugs (API change, scaling, cone inversion, lighting) |
| Turntable (step 4) | Blender + Pillow (AI-scripted) | 72-frame turntable GIF of the Tripo model | — |

Costs: Tripo = free new-account credits (screenshot/receipt of balance kept by me); Lingnan gateway = course-provided; other tools = $0.

---
framework: react
theme: exhibit
title: "Motif Atlas — Comparative Mythology Explorer"
routerMode: hash
layout: cover
kicker: DHG508 Critical Digital History · Final Project
meta: 10-Minute Talk
duration: 10min
timer: stopwatch
---

# <small>Motif Atlas: 41 mythologies, one admitted interpretive scheme</small>
A searchable, comparable, mappable, and chattable corpus of 207 myth and scripture texts — built to show classification itself, not hide it.

::by::

CHU MAN · DHG508 · November 2026

---
kicker: 1 · Question & Corpus
---

# The question: what happens when a Euro-American classificatory scheme is applied to 41 traditions?

- **Corpus**: 207 texts · **41 traditions** (Greek, Norse, Māori, Yoruba, Han, Maya…) · **28 motif families** · **419 verbatim passages** — 28 researched batches, 158 myths + 49 religious texts
- **Sources**: public-domain editions (Project Gutenberg, Internet Sacred Texts Archive, Perseus…), recorded per text: archive, work, translator, URL, license
- **Not** just close reading: motif overlap across 41 traditions cannot be searched, compared or mapped by hand at this scale

::foot::

Corpus: `src/data/texts.json`, batches `data/raw/batch-01..28`, validated by `scripts/01_build_corpus.py`

<!--
001–002 min · 1 minute

State the corpus scale and the research per text (period, region, sensitivity
flags, source URL). Stress: every text carries a mandatory sensitivity field and
restricted traditions fail the build.
-->

---
kicker: 2 · Design, Part 1 — Search & Database
---

# Design part 1: Search and Database — live

<iframe src="http://localhost:5173" style="width: 100%; height: 90vh; border: 2px solid #111111; border-radius: 6px;" title="Motif Atlas — live app"></iframe>

::foot::

The embedded page is interactive — use its own sidebar to jump to Database/Compare during the talk

---
kicker: 3 · Scholarly Work 1 — Jokisch (2025)
---

# Essay 1: Jokisch (2025) — what happens when Thompson's index meets digital methods and Indigenous American narratives

**What it is:** A humanidades digitales study building a machine-readable classification from Thompson's Motif-Index for 1,969 South American Indigenous narratives — and finding the index breaks down. 

**Findings:** ~81% of cross-cultural pairings share only one exact motif; encoder bias; gender bias; "a bad classification" is treacherous (p. 31).

::foot::

Jokisch, J. (2025). "Towards a Machine-Readable Classification System based on Thompson's Motif-Index." *Publicaciones de la AAHD* 6, e069, pp. 1–35 (full text read)

---
kicker: 3b · My thoughts on Jokisch (2025)
---

# My thoughts on Jokisch (2025)

- **All motif indices share these ills** — not just Thompson's: simplicity, over-represented motifs (the less common ones get neglected), missing motifs, inconsistent standards, and classes that swing between **too broad and too narrow**
- What really got me: when cultures are close, deciding the motif is *easier* — across traditions, the hard part becomes **deciding the motif and its wording at all**
- The index treats motivation/theme as **immutable atomic units**, so it underestimates cross-cultural similarity — which means my website's **literal tag matching or word search will miss substantially equivalent plot points** unless I design against that
- Inspiration: classification could be split along **characters + requisites + deeds** instead of one flat tag — exposing more of the interpretive scheme

::foot::

My reading of Jokisch (2025), e069 — see also `research/references/bibliography.md`

---
kicker: 4 · The Atlas answers Jokisch
---

# The Atlas answers: coarse, visible — an admitted interpretive layer

- Borrow a Thompson/ATU code where one exists (e.g. `A1010 · Flood`) — **for searchability**
- Users always see the scheme ("why matched") — tagging is visible interpretation, not invisible authority
- **Open question in my own design**: splitting tags into characters / requisites / deeds axes — a next version

::foot::

Design response to Jokisch (2025): emic ontology proposed (pp. 31–32); ours is the operational compromise: visible, coarse, bilingual

---
kicker: 4b · The Map view, as built
---

# One screen of the Atlas: 207 myths pinned across 41 traditions
<img src="./img/map.png" style="width: 100%; max-height: 120vh; object-fit: contain; border: 2px solid #111111; border-radius: 6px;" />

::foot::

Live version (interactive filters): `npm run dev` → http://localhost:5173 · Map view

<!--
006 min · ~30 seconds

Point at the clustered pins (Mediterranean, South Asia) and the legend: 41
traditions, each with its own color. The subtitle's honesty line is bottom-right.
This picture bridges Jokisch's classification critique into the Map discussion
that follows.
-->

---
kicker: "5 · Design, Part 2 — Map · Crampton & Krygier 2005"
---

# Design part 2: the Map — where should a myth *actually* sit?

**What it is:** <small>The introduction to critical cartography by Crampton & Krygier — the line of scholarship that treats maps as political acts, not neutral data. **Findings:** "maps make reality as much as they represent it" (p. 15); the map is "fundamentally an instrument of power" (Lacoste, pp. 21–22); a place "was created by the act of mapping itself" (p. 23).</small>

**My thoughts after reading it:**

- The immediate design problem this raises for me: **where do I put the node?** Most myths have no exact happening-place. A random point of some country's territory? What if that territory has shifted or is disputed? What if **several peoples share the same myth** — whose map pin is it?
- So I have to think harder about **why a myth lands on a specific coordinate**: origin, basis of interpretation, and known controversy
- And a mythical location itself **changes over time** — migration, colonization, modern national borders — so belonging and origin need explicit consideration, not just a pin

::foot::

Crampton, J. W. & Krygier, J. (2005). "An Introduction to Critical Cartography." *ACME* 4(1), 11–33. doi:10.14288/acme.v4i1.723

<!--
006–007 min · 1–1.5 minutes

Work 2 of 3. Show Map view. The subtitle in the UI is the design's own admission
— power-knowledge declared, not hidden. Your three placement questions are the
bridge between the essay and the design decision.
-->

---
kicker: 6 · The Atlas answers the map question
---

# The Map answers: declared interpretive placement, with a rule to state

- Map subtitle already says it: pins for myth places are **interpretive claims, not data points**
- **Where my thinking goes next** (from the reading): an explicit placement note per text — the origin, basis for interpretation and controversy of every coordinate, shown in the UI — so the "why this pin" becomes visible like the "why matched" already is

::foot::

Design response continuing Crampton & Krygier (2005): the pin makes an argument, so the argument must be stateable

---
kicker: 5b · The Chat, as built
---

# One session: Odin, scholarly mode, and a cited corpus passage
<img src="./img/chat.png" style="width: 100%; max-height: 130vh; object-fit: contain; border: 2px solid #111111; border-radius: 6px;" />

::foot::

Fictionality banner (top) · confidence score · citation grounded in the project corpus with "Save to notebook"

<!--
006–007 min · ~30 seconds

Read the screen top-down: the fictionality banner is the declared frame; the
confidence badge is the honest uncertainty; the citation is the docent voice
doing exactly what Noh & Hong prescribe. This picture precedes the chat design
discussion that follows.
-->

<!--
006–007 min — same window.

Click into the iframe and switch to the Map view with the app's own sidebar
(the iframe is interactive). Show the map subtitle line and one myth pin.
Screenshot fallback: save to examples/starter/img/map.png, replace iframe with
<img src="./img/map.png" style="width:100%; max-height:52vh; object-fit:contain" />
-->

---
kicker: "6 · Design, Part 3 — Character Chat · Noh & Hong 2021"
---

# Design part 3: 131 fictional figures — and what the museum literature says about them

**What it is:** Noh & Hong (2021) built and tested three museum chatbots for Korea's National Museum — a QA kiosk, an embodied docent, and a re-enacted King Jinheung speaking in the historical dialect. 

**Findings:** the re-enacted king won on engagement and emotional connection but scored *lowest* on knowledge delivery; every answer needed curator validation; a detached "docent" voice must remain available (pp. 12–13).

::foot::

Noh, Y.-G. & Hong, J.-H. (2021). "Designing Reenacted Chatbots to Enhance Museum Experience." *Applied Sciences* 11(16), 7420. doi:10.3390/app11167420

<!--
007–008 min · 1 minute

Work 3 of 3, part A: what the essay is + findings. Click into the iframe and
pick a character (e.g., Sun Wukong) in the Chat view. Show the fictionality
banner in the conversation header FIRST — that is the design's declared frame.
-->

---
kicker: 6b · My thoughts on Noh & Hong (2021)
---

# My thoughts on Noh & Hong (2021)

- My chat needs **more precisely defined character profiles** with **tighter tone control** — and a way to **avoid duplicate conversations**
- **Aims-first**: decide what the chatbox is *for*, *then* write the profiles to serve those aims 
- The paper's split is my split, made honest: **scholarly mode = the docent** (corpus-only citations + confidence), **dramatic mode = the re-enacted King** — and my fictionality banner *declares* the frame the literature only warns about

::foot::

My reading of Noh & Hong (2021), pp. 1–15 — see also `research/references/bibliography.md`

<!--
008–009 min · 1 minute

Work 3 of 3, part B: speak the three thoughts first-person. Then demo
scholarly mode in the iframe: ask a question, show the corpus citations +
confidence score. Screenshot fallback: examples/starter/img/chat.png
-->

---
kicker: 7 · Technical stack
---

# Technical stack: what each choice can do, and what it cannot

| Layer | Choice | Capability | Limit (named honestly) |
|---|---|---|---|
| App | React 19 + Vite 6 + Tailwind 4 | SPA views, fast rebuilds | client bundle carries ~1 MB corpus JSON |
| Search | Fuse.js + TF-IDF | semantic-ish matching, zero setup | not true embeddings |
| Map / Network | Leaflet · d3-force | no-API-key maps; client-side graphs | symbolic coordinates are declared interpretive |
| Chat | DeepSeek API behind dev-only proxy | server-side key in `.env.local`, never in bundle; offline fallback | personas ≠ accuracy, we claim engagement & interpretation, never correctness |
| Data | Node + Python pipeline | validation, sensitivity flags, restricted-content blocking at build time | static artifacts; updates need a rebuild |

::foot::

Zheng et al. (2024) cited here as a limits source, not one of the three engaged works

<!--
009–010 min · ~1 minute

Honest capability/limit framing. The Zheng et al. finding is why the design never
claims the chat is authoritative — it cites only corpus passages and shows confidence.
-->

---
kicker: 8 · Contribution
---

# What the Motif Atlas contributes to these three conversations

1. **To Jokisch (2025)**: an operational, user-facing compromise — visible coarse bilingual motif layer — where he proposes (but does not build) emic ontologies
2. **To critical cartography (Crampton & Krygier 2005)**: the discipline's claim, applied to myth geography, stated in the map's own UI text
3. **To museum chatbot research (Noh & Hong 2021)**: their tested safeguard factors moved into a scaleable design: declared fictionality, corpus-only citations

::foot::

/questions and discussion

<!--
010 min · ~30 seconds

Close with the pipeline line — it is the single most quotable design stance.
Rehearse with /#/presenter/ timer. Target: 10:00.
-->

# Design Document · Motif Atlas — Comparative Mythology Explorer

> Current design for the DHG508 final project. Sections follow the course template
> (508-coursework/examples/research-documents/design-document.md). Revise as thinking develops.

## Idea and question

A single-page web app for searching, comparing, mapping and visualizing comparative
mythology texts, with a personal notebook and interpretive character chat.
**Current state (checked 2026-11-03): 207 texts · 41 traditions · 28 motifs ·
419 verbatim passages** built from 28 researched batches in `data/raw/` (158 myth +
49 religious), plus **131 bilingual (EN/zh) fictional chat figures across the same
41 traditions**. Sources: `src/data/texts.json` (~964 KB), `src/data/characters.json`.

Central tensions the design embodies (from the project README):

- **Bias of motif indexes**: Thompson's Motif-Index is Euro-American in origin;
  applying its codes to non-Western traditions is itself an interpretive act.
- **Symbolic geography**: map pins for myth places are interpretive claims, not data points.
- **Fictionality**: character chat (131 figures: Apollo, Odin, Sun Wukong, …) is
  labeled fictional in every conversation; scholarly mode cites only the project
  corpus and reports confidence.
- **Excluded material**: restricted traditions are blocked at data-validation time
  (`restricted: true` fails the build) — silence is enforced by the pipeline, not by memory.

## Design (part by part, for the 10-minute presentation)

| Part | What it lets someone do | Why those choices |
|---|---|---|
| Search | Keyword + semantic query; "why matched" explanations | Legibility of matching, per course transparency aims |
| Compare | Paste a passage → ranked similar texts, shared motifs, quotes | [reasoning to develop] |
| Database | Browse the full 207-text corpus by tradition/category/period | New view; the corpus itself is now a designed artifact worth showing |
| Map | Leaflet map with motif/keyword filters, region clustering | [reasoning to develop] |
| Network | Force-directed similarity graph (TF-IDF), threshold slider | [reasoning to develop] |
| Notebook | Saved texts/excerpts/map clips/network picks/chat citations, notes, JSON + Markdown export (localStorage) | [reasoning to develop] |
| Character Chat | 131 bilingual figures; scholarly (cites + confidence) vs dramatic modes; real LLM (DeepSeek) behind a dev-only proxy, offline fallback | Persona framing + fictionality banner + citations = the anti-deception design |

For each part, Week 9 requires: what it shows → historical/cultural implication →
scholarly works (3 total across the presentation) → contribution to the conversation.

## Evidence and scholarly conversation

Three scholarly works to engage across the whole presentation (not per part).

**Work 1 — READ: Jokisch (2025)**, "Towards a Machine-Readable Classification System
based on Thompson's Motif-Index: A Case Study on South American Indigenous
Narratives", *Publicaciones de la AAHD*, 6, e069, doi:10.24215/27187470e069 (full
text read). What it argues: Thompson's motifs are context-free atoms; in a
1,969-narrative South American corpus ~81% of cross-cultural pairings share only
one exact motif; the index carries encoder bias and documented gender bias
(quoting Lundell 1986: 151, p. 13); "Not many things in scholarship are as
treacherous as a bad classification" (p. 31); fix via emic RDF-style ontologies
(p. 31–32).
**Student's reading (2026-11-03):** all motif indices — not just Thompson's —
share limitations: simplicity, over-representation of certain motifs with neglect
of uncommon ones, missing motifs, inconsistent classification standards, and
classes that are too broad or too narrow. Close cultures make motif decisions
easier; across traditions the difficulty becomes *deciding the motif and its
wording at all*. Because motifs are treated as immutable atomic units, literal
tag matching (or simple word search) misses substantially equivalent plot
points. The **characters + requisites + deeds** split inspires a possible
multi-axis tagging design for the website.
**How the Atlas answers:** 28 coarse cross-tradition motif families
with bilingual EN/zh definitions — an admitted interpretive layer, not a claim to
emic fidelity; where a Thompson/ATU code exists it is kept for searchability while
the definition layer records what the code cannot say. Contribution: an operational
compromise Jokisch doesn't attempt — user-facing visibility of the tagging scheme
("why matched").

**Work 2 — READ: Crampton & Krygier (2005)**, "An Introduction to Critical
Cartography", *ACME* 4(1), 11–33, doi:10.14288/acme.v4i1.723 (full text read).
What it argues: "critical cartography assumes that maps make reality as much as
they represent it" (p. 15); the map is "fundamentally an instrument of power"
(quoting Lacoste 1973: 1, pp. 21–22); "These categories … shape knowledge even as
they enable it" (p. 13); a place "was created by the act of mapping itself"
(p. 23).
**Student's reading (2026-11-03):** the Map view must answer where to place a
myth's node — most myths have no exact happening location; territories shift or
are disputed; some myths are shared across peoples; and a mythical location may
change across time (migration, colonization, modern borders). So every pin needs
an articulable *why*: origin, basis of interpretation, and controversy — and
belonging/origin of a myth needs explicit consideration, not just a pin.
**How the Atlas answers:** the Map view's subtitle states that pins for
myth places are interpretive claims — the design declares its own
power-knowledge character instead of hiding it; placing Ogdoad seas or Yomi on a
map is a presented choice, not a survey result. (Student's placement questions
are open questions below — candidate design change: a placement-note field per
text citing the origin/basis/controversy of each coordinate.)

**Work 3 — READ: Noh & Hong (2021)**, "Designing Reenacted Chatbots to Enhance
Museum Experience", *Applied Sciences* 11(16), 7420, doi:10.3390/app11167420
(full text read). What it argues: persona re-enactment ("reincarnating a person
from the past", p. 2) raises visitor engagement and emotional connection, but
scores *lowest* on knowledge/learning where the docent "was more professional and
reliable" (p. 9); all persona content must be expert-validated (curator-checked,
p. 5); and single-perspective empathy is the core risk "in situations where
objectivity is suspect" a detached docent voice protects users (pp. 12–13).
**How the Atlas answers:** the same split, built into the UI — scholarly mode =
the docent (corpus-only citations + confidence), dramatic mode = the re-enacted
king — plus the fictionality banner as a *declared* frame rather than an
assumed one. Contribution beyond the paper: fictionality is stated rather than
tested in this literature.
**Student's reading (2026-11-03):** chat design needs (a) more precisely defined
character profiles with tighter tone control, (b) a way to avoid duplicate
conversations, and (c) an aims-first methodology: decide the chatbox's purpose
and audience *before* writing the 131 profiles. [Agent note: the scholarly mode's
citation + confidence discipline is one existing answer to repetition — grounded
answers cite distinct passages.]

**Tech-limits backup — READ: Zheng, Pei, Logeswaran, Lee & Jurgens (2024)**,
"When 'A Helpful Assistant' Is Not Really Helpful…", Findings of ACL: EMNLP 2024,
pp. 15126–15154, doi:10.18653/v1/2024.findings-emnlp.888. Persona framing gives no
significant accuracy gain over no persona (Abstract, p. 15126; conclusion, p. 15134,
scope-caveat §9). Used for technical stack honesty: personas buy engagement and
interpretation, not correctness — hence the Atlas never claims the chat is
authoritative.

Supported points to synthesize (presentation skeleton):
1. Tagging 41 traditions with a borrowed scheme is an interpretive act (Jokisch
   p. 6 encoder bias; pp. 27–28) → the Atlas shows rather than hides the scheme.
2. Myth maps are claims, not data (Crampton & Krygier pp. 15, 21–22, 23) → the
   Map view says so in its own UI.
3. Fictional personas serve engagement and interpretation only with declared
   fictionality, corpus-only citations, and an objective fallback (Noh & Hong
   pp. 2, 5, 9, 12–13; Zheng et al. 2024 for the accuracy limitation).

## Technical stack

| Technology | Role | Why chosen | Limits |
|---|---|---|---|
| React 19 + Vite 6 | SPA framework + build | fast dev, componentized views | [to explain in your own words] |
| Tailwind CSS 4 | styling | [reasoning] | [limits] |
| Leaflet | Map view | lightweight, no API key | [limits] |
| d3-force | Network view graph layout | client-side force simulation | [limits] |
| Fuse.js + TF-IDF (`src/lib/search.js`) | keyword + semantic-ish search | no dataset/server needed for small corpora | TF-IDF ≠ true embeddings; swaps possible via `scripts/03_embed.py` |
| DeepSeek API + Vite dev proxy (`/api/chat`, `vite.config.js`) | real character chat | key stays server-side in .env.local (never `VITE_`-prefixed); offline fallback replies if missing | dev-only middleware — production needs a serverless wrapper; PNG of risks: hallucination bounded by fictionality banner + citations + confidence |
| Zustand + localStorage | Notebook state/persistence | simple, offline | no cross-device sync |
| Node/Python data pipeline | `scripts/01_build_corpus.py` validates + merges 28 batches into `src/data/texts.json` | enforces required fields, sensitivity flags, restricted-content blocking at build time | texts.json now ~964 KB in the client bundle — load/perf to mention; `texts.json` + `characters.json` are static artifacts, updates require rebuild |

## Open questions and next steps

- Student reads the flagged passages personally (assignment step 4) and adds own journal thoughts.
- From the student's reading (2026-11-03), three new design questions:
  1. **Placement rules (Map)**: state an explicit rule per text for why a myth sits on a specific coordinate — origin, basis for interpretation, known controversy, and what happens when the myth is shared across peoples or the location shifted over time (migration/colonization/borders). Possible implementation: a placement-note field per text in `texts.json`, shown in the Map/TextDetail UI.
  2. **Multi-axis tagging (Search)**: could the motifs be split into characters / requisites / deeds axes (cf. the student's characters-requisites-deeds idea inspired by the tradition of tale analysis), exposing more of the interpretive scheme than one flat tag?
  3. **Chat aims-first (Chat)**: write down the chatbox's aims/purposes before refining the 131 profiles; tighten tone control per profile; reduce duplicate conversations (candidate: answer grounding in distinct corpus passages in scholarly mode).
- Fetch Noh & Hong (2021) PDF manually (MDPI 403 for automation) and read. — **Done 2026-11-03: fetched via mdpi-res and read; see journal round 2.**
- Which parts and order for the 10 minutes? Provisional: Search → Database (corpus-scale) → Map → Chat; Network/Notebook as quick beats.
- Will the presentation embed the live app via `<iframe>` from Reslides? Decide + test.
- Explain in own words: why Tailwind over CSS modules? why TF-IDF over embeddings for this corpus size?

[See the research journal](../journal/research_journal.md).

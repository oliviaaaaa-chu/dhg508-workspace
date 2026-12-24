# Sources and evidentiary status

Every part of the simulation, marked **evidenced** (from a source — which),
**inferred** (reasoned from sources — how), or **invented** (no source; why
it is still there). Built on the Week 7 fact-check:
`../../week-07-sanxingdui_figure/research/notes/fact-check.md` — that file
carries the full provenance; only the short citations are repeated here.

## Source list

| # | Source | Used for |
| --- | --- | --- |
| S1 | Bagley, "Shang Archaeology" / Sanxingdui pits, *Arts Asiatiques* (Persée), 1988 | pits burned and ritually buried after a sacrificial ceremony |
| S2 | china.org.cn, "Historical Wonders of Sanxingdui" | Pit 2 layering: ~60 tusks upper layer, bronzes incl. figure's upper part, lower part under bronze trees; objects deliberately broken and burned before burial |
| S3 | 人民网 2021; 四川省文物局/Sichuan provincial gov 2022 | figure found snapped at the waist, head deformed, restored 1987; weight ~180 kg, total 2.62 m |
| S4 | Sanxingdui Museum site (sxd.cn); Wikipedia (zh) | figure dimensions; museum; bare feet, anklets, square pedestal |
| S5 | 人民网 2021; sdut.edu.cn 2023; 孙华 interviews | what the hands held: ivory tusk / jade zhang / jade cong / gesture — no consensus |
| S6 | 四川省文物局 2022; museum director 雷雨 | tusk theory favoured: curvature matches the ring hands |
| S7 | 四川新闻 2021 | three layers of clothing, left-lapel, dragon patterns |
| S8 | zh.wikipedia, third batch prohibited-exhibition list (2013) | the figure as excavated object (for the closing line) |

## Status table — every part

| Part | Status | Note |
| --- | --- | --- |
| The place: a temple ground by a river | inferred | site beside the 鸭子河 (Yazi/Duck River) is established archaeology, but no source describes a temple building or its ground — scenery built from the find-spot |
| The three places (altar / fire / pit) | inferred | tusks, bronzes, and pit contents are evidenced (S2); "altar" and "fire" as named stations of one ceremony are my reconstruction |
| The visitor: a young apprentice priest | invented | no role by this name is attested; needed so the player has a reason to be there and hands to carry with |
| The Great Diviner (大巫) | inferred + invented | the identity of the figure (great shaman / Shu king) is debated (S5, museum site); no individual priest is attested; the character is a function made concrete so the agent has someone to be |
| The Diviner's goals and manner | invented | no source gives a personality; goals chosen to be consistent with the rite being done "correctly" |
| The Standing Figure: 2.62 m, ~180 kg, bare feet, anklets, square pedestal, dragon-robe clothing | evidenced | S3, S4, S7 |
| The figure holds an ivory tusk | evidenced as *theory* | S6 — the museum director's favoured reading; the sim's Diviner may assert it, and the assertion is his, not the record's |
| The tusk, the bronze vessels, the jade zhang as objects | evidenced | tusks + bronzes in Pit 2 (S2); jade zhang among Sanxingdui jades (S5) |
| The figure ends the night snapped at the waist, head deformed | evidenced (state) / inferred (moment) | S3 gives the excavated state; that the breaking happened *this* night, in view of the player, is my inference from S1/S2 |
| The rite's meaning: "the images, having served, are sent to the ancestors" | invented | no source states any motive; the Diviner is given this belief so he can answer "why", and his answer is marked as reading, not record |
| World rule W1: broken, then burned, before burial | evidenced | S1, S2 |
| World rule W2: burn only at the fire | invented | procedure unknown; needed as a game rule |
| World rule W4: the figure needs two people | inferred | from the weight (S3) |
| Order of the evening; when the player may act | invented | the shape of the playable evening |
| The Diviner speaks the player's language | invented | his real speech is unreconstructable; the convention is stated openly in the page |
| Refusal narrations carrying evidence badges | invented | a teaching device of this simulation, not a historical claim |
| The closing line ("this is why the museum figure is in pieces") | evidenced | S3, S8 |

## What the model is allowed to know

The Diviner's card (`character.py`) contains only: his identity as marked
above, the four objects and their states, the rule of the rite (W1), and
his invented motive. It contains no dates, no dynasty names, no place
names newer than the city itself. Anything he says beyond this is his
reading of the night, and is not evidence.

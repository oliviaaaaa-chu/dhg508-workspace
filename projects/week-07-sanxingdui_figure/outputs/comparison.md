# Step 2 comparison — image-A (research-based) vs image-B (generic)

Generator used for both: Lingnan gateway (record exact model/settings here).
Date: 21 Oct 2026. Prompts in `prompts.md`.

## The two images side by side

`image-A.png` (research-based) | `image-B.png` (words only, no sources)

## 1. What does A get right that B gets wrong or leaves vague?

| Feature | A (research) | B (generic) | Real object |
| --- | --- | --- | --- |
| Hand pose | one hand raised near face, one low at belly; ring-shaped grips | hands clasped together at chest like a Han figurine | right high, left low; both are giant hollow rings, axes misaligned |
| Face | Sanxingdui-style angular face, prominent ears with earlobe holes | naturalistic Han-tomb-figurine face | protruding eyes, huge flaring ears, round earlobe holes |
| Headgear | tall box crown | small soft cap | tall ornate crown, top broken/missing since excavation |
| Clothing structure | layered robes with ornament bands, low belt | single cross-collar wide-sleeve robe (Han style) | three layers, narrow sleeves + half-sleeve outer robe, left lapel, dragon/bird/insect patterns, checkered ribbon |
| Feet | bare with anklets | shod | bare with anklets (足镯) |
| Pedestal | square, with monster-face (taotie-like) and scroll motifs | plain slab | square "monster" pedestal (怪兽座) with animal heads |
| Overall period feel | archaic, Sanxingdui-like | generic "ancient Chinese official", reads Han dynasty, ~1000 yrs too late | late Shang, ancient Shu |

B is not just vaguer — it is confidently **wrong in kind**: it produced a
plausible Chinese bronze statue, but of the wrong culture, period and ritual
type. Nothing in a plain prompt forces the generator back 1,000 years and
1,000 km west of the "default" ancient-Chinese statue it has seen most.

## 2. Which sources made the difference, and how?

- **Four-view line drawing** (`sources/raw/high-priest-line-drawing.png`) —
  the single strongest source: gave the arm pose (right high / left low),
  the layered-robe structure and the ornament band layout directly.
- **Front photo pair a/b** (`figure-full-front-a/b.jpg`) — overall
  proportions, crown height, pedestal shape, bare feet.
- **Museum official description** (sxd.cn) — verbal checklist used in the
  prompt: three robes, dragon-led ornament with bird/insect/eye motifs,
  ring-shaped hollow hands, anklets, square monster pedestal.
- **News reports** (人民网/四川日报) — the detail that hands' ring axes do
  not align, which a generic prompt would never produce.

## 3. What did the generator still invent — in both?

**In A:**
- The hands are too small and too "human": the raised hand is a pinching
  natural hand, not the massive hollow tube-ring of the real statue; the
  lower hand's ring reads like a bracelet.
- The crown is a plain unadorned box — the real crown has animal-mask/fret
  ornament, and its top is broken off; A invented an intact plain crown.
- The robe ornament is generic scrolling foliage, not the specific
  dragon/bird/insect pattern bands with the checkered ribbon belt.
- The face is stylized-Sanxingdui-ish but softened (eyes not protruding
  enough, ears not as large).

**In B:** everything is invention — a Han-style figurine, clasped
human-sized hands, soft cap, boots, plain base. It also guessed
"well-lit museum photo on a beige wall", which the prompt suggested.

**Both:** the green verdigris finish is itself an assumption — the figure
was originally cast bronze, likely with gold/pigment decoration; no one
knows its working-time appearance. The image (and any 3D model made from
it) reconstructs the *excavated*, corroded object, not the Shang original.

## Difficulty encountered (for class)

Writing Prompt A exposed how much verbal precision the details demand:
e.g. "hands form hollow rings whose axes do not align" took several source
readings to even understand. The generator then partly ignored it anyway —
see invention list above. (Also earlier: Wikimedia HTTP 429 + thumbnail
restrictions; see journal 2026-10-21.)

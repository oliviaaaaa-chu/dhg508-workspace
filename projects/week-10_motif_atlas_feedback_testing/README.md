# Week 10 — Motif Atlas: Feedback Loops, Testing, and Deployment

Working folder for the DHG508 Week 10 deliverables, generated for the final
project **Motif Atlas — Comparative Mythology Explorer**
(`github.com/oliviaaaaa-chu/dhg508-final-project`, live at
`motif-atlas-jwp.pages.dev`).

## Contents

| Item | What it is |
|---|---|
| `docs/user-feedback.md` | The two-friends playtest record: what each tester reported, the diagnosis, the fixes applied, and the regression test each fix was locked into |
| `docs/plan.md` | The Week 10 plan written in the ideation loop (scope, boundaries, non-goals, step plan, `/goal` statement) |
| `docs/architecture-explainer.html` | The agent-generated visual schematic of the project (self-contained HTML) |
| `questions.md` | Unresolved issues logged during the week (sensitivity-field gap, Eden corpus gap, wasm CDN pin, translation coverage) |
| `presentation/slides.md` | The 7-minute live-demo deck (DAIHUM Reslides format) — four feedback loops + one real difficulty |
| `presentation/README.md` | How to run the deck, presenter-mode link and timer configuration |
| `presentation/public/architecture-explainer.html` | The schematic as served from the deck |

## What was done in Week 10

1. **Ideation loop** — Plan-mode dialogue, `plan.md`, and the schematic committed.
2. **Deployment** — Cloudflare Pages at `motif-atlas-jwp.pages.dev` (Pages
   Function for the chat API, ORT wasm moved to jsDelivr to fit the 25 MiB
   per-file limit, corpus split into part files when the bilingual corpus
   outgrew it).
3. **Testing** — `vitest` corpus guardrails + engine tests (31), Playwright
   E2E on localhost and the live URL (9), all green.
4. **Friends' playtest → regression tests** — phone "can't open" (bundle
   23 MB → 1.2 MB), Network-view freeze, database expand button, Philippines/
   Mayan labels, apple/appl stemmer bug, Hercules/Heracles aliases, chat
   picker policy bug, Traditional Chinese interface — every fix a permanent test.
5. **Bilingual corpus** — all 13,875 passages translated into Traditional
   Chinese (DeepSeek batch job + agent-translated remainder), bilingual search,
   and bilingual passage display with the AI-translation label.

## Live demo checklist

- Public URL: `motif-atlas-jwp.pages.dev`
- Test suite on screen: `npx vitest run` · `npx playwright test`
- Playwright browser loop: `@playwright/mcp` wired in `opencode.json`
- Feedback → tests: see `docs/user-feedback.md`
- Real difficulty: the 25 MiB Cloudflare limit and the 23 MB inline corpus

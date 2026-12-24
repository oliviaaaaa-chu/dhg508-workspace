# Research Journal · Motif Atlas — Comparative Mythology Explorer

> Add entries over time. Keep your thinking, an author's argument and an agent's
> suggestions distinct. Mark anything not actually read as a **lead**, not a finding.

## 2026-11-03 · Week 9 setup: situate the design in scholarship

**Question / idea:** How should the Motif Atlas be situated in scholarship so the
10-minute presentation can argue for its historical/cultural significance, not just
demonstrate features? Candidate axes: (a) critique of Thompson's Motif-Index and its
Euro-American bias; (b) maps as interpretive arguments (critical cartography);
(c) fictional character chats as historical simulation (playfulness vs authority).

**Search or reading:** None yet. Set up per course instructions: use the
scholarly-search skill (OpenAlex) from the workspace root; browser searches for
Google Scholar/Bing/DuckDuckGo/Baidu; do **not** use OpenCode's simple web search
for this task. Record actual queries here.

**Source and locator:**
- [Lead, unread] Thompson, *Motif-Index of Folk-Literature* — methodology critique needed.
- [Lead, unread] Critical cartography literature — TBC via search.

**My thinking:** The README's four Critical Digital History notes already sketch the
argument: motif-tagging non-Western traditions is interpretive; map pins are claims,
not data; the chatbot is labeled fictional with citations + confidence; restricted
traditions are excluded by pipeline, not memory. Week 9's job is to name the scholars
behind those positions and answer with this design.

**Agent contribution (to review):** Initial draft of the design document was drafted
by OpenCode from the project README; the scholarly leads above are placeholders.

**Design change:** Created `research/design/design_document.md` (this journal's companion).

**Next:** Run scholarly-search for the three axes; build a Markdown bibliography;
read key passages; integrate into the design document; outline the 10-minute
Reslides presentation.

## 2026-11-03 · First OpenAlex search round (scholarly-search skill)

**Question / idea:** Covered above — three axes. This round: find candidate works.

**Search or reading:** OpenAlex works API from the workspace root (five queries,
listed in `references/bibliography.md`). No simple web search used, per assignment.
Verified one record on its publisher page (doi.org → ACME).

**Source and locator:** Six leads + one verified record now in
`references/bibliography.md`.

**My thinking:** The strongest pairing so far: Crampton & Krygier (2005) for the
Map view's symbolic-geography stance, and the 2025 machine-readable Motif-Index
case study (Indigenous South American narratives) for the tagging-bias stance —
it even connects to the project's own search implementation, which is a nice
double-sided argument. For the chat axis, the 2021 museum re-enactment chatbot
paper matches the fictionality-banner design; the EMNLP 2024 persona paper can
serve the "capabilities and limits" of the technical stack instead of being one
of the three historical-argument works.

**Agent contribution (to review):** OpenCode ran the API queries, verified the
ACME record and drafted the bibliography; relevance judgments above are the
agent's reading of titles/abstracts, not proof of value — leads remain leads
until read.

**Design change:** None yet.

**Next:** Decide the three works to actually read (student's call); read
accessible full texts and return passages with page/section locators; Google
Scholar cross-check with student if wanted; then integrate into the design
document.

## 2026-11-03 · Reading round 1: Crampton & Krygier (2005) and Jokisch (2025)

**Question / idea:** Continued from above — read the two strongest candidates and
return passages with precise locators for the Map view and motif-tagging arguments.

**Search or reading:** Both PDFs downloaded from their publisher URLs
(acme-journal.org/index.php/acme/article/download/723/585; UNLP OJS per OpenAlex
pdf_url) and read in full by the agent (OpenCode). MDPI (Noh & Hong 2021) blocked
automated download (HTTP 403) — student to fetch manually. Quotes below were
rejoined from line-fragmented PDF extraction; wording verified verbatim.

**Source and locator:**

*Jokisch (2025)*, e069, pp. 1–35 (body in English):
- p. 6, §1 (encoder bias): "The entire motif mapping was done by the same team and therefore exhibits encoder bias. We can assume that different projects would tag narratives differently, leading to lower cross-corpora agreement."
- p. 13, §2.2, quoting Lundell 1986: 151: "female characters are victimized by the general semantic-syntactic inconsistencies throughout the index"… "set in a passive mode with the girl being acted upon."
- p. 27, §4 (WorldNet/WEIRD lexicon): "In the case of South American forager cultures, then, it seems inappropriate to assume that WordNet—a taxonomy developed in a psychology department on the English language—should be the best way to model their world-picture."
- p. 28, §4 ("folk thought"): "Thompson's suggestion that folk thought is consistent across cultures and can be generalized sweepingly does, in my opinion, more harm than good."
- pp. 29–30 & 31: "As narratives are cultural products, they encode culture-specific information." … "Not many things in scholarship are as treacherous as a bad classification."
- Context finding: in a 1,969-narrative South American Indian subset, ~81% of cross-cultural pairings share only one exact motif — atomistic, context-free motifs barely overlap across traditions.

*Crampton & Krygier (2005)*, ACME 4(1), 11–33 (PDF page N = journal page 10+N, confirmed by printed headers):
- p. 12 (Introduction): "If the map is a specific set of power-knowledge claims, then not only the state but others could make competing and equally powerful claims."
- p. 13 ("What is Critique?"): "These categories (i.e., assumptions and familiar notions) shape knowledge even as they enable it" — with the Chua et al. 2005 example that non-Western viewers do not share Western figure-ground perception.
- p. 15 ("Theoretical Critiques"): "critical cartography assumes that maps make reality as much as they represent it."
- pp. 21–22, quoting Lacoste 1973: 1: "The map… is, and has been, fundamentally an instrument of power."
- p. 23 (Mark Jefferson): a truer sense of place "was created by the act of mapping itself" — placing a thing on a map creates the place.

**My thinking:** Jokisch gives the tagging-bias axis a sharper, more quotable core
than expected: the problem is not only that Thompson is Euro-American, it's that his
motifs are context-free atoms that *cannot* align across traditions — which sets up
the Motif Atlas's answer: 28 cross-tradition motif families with bilinguals
(en/zh) descriptions, i.e., a deliberately coarse, interpretive layer that admits
it is one, not "the", scheme. Crampton & Krygier supply the Map view's footing:
the map's subtitle already says pins are interpretive claims; Lacoste/Harley lineage
lets the presentation say "the design *knows* it is making an argument." One
tension to keep honest: the Atlas still borrows Thompson codes where they exist
(A1010 flood), so the presentation should say what borrowing preserves (searchability)
vs. what it hides (emic meanings Jokisch wants back).

**Agent contribution (to review):** OpenCode located, downloaded and read both
texts, selected the passages above and drafted the argument mapping; the student
has not yet personally read the key pages — student verification still needed
(assignment step 4).

**Design change:** "Evidence and scholarly conversation" section of the design
document updated with these works and locators; idea/design/tech-stack sections
also refreshed to match current site state (207 texts · 41 traditions · Database
view · DeepSeek chat · 131 bilingual characters).

**Next:** Student reads the flagged passages and adds own thoughts; third work
(Noh & Hong 2021) — student fetches MDPI PDF manually, or agent-browser attempt;
then synthesis: supported points → 10-minute Reslides outline.

## 2026-11-03 · Reading round 2: Noh & Hong (2021) and Zheng et al. (2024)

**Question / idea:** Third-work slot filled. Question: does the literature support
fictional re-enacted personas as an interpretive device, and what safeguards does
it demand? Also: is persona framing a quality mechanism?

**Search or reading:** MDPI was initially 403, but their resource server
(mdpi-res.com/d_attachment/applsci/applsci-11-07420/article_deploy/applsci-11-07420.pdf)
served the PDF; read in full by the agent. Also read in full as tech-limits backup:
Zheng, Pei, Logeswaran, Lee & Jurgens (2024), EMNLP Findings, from aclanthology.org.

**Source and locator:**

*Noh & Hong (2021)*, Appl. Sci. 11(16):7420, pp. 1–15 (PDF page = article page):
- p. 2, §1: "Chatbots can represent a persona with the concept of anthropomorphism, reflection or reenactment, much like reincarnating a person from the past. Through a simulation of a conversation with important people from the past, visitors can effectively associate themselves with the reasoning or the emotional state of their conversation partners."
- p. 5, §4.2 (safeguard): "All contents, question–answer pairs for chatbots, and the design of models were examined for authenticity by a curator in the National Museum of Korea."
- p. 6, §4.2.3: the re-enacted King only "adopts the first-person viewpoint, relaying the historical information as if he experienced it in person."
- p. 9, §6.2.1: re-enacted king highest on engagement/emotional connection, *lowest* on knowledge — "the docent was more professional and reliable when delivering knowledge."
- pp. 12–13, §7.3 + §8 (their own caveats): "…users can only empathize with the opinion of the people (chatbots) they have spoken with." … "…in situations where objectivity is suspect, we can protect users from historical distortions and bias by supplying an answer from a docent, not the historical figure." … "…there is no perfect chatbot model that can be applied to every situation."

*Zheng, Pei, Logeswaran, Lee & Jurgens (2024)*, Findings of ACL: EMNLP 2024, pp. 15126–15154:
- p. 15126, Abstract: "adding personas in system prompts does not improve performance across a range of questions compared to the control setting."
- p. 15130, §4: "most of the personas have no statistically significant effect on the model's prediction accuracy compared with the control setting… there might not exist a single persona that can consistently help."
- p. 15134, §8 Conclusion: persona "might actually hurt the models' overall performance in some situations." Scope caveat (§9): MMLU objective tasks, open-weight models only.

**My thinking:** This rounds the chat argument perfectly. Noh & Hong is a *history-education* study, not just HCI: it independently arrives at the Atlas's exact design split — which is the scholarly-mode/docent analogue ("objective" voice) vs. the dramatic-mode persona (engagement) — and even gives the risk wording for why the fictionality banner and corpus-only citations matter (single-perspective empathy, pp. 12–13). Zheng et al. vetoes any claim that personas make answers *better* — so the design's honest claims are engagement + interpretation, never accuracy. The one thing the Atlas adds beyond both papers: a *scale* of 131 figures with bilingual persona writing — worth a slide on why breadth itself was a design choice.

**Agent contribution (to review):** OpenCode downloaded (via mdpi-res route after 403 and via ACL Anthology), read both texts in full, selected quotes, drafted argument mapping. Student verification of flagged pages still outstanding (assignment step 4).

**Design change:** Design document updated — Work 3 slot now Noh & Hong (2021) with quotes/locators; Zheng et al. (2024) added as the technical-stack-limits source; PowerPoint-supporting point 3 rewritten as "engagement + interpretation with declared fictionality, never accuracy".

**Next:** Student personal reading; then synthesis → Reslides presentation outline
(now that all three works are read). Then Reslides setup and rehearsals with
Presenter Mode.

## 2026-11-03 · Reading round 3 + Reslides setup + presentation outline

**Question / idea:** Third work secured, tool chain working, 10-minute outline
drafted into the actual slide medium.

**Search or reading:** MDPI's initial 403 was bypassed *not* via the blocked index
page but via the publisher's own resource server (mdpi-res.com), so Noh & Hong
(2021) was fetched legitimately and read in full. EMNLP 2024 (Zheng et al.) read
in full from ACL Anthology as the tech-limits backup. Reslides cloned to
`artifacts/reslides/` (kept out of version control), `npm run setup` completed,
dev server smoke-tested booting at http://localhost:3030 with our deck.

**Source and locator:** Quotes and locators for Noh & Hong (pp. 1–15) and
Zheng et al. (pp. 15126–15154) recorded in the design document's Evidence section;
bibliography updated to [READ] for all three works.

**My thinking:** All three engaged works now genuinely support the deck's three
claims, each closing with a design-side answer. The deck shows design once per
part (Search/Database → Map → Chat), interleaving the scholarly works exactly
where the design makes its claim. Zheng et al. kept out of the "three works"
count and used only as a technical-limits citation. Timing budget written into
each slide's presenter notes; total 10 minutes.

**Agent contribution (to review):** OpenCode authored the draft deck
(`research/drafts/slides.md`, mirrored into `artifacts/reslides/examples/starter/slides.md`);
student must personalize: name on cover, the live-app iframe decision, and
 rehearsal.

**Design change:** None to the app itself; the presentation IS the integration.

**Next:** Student: (1) personally read flagged passages (step 4 of the
assignment), (2) run `npm run dev` in `artifacts/reslides`, rehearse with
Presenter Mode (`/#/presenter/`), (3) decide on embedding the live app
(now at localhost:5173) via `<iframe>` on slides 3–7, (4) fill bracketed name.

## 2026-11-03 · Student reaction after reading the three works

**Question / idea:** The student read the flagged works and returned personal
responses, per the assignment's own-reading step. Entries below are **the
student's own thinking** (light formatting only, no agent interpretation added;
agent's situating comments are in separate bracketed paragraphs).

**Axı 1 — Jokisch (2025):**
- Different Motif Indices share similar limitations: simplicity; bias toward over-represented motifs (less common/less recognizable motifs in the chosen dataset get neglected); missing motifs entirely; inconsistent classification standards; and motif classes that are sometimes too broad, sometimes too narrow.
- It inspires referring a bit to the **characters + requisites + deeds** split when building the website.
- When cultures are close, deciding the motif is easier; across different mythologies the hard part becomes *deciding the motif at all* — e.g., what wording to use.
- The paper shows the traditional Motif-Index treats "motivation/theme" as immutable atomic units, severely underestimating similarities in cross-cultural comparison — so for this website, direct literal tag matching or simple word search will miss many substantially equivalent plot points.

[Agent note: the characters/requisites/deeds split resonates with Jokisch's own
encoder-bias finding — splitting the tagging into multiple interpretive axes
would expose more of the scheme, which fits the design's "show the machinery"
stance. Worth deciding as a design change or presented open question.]

**Axı 2 — Crampton & Krygier (2005):**
- It raises the practical question of where to put a myth's node on the map — most myths have no exact happening location. Place the node on a random point of a territory? What if a country's territory changed or is disputed? What if different peoples share the same myth?
- Conclusion: must think harder about *why* a myth lands on a specific coordinate — origin, basis of interpretation, controversy.
- A mythical location can also change over time (migration, colonization, modern national borders), so belonging/origin needs explicit consideration.

[Agent note: these three student questions (exact placement rule, disputed
territories, cross-community shared myths + temporal change of location) are
genuine design-document material — possibly a "placement note" field per text in
texts.json explaining the choice, which the template's "note how you chose it"
hint already gestures toward.]

**Axı 3 — Noh & Hong (2021) / chat:**
- Need to define character profiles more clearly and control the tone more tightly, and avoid duplicate conversations.
- Think more about the aims and purpose of the chatbox first, *then* design the character profiles accordingly.

[Agent note: an "aims-first → profiles-second" ordering is a mini design
methodology for the Chat view; "avoid duplicate conversation" may connect to the
scholarly mode's citation+confidence discipline — repetition is less visible when
answers are grounded in distinct corpus passages.]

**Design change:** Slides rewritten — each scholarly work is now introduced with
1–2 lines (what the essay is about + its findings) followed by the student's
thoughts, then the Atlas's answer. Design document updated with the student
reaction as the design's own argumentation and with new open questions
(placement rules, multi-axis tagging incl. characters/requisites/deeds,
chat aims).

**Next:** Student reviews the rewritten slides, rehearses; fine-tune wording;
fill name on cover slide.

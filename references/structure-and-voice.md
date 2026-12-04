# Structure and voice of a system-card style report

Distilled from Anthropic's "System Card: Claude Fable 5.2 & Claude Mythos 5.2" (Nov 2026, 264 pages).
Read this before outlining or writing the report.

## Contents
1. Document skeleton
2. Executive summary
3. Inside every major section
4. Numbering and cross-references
5. Figures, tables, transcripts
6. Voice and claims
7. Checklist

---

## 1. Document skeleton

| Order | Part | Notes |
|---|---|---|
| 1 | Cover | Org wordmark top-left, very large serif title (2–3 lines), date, a thin rule, website/domain. Nothing else. |
| 2 | Executive summary | 1–3 pages. Starts on page 2. Listed in the TOC. |
| 3 | Table of contents | Up to 4–5 levels deep, top level bold, right-aligned page numbers, no dot leaders. |
| 4 | 1 Introduction | What is being reported, scope, data/process, who was involved, how it was evaluated, safeguards, external review. |
| 5 | 2 … N | One numbered section per area (risk, quality, performance…). Order: most important / highest-stakes first, broad capability benchmarks last. |
| 6 | Appendix | Raw material: question lists, blocklists, full tables. |

Each top-level section starts on a new page.

## 2. Executive summary

- First paragraph: what the subject is and how it is offered (one paragraph, plain).
- Second paragraph: the one-sentence headline ("X advances the frontier in …").
- Then: "In this report, we report the results of … in N areas:" followed by **one paragraph per area, in the same order as the sections**.
- Each area paragraph opens with the area name in **bold** ("On **cybersecurity**, …" / "Our **RSP evaluations** found …").
- Pattern inside each paragraph: verdict first → comparison with baseline/previous version → the main caveat introduced with "However," → what was done about it / what comes next.
- Use concrete numbers ("93.0%, compared with 81.2% for the previous version") and link to the section that holds the detail ("In Section 2.4, we discuss …").
- No bullets in the executive summary. Prose only.

## 3. Inside every major section

Inverted pyramid, repeated at every level:

1. `N.1 Introduction and summary of results` (or `Overview`): what we tested, why it matters, the bottom-line verdict, links to subsections.
2. `What we measured` / methodology: setup, sample size, threat model / success criterion, which version was tested and why.
3. Results subsections: one per evaluation. Each = 1–2 paragraphs of setup → figure/table → 1–3 paragraphs interpreting it.
4. Discussion / limitations ("Potential blind spots", "Reliability of this assessment").
5. External testing (independent reviewers' findings), when relevant.
6. `Conclusions`: restate the verdict, with uncertainty stated explicitly.

Short subsections are fine (a benchmark can be 1 paragraph + 1 figure). Depth comes from many small numbered units, not long walls of text.

## 4. Numbering and cross-references

- Decimal numbering, as deep as needed: `2`, `2.2`, `2.2.3`, `2.2.3.2`, `2.2.3.2.1`.
- Number goes inside the heading text: `2.2.1 What we measured`.
- Every figure/table/transcript is numbered by the section it lives in + a capital letter: `[Figure 2.2.3.1.A]`, `[Table 4.1.2.A]`, `[Transcript 6.1.3.A]`. Restart letters (A, B, C) in each section.
- Cross-reference in running text as blue links: "see Section 2.4", "Figure 8.12.2.A shows …".
- Footnotes for definitions, quoted policy language and citations (author, year, title, arXiv/URL).

## 5. Figures, tables, transcripts

**Caption formula** (below the object, small text):
`[Figure X.Y.A] Bold one-line takeaway or title.` + plain sentences: what is measured, the unit, the direction ("higher is better" / "lower is better"), sample size / number of trials, what error bars mean ("Shown with 95% CI"), and any caveat about comparability.

Good takeaway titles state the finding: "Claude Mythos 5.2 outperforms all other models on CyScenarioBench."

**Tables**
- Header row: near-black background, white bold text.
- First column = the entity (model / product / team), in bold.
- Cells: value plus uncertainty, e.g. `0.19% (± 0.05%)`.
- Best value **bold**, second best underlined; state this convention in the caption.
- Use "–" for not applicable / not run, and say so in a footnote.

**Charts**
- One fixed colour per entity across the *whole* report (e.g. old version blue, competitor orange, sibling green, new version red/coral). Never reshuffle.
- Legend once at the top of a figure; small multiples (grid of mini-charts with the same axes style) for many metrics.
- Value labels on top of bars, error bars, axis label carrying the direction: "Score (↓ better)".
- Light grid, no 3D, no gradients, white background.

**Transcripts / quoted output**
- Use them to show *one concrete behaviour* that a number cannot show.
- One card per turn: `.turn.user`, `.turn.ai` (the system being evaluated, accent border) and `.turn.tool` (tool calls, outputs, payloads). Plain, small speaker labels: "User", "X 2.0 (reasoning)", "Tool call". No all-caps labels.
- Code, JSON and commands go in `<pre>` inside a tool card, in grey monospace. Never colour code.
- Cut long turns with `[…]`, mark the sentence that proves the point with `<mark>`, and say so in a `.t-note` line under the box ("Excerpt, shortened; highlights added").
- An optional `.t-title` names what happens; the caption `[Transcript X.Y.A] …` still goes below.
- A box that shows data or a flow rather than a conversation (two payloads, a request and its response) is a `[Figure]`, built from tool cards. It is never a `[Table]`.

## 6. Voice and claims

- First person plural: "we evaluated", "we believe", "we found".
- Calibrated: separate observation from judgment. Say how sure you are: "we believe", "this assessment is uncertain", "within the margin of error".
- Always comparative: every number is next to a baseline (previous version, competitor, human expert, target threshold).
- Report bad news in the same register as good news, with the fix or next step ("We have addressed the latter with …").
- Name limits of the method itself (sample bias, evaluation awareness, blind spots).
- Definitions on first use, then acronyms (Responsible Scaling Policy (RSP)).
- Plain sentences, 15–30 words, no marketing adjectives ("revolutionary", "amazing").
- Thresholds and verdicts are stated against an explicit framework ("does not cross our CB-2 threshold").

## 7. Checklist before rendering

- [ ] Executive summary covers every section in order, one bold-led paragraph each
- [ ] Every section opens with its own summary of results
- [ ] Every number has a comparison and, where it applies, an uncertainty
- [ ] Every figure/table/transcript has a numbered caption with a takeaway + reading instructions
- [ ] Entity colours are the same in every chart
- [ ] Limitations and external review are covered
- [ ] Cross-references point to sections that exist

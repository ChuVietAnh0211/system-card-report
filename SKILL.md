---
name: system-card-report
description: Write and render a long, formal evaluation report in the style of Anthropic's "System Card" PDFs (cover, executive summary, numbered sections and captions, TOC) as a PDF. Use whenever the user asks for a report "giống/như system card", "format báo cáo như Anthropic", "báo cáo đánh giá", evaluation report, model/product card, benchmark report, risk/safety assessment, or a release/audit/research review with several sections of data compared against a baseline, or wants to reuse "cách trình bày" of that PDF, even without saying "system card". Not for short memos, one-page reviews, status updates, decks, dashboards or scoring a draft.
---

# System-card style report

Nearby cases: fewer than 2 evaluation areas → docs skill; decks or dashboards → pptx/slides or dataviz skill; code or security review → code-review or security-review; scoring a draft → audit-improve.

**When rules conflict:** hard floors, even when asked: never invent facts; never put Anthropic's name, logo or "System Card" on the cover or title of a non-Anthropic report (the body may name Anthropic or Claude; asked for it: use "Báo cáo đánh giá" / "Evaluation report" and say so in step 8); never table text below 9pt (inline or CSS). Otherwise: the user's explicit request (wording, colours, order of area sections, page limit) > this file > `references/structure-and-voice.md` > template defaults. Dropping a skeleton part (executive summary, numbering, captions, limitations) needs an explicit request; warn that it breaks the system-card format, and report it in step 8. Two rules of equal rank: keep the one that leaves the reader's takeaway correct; name it in step 8.

Files: `references/structure-and-voice.md` (content rules and checklist; **read it first**), `assets/template.html` (CSS plus one example of each component), `scripts/build_pdf.py`, `scripts/bar_chart.py`, `scripts/chart.py`.

## Workflow

1. **Gather the material.**
   - Get the data, findings and what is compared from what the user points to. Core data (at least one measured value or finding per evaluation area) missing: stop and ask.
   - Two sources give different values for one metric: keep both, mark the conflict in the text, list it in step 8.
   - Other missing facts (date, org name for the cover, a baseline): ask once; unknown or skipped: a visible `[TBD: …]`.
   - `<slug>`: a short lowercase ASCII name from the title, diacritics removed (e.g. `danh-gia-tracking`). Output folder `<out>`: the folder the user names, else `report/` in the working folder (if taken, `report-2/`…); if the working folder is a temporary scratch folder or holds the source (input files, `.obsidian/`, or a git repo holding them), use `~/Documents/reports/<slug>/` (create it; if taken, `<slug>-2/`…). If the user names a folder that holds the source, save there only on a yes after you warn that the PDF, HTML and a .json and .svg per chart will land there (and in Obsidian or git).
   - Output: a short list in chat of what you have, what is missing, and `<out>`.

2. **Outline before writing.**
   - Page order: cover → executive summary → TOC → 1 Introduction → one numbered section per evaluation area → Limitations → Conclusions → Appendix.
   - One section per question the reader asks; order them by how much each changes the reader's decision, biggest first. Inside each: summary of results → what we measured → results → limitations → conclusions.
   - Length: about 1–3 pages per area; cut any sentence that repeats another or carries no fact. Estimate the total as areas × 2 + 3 pages; under 8 → Short report variant.
   - Page limit: cut the appendix first, then detail subsections, never the executive summary or limitations; still over: say so in step 8.
   - Colours: one per entity, same order in every chart: `--c1`…`--c5`; further entities share `--c6` grey and get direct value labels.
   - More than 4 evaluation sections: stop and wait for the user's ok.
   - Output: the outline in chat (numbered headings, one line each) and the colour map.

3. **Build the HTML** in `<out>` (`<skill>` = this file's folder).
   - `cp <skill>/assets/template.html <out>/<slug>.html`, keep the whole `<style>` block, replace the body; copy component markup from it.
   - Cover title: at most 3 lines (about 18 characters each); place the `<br>` yourself so no line holds one word, and shorten the title if needed. The cover names the user's org; title e.g. "Báo cáo đánh giá: …".
   - Each top-level section is `<section class="chapter">` with an `<h1>` (forces a page break). Headings carry their number in the text: `<h2 id="s2-1">2.1 …</h2>`.
   - Keep `<nav id="toc"></nav>` empty — the build script fills it.
   - Tables: mark best `class="best"`, second `class="second"`, uncertainty as `0,19% (± 0,05%)`.
   - Captions: `<figcaption><span class="label">[Figure X.Y.A]</span> <span class="lead">Takeaway sentence.</span> How to read it…</figcaption>`.
   - Output: `<out>/<slug>.html` with the cover and numbered headings, sections still empty.

4. **Write the body sections first, executive summary last.**
   - Executive summary: a compression of the sections, same order, one paragraph per area, area name in bold, verdict → comparison → "However," caveat → action. No bullets. No baseline: say so. No caveat in the data: drop that sentence. Action only if the user or the data gives one, else `[TBD: action]`. Never invent any of these.
   - Language: the main language of the user's request, with its decimal mark (`0,19%` vs `0.19%`); caption labels stay `[Figure]`, `[Table]`, `[Transcript]`; translate the template's fixed headings and the "However," pivot ("Tuy nhiên,").
   - Use calibrated language ("we believe" / "chúng tôi cho rằng"); never claim more certainty than the data gives.
   - Output: every section filled, no empty `<section>` (chart figures wait for step 5).

5. **Charts.** Chart comparisons of 3+ values; exact figures go in tables, one or two numbers in prose. Pick the type from `references/charts.md`, write `<out>/<fig>.json` and run
   `python3 <skill>/scripts/<bar_chart|chart>.py <out>/<fig>.json <out>/<fig>.svg`, then paste the SVG inline in the `<figure>` (not `<img>`: it loses the font). Put the direction in `y_label` ("Điểm (↓ tốt hơn)"); for counts set a whole-number `y_step` per panel. If none fits or the script fails, hand-write inline SVG: white background, light grid, value labels, error bars only when the data has uncertainty, the same entity colours, Poppins labels. Output: an inline SVG in every chart figure.

6. **Render.** `python3 <skill>/scripts/build_pdf.py <out>/<slug>.html <out>/<slug>.pdf`. Offline: render anyway and say the web fonts fell back. Install nothing. If the render fails (missing Chrome or `pdftotext` counts), deliver the HTML with the exact error and the command that will make the PDF once fixed. Output: `<out>/<slug>.pdf`.

7. **Check the result.**
   - Render every page to PNG at 40 dpi (`pdftoppm -r 40 -png <out>/<slug>.pdf <scratchpad or /tmp>/pg`) and view each with the image reader. Fix a split figure, a caption apart from its figure or a heading alone at a page bottom by moving the block or adding `class="pagebreak"`, never by shrinking text or cutting content, then re-run step 6.
   - Render TOC and table pages at 100 dpi (`pdftoppm -f N -l N -r 100 -png …`); check TOC numbers against the pages, and every number in tables, charts and the executive summary against the source.
   - Run the checklist at the end of `references/structure-and-voice.md` and fix what fails.
   - After two fix passes, or if you can't view the page images, list what is still unchecked as unverified in step 8.
   - Output: the fixed PDF.

8. **Report.** Output: one chat message saying where the PDF and HTML are, what is marked `[TBD]` or unverified, any rule conflict you resolved, and every number you derived yourself (re-counted or computed, not stated in the source) so they can check it.

## Variants

- **Short report (< 8 pages, or 1 evaluation area when the user asks for this look; allowed exception):** say in step 8 that it was chosen; keep cover, executive summary and numbered sections; drop the TOC (delete the `<nav>`; `build_pdf.py` then skips it) and the appendix. If it renders at 8+ pages, put `<nav id="toc"></nav>` back and re-run step 6.
- **User wants Word or Google Docs:** keep the executive summary, numbered sections, captions and limitations, and use the docx or docs skill: charts as PNG made from the SVG, bold for best, underline for second, the format's own TOC, headings and captions numbered by hand if the format can't. Say in step 8 what was lost, and offer the PDF too.

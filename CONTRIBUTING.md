# Contributing

Thanks for your interest in improving system-card-report. Bug reports, fixes and small focused improvements are all welcome. Everyone taking part is expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Reporting a problem

Open an issue and include:

- what you asked Claude to do (the prompt, or a short version of it)
- what you expected and what you got
- the relevant part of the output: a page screenshot, the error message, or the HTML snippet
- your OS, Chrome or Chromium version (`google-chrome --version`), and Python version

Please remove any confidential data from screenshots and snippets before posting. If a sample is needed, a fictional one is fine.

## Making a change

1. Fork the repository and create a branch from `main`.
2. Make your change, keeping it focused on one problem.
3. If users would notice the change, add a line under `## [Unreleased]` in [CHANGELOG.md](CHANGELOG.md).
4. Run the checks below.
5. Open a pull request that explains what was wrong, what you changed, and how you checked it. Before/after page images help a lot for layout changes.

### What goes where

| File | Change it when |
|---|---|
| `SKILL.md` | Claude's workflow, conflict rules or variants need to change |
| `references/structure-and-voice.md` | the report's structure, caption formula, voice or checklist needs to change |
| `assets/template.html` | the look changes: CSS, or the example markup for a component |
| `scripts/build_pdf.py` | rendering or the table of contents is wrong |
| `scripts/bar_chart.py` | chart output is wrong or a chart option is missing |
| `scripts/chart.py` | a paired, diverging, stacked, horizontal or line chart is wrong |
| `references/charts.md` | the guide to choosing a chart type, or the chart style rules, need to change |

### Guidelines

- **Keep `SKILL.md` short.** Claude reads it on every run, so every line should change what Claude does. Put detail in `references/` and point to it. Prefer replacing a rule to adding one next to it.
- **Fix the cause, not the symptom.** If a report came out wrong, add or sharpen the rule that would have prevented it, ideally with the failure you saw as the reason.
- **No new dependencies in the scripts.** All scripts use the Python 3 standard library only; please keep it that way.
- **Keep the template self-contained.** Fonts may load from Google Fonts; everything else stays inline in `template.html`.
- **No Anthropic branding.** The project borrows a layout. Don't add Anthropic's name, logo or the title "System Card" to the template, examples or sample output.
- **English in the repository.** Code, comments, docs and the template are in English. The skill itself writes reports in whatever language the user asks in.

## Checks before a pull request

From the repository root:

```bash
# 1. The template renders, with a filled table of contents
python3 scripts/build_pdf.py assets/template.html /tmp/template.pdf

# 2. The chart scripts run on small specs
cat > /tmp/chart.json <<'EOF'
{"series": ["A", "B", "C"], "y_label": "Count (↓ better)", "columns": 2,
 "decimals": 0,
 "panels": [{"title": "First", "values": [4, 3, 1], "y_step": 1},
            {"title": "Second", "values": [17, 12, 9], "y_step": 5}]}
EOF
python3 scripts/bar_chart.py /tmp/chart.json /tmp/chart.svg
cat > /tmp/line.json <<'JSON'
{"type": "line", "series": ["A", "B"], "x_log": true, "markers": true,
 "panels": [{"lines": [{"series": "A", "x": [1, 3, 9], "y": [40, 46, 50]},
                       {"series": "B", "x": [2, 5, 20], "y": [44, 51, 57]}]}]}
JSON
python3 scripts/chart.py /tmp/line.json /tmp/line.svg

# 3. Look at the pages
pdftoppm -r 60 -png /tmp/template.pdf /tmp/page
```

Open the page images and check that nothing is cut off, no figure is split across pages, no heading sits alone at the bottom of a page, and the TOC page numbers match the pages.

If your change affects what Claude writes, also try the skill end to end in Claude Code on a small fictional dataset, and mention the result in the pull request.

## Commit messages

Use a short imperative subject line, such as "Fix TOC page lookup for long titles", with more detail in the body if needed.

## License

By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE).

## What was wrong

<!-- The problem this fixes, or the gap it fills. Link the issue if there is one: Fixes #123 -->

## What changed

<!-- The files you touched and why. Keep the pull request focused on one problem. -->

## How you checked it

<!-- Commands you ran and what you looked at. For layout or chart changes, add before/after page images. -->

- [ ] `python3 scripts/build_pdf.py assets/template.html /tmp/template.pdf` renders with a filled TOC
- [ ] `scripts/bar_chart.py` still runs on a small spec (only if charts were touched)
- [ ] I looked at the page images: nothing cut off, no split figure, no heading alone at a page bottom, TOC numbers match
- [ ] If this changes what Claude writes, I tried the skill end to end on a small fictional dataset

## Guidelines

- [ ] `SKILL.md` stays short: new rules replace or sharpen old ones where possible
- [ ] No new Python dependencies
- [ ] `CHANGELOG.md` has a line under `[Unreleased]` (if users would notice the change)
- [ ] No Anthropic name, logo or "System Card" title in the template, examples or sample output
- [ ] No confidential data in screenshots or samples

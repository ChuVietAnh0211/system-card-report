# Security Policy

## Supported versions

Only the latest release receives fixes.

| Version | Supported |
|---|---|
| 1.1.x | Yes |
| < 1.1 | No |

## Reporting a vulnerability

Please do not report security problems in public issues, pull requests or discussions.

Report them privately through GitHub: open the repository's **Security** tab and choose **Report a vulnerability**. Include:

- what the problem is and which file it is in
- the steps or input needed to reproduce it
- what an attacker could do with it

You should get a first reply within 7 days. Once the problem is confirmed, a fix will be released as soon as practical, and you will be credited in the release notes unless you prefer not to be.

## What is in scope

This project is a Claude Code skill plus two small Python scripts that run locally. The areas most worth reporting are:

- **`scripts/build_pdf.py`**: it opens the report HTML in headless Chrome to print the PDF. Anything that lets report content run code, read local files beyond what the report needs, or write outside the chosen output path is in scope.
- **`scripts/bar_chart.py`**: it reads a JSON spec and writes SVG. Anything that lets a spec inject script or markup into the SVG is in scope.
- **`SKILL.md`**: instructions that could lead Claude to overwrite, delete or publish the user's files without asking, or to send report data anywhere other than the local machine and the Google Fonts request in the template.

Out of scope: vulnerabilities in Chrome, poppler, Python or Claude Code themselves (please report those upstream), and reports that depend on the user deliberately running a modified copy of the skill.

## Things to know when using the skill

- `build_pdf.py` keeps Chrome's sandbox on. It turns the sandbox off (`--no-sandbox`) only when it runs as root, inside a container (Docker, Podman), or with `CHROME_NO_SANDBOX=1`, because Chrome's sandbox cannot start there. In those cases, only render HTML you trust. If a report includes text copied from untrusted sources, check it before rendering.
- The template loads fonts from Google Fonts, so rendering makes a network request to Google. Rendering offline works, with fallback fonts.
- Reports are written to the folder you work in, or to `~/Documents/reports/`. Review a report before sharing it: it may contain the source data you gave Claude.

#!/usr/bin/env python3
"""Render a system-card style HTML report to PDF with a real table of contents.

Usage:
    python3 build_pdf.py report.html [report.pdf]

What it does:
  1. Collects every <h1>-<h4> after the cover (skips class "no-toc").
  2. Fills <nav id="toc"></nav> with one row per heading, page "000" as a placeholder.
  3. Prints pass 1 with headless Chrome, reads page text with `pdftotext`,
     finds the page each heading lands on.
  4. Writes the real page numbers into the TOC and prints pass 2.

Needs: Google Chrome or Chromium (>= 131 for @page page numbers) and poppler-utils (pdftotext).
Set CHROME=/path/to/chrome to choose the browser.
Chrome's sandbox stays on, except as root or inside a container (Docker, Podman);
set CHROME_NO_SANDBOX=1 to turn it off elsewhere, for HTML you trust.
"""
import glob, html, os, re, shutil, subprocess, sys, tempfile

HEAD_RE = re.compile(r'<h([1-5])(\s[^>]*)?>(.*?)</h\1>', re.S | re.I)
TOC_RE = re.compile(r'<nav\s+id="toc"[^>]*>.*?</nav>', re.S | re.I)
MAX_LEVEL = int(os.environ.get("TOC_DEPTH", "4"))


def find_chrome():
    if os.environ.get("CHROME"):
        return os.environ["CHROME"]
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        p = shutil.which(name)
        if p:
            return p
    mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if os.path.exists(mac):
        return mac
    hits = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome")))
    if hits:
        return hits[-1]
    sys.exit("Chrome/Chromium not found. Set CHROME=/path/to/chrome")


def plain(s):
    s = re.sub(r'<br\s*/?>', ' ', s, flags=re.I)
    s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def norm(s):
    s = s.replace('­', '').replace('​', '')
    return re.sub(r'\s+', '', s).lower()


def collect_headings(doc):
    out = []
    for m in HEAD_RE.finditer(doc):
        level, attrs, inner = int(m.group(1)), m.group(2) or '', m.group(3)
        if level > MAX_LEVEL or 'no-toc' in attrs:
            continue
        idm = re.search(r'\bid="([^"]+)"', attrs)
        out.append({"level": level, "text": plain(inner), "id": idm.group(1) if idm else None})
    return out


def toc_html(heads, pages=None):
    rows = []
    for i, h in enumerate(heads):
        pg = str(pages[i]) if pages and pages[i] else "000"
        text = html.escape(h["text"])
        if h["id"]:
            text = f'<a href="#{h["id"]}" style="color:inherit;text-decoration:none">{text}</a>'
        rows.append(f'<div class="row l{h["level"]}"><span>{text}</span><span class="pg">{pg}</span></div>')
    return '<nav id="toc">\n' + "\n".join(rows) + '\n</nav>'


def needs_no_sandbox():
    """Chrome's sandbox can't run as root or in most containers; keep it on everywhere else."""
    if os.environ.get("CHROME_NO_SANDBOX") == "1":
        return True
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        return True
    return os.path.exists("/.dockerenv") or os.path.exists("/run/.containerenv")


def print_pdf(chrome, html_path, pdf_path):
    cmd = [chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
           "--run-all-compositor-stages-before-draw", "--virtual-time-budget=15000",
           f"--print-to-pdf={pdf_path}", "file://" + os.path.abspath(html_path)]
    if needs_no_sandbox():
        cmd.insert(1, "--no-sandbox")
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
    if not os.path.exists(pdf_path):
        hint = ""
        if "--no-sandbox" not in cmd and "sandbox" in r.stderr.lower():
            hint = ("\n\nChrome's sandbox could not start on this system. If you trust the HTML, "
                    "re-run with CHROME_NO_SANDBOX=1.")
        sys.exit("Chrome failed:\n" + r.stderr[-2000:] + hint)


def page_texts(pdf_path):
    out = subprocess.run(["pdftotext", "-layout", pdf_path, "-"], capture_output=True, text=True).stdout
    return out.split("\f")


def locate(heads, pages_txt):
    toc_pages = {i for i, t in enumerate(pages_txt) if len(re.findall(r'\s000\s*$', t, re.M)) >= 3}
    flat = [norm(t) for t in pages_txt]
    found, cur = [], 0
    for h in heads:
        key = norm(h["text"])[:60]
        hit = None
        for i in range(cur, len(flat)):
            if i in toc_pages:
                continue
            if key and key in flat[i]:
                hit = i
                break
        if hit is None:
            print(f"  ! could not place heading: {h['text']!r}", file=sys.stderr)
            found.append(None)
        else:
            found.append(hit + 1)
            cur = hit
    return found


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(src)[0] + ".pdf"
    doc = open(src, encoding="utf-8").read()
    chrome = find_chrome()
    heads = collect_headings(doc)
    has_toc = bool(TOC_RE.search(doc))
    tmp_html = os.path.join(os.path.dirname(os.path.abspath(src)), ".build-pass.html")
    try:
        if has_toc:
            with open(tmp_html, "w", encoding="utf-8") as f:
                f.write(TOC_RE.sub(lambda _: toc_html(heads), doc, count=1))
            with tempfile.TemporaryDirectory() as td:
                p1 = os.path.join(td, "pass1.pdf")
                print_pdf(chrome, tmp_html, p1)
                pages = locate(heads, page_texts(p1))
            with open(tmp_html, "w", encoding="utf-8") as f:
                f.write(TOC_RE.sub(lambda _: toc_html(heads, pages), doc, count=1))
            print_pdf(chrome, tmp_html, dst)
        else:
            print_pdf(chrome, src, dst)
    finally:
        if os.path.exists(tmp_html):
            os.remove(tmp_html)
    n = len(page_texts(dst)) - 1
    print(f"OK: {dst} ({n} pages, {len(heads)} TOC entries)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Check a client site before it goes to QA, deployment or the client.

    python bridges/check_site.py projects/maple-lane-cafe/site
    python bridges/check_site.py projects/maple-lane-cafe/site --chrome /usr/bin/google-chrome
    python bridges/check_site.py projects/maple-lane-cafe/site --no-browser
    python bridges/check_site.py projects/maple-lane-cafe/site --screenshots /tmp/shots

Prints a markdown table of results and exits with 1 if any check failed.

Two layers of checks:
  1. Static checks read the HTML, CSS and other text files (Python standard library only).
  2. Browser checks open each page in headless Chrome at 390 px and 1280 px wide
     (needs `pip install playwright` and a Chrome or Chromium). If the browser is
     not available these checks are reported as Skipped, never as Pass.

Results: Pass, Fail (blocks the build), Warn (read it, does not block),
Info (a fact worth knowing), Skipped (could not run), N/A (nothing to check).
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

WIDTHS = [(390, 800), (1280, 900)]
TEXT_SUFFIXES = {".html", ".htm", ".css", ".js", ".mjs", ".json", ".txt", ".md", ".xml", ".svg", ".env"}
SKIP_DIRS = {"node_modules", ".git", "__pycache__"}
NON_FIELD_TYPES = {"hidden", "submit", "button", "reset", "image"}
SENSITIVE_FIELD = re.compile(
    r"card|cvv|cvc|iban|\bssn\b|social.?security|passport|diagnos|medical|health|symptom|insurance|"
    r"date.?of.?birth|\bdob\b",
    re.I,
)
SECRET_PATTERNS = [
    ("AWS access key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("API key (sk-...)", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}")),
    ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}")),
    ("Private key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("Hard-coded secret", re.compile(r"(?i)\b(?:api[_-]?key|secret|token|password)\b\s*[:=]\s*[\"'][^\"']{8,}[\"']")),
]
NON_REQUEST_REL = {"canonical", "alternate", "author", "license", "help", "prev", "next", "me"}


# ---------------------------------------------------------------- parsing


class Page(HTMLParser):
    """Collects what the static checks need from one HTML file."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.h1 = 0
        self.title = ""
        self.lang = ""
        self.viewport = False
        self.description = False
        self.links: list[tuple[str, str]] = []  # (tag, url) for href/src that point to files or anchors
        self.external: list[str] = []
        self.images = 0
        self.images_no_alt = 0
        self.scripts = 0
        self.fields: list[dict] = []
        self.label_for: set[str] = set()
        self.text_parts: list[str] = []
        self._in_title = False
        self._label_depth = 0
        self._skip_text = 0
        self._style_text: list[str] = []
        self._in_style = False

    def handle_starttag(self, tag: str, attrs_list) -> None:
        attrs = {k: (v or "") for k, v in attrs_list}
        if "id" in attrs and attrs["id"]:
            self.ids.add(attrs["id"])
        if tag == "html":
            self.lang = attrs.get("lang", "").strip()
        elif tag == "title":
            self._in_title = True
        elif tag == "h1":
            self.h1 += 1
        elif tag == "meta":
            name = attrs.get("name", "").lower()
            if name == "viewport":
                self.viewport = True
            if name == "description" and attrs.get("content", "").strip():
                self.description = True
        elif tag == "script":
            self.scripts += 1
            self._skip_text += 1
        elif tag == "style":
            self._in_style = True
            self._skip_text += 1
        elif tag == "img":
            self.images += 1
            if "alt" not in attrs:
                self.images_no_alt += 1
        elif tag == "label":
            self._label_depth += 1
            if attrs.get("for"):
                self.label_for.add(attrs["for"])
        elif tag in ("input", "textarea", "select"):
            ftype = attrs.get("type", "text").lower() if tag == "input" else tag
            if ftype not in NON_FIELD_TYPES:
                self.fields.append(
                    {
                        "tag": tag,
                        "type": ftype,
                        "id": attrs.get("id", ""),
                        "name": attrs.get("name", ""),
                        "autocomplete": attrs.get("autocomplete", ""),
                        "placeholder": attrs.get("placeholder", ""),
                        "wrapped": self._label_depth > 0,
                        "aria": bool(attrs.get("aria-label", "").strip() or attrs.get("aria-labelledby", "").strip()),
                    }
                )
        self._collect_urls(tag, attrs)

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        elif tag == "label" and self._label_depth:
            self._label_depth -= 1
        elif tag == "script" and self._skip_text:
            self._skip_text -= 1
        elif tag == "style":
            self._in_style = False
            if self._skip_text:
                self._skip_text -= 1

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        if self._in_style:
            self._style_text.append(data)
        if not self._skip_text:
            self.text_parts.append(data)

    # urls ---------------------------------------------------------------

    def _collect_urls(self, tag: str, attrs: dict) -> None:
        rel = attrs.get("rel", "").lower().split()
        requests_resource = tag in ("script", "img", "source", "iframe", "video", "audio", "embed", "object", "track") or (
            tag == "link" and not (set(rel) & NON_REQUEST_REL)
        )
        for key in ("href", "src", "poster", "data"):
            url = attrs.get(key, "").strip()
            if not url:
                continue
            if self._is_external(url):
                if requests_resource and not (tag == "a"):
                    self.external.append(url)
            elif not re.match(r"^(mailto:|tel:|sms:|data:|javascript:|blob:)", url, re.I):
                self.links.append((tag, url))
        srcset = attrs.get("srcset", "")
        for part in srcset.split(","):
            url = part.strip().split(" ")[0]
            if url and self._is_external(url):
                self.external.append(url)
        for url in re.findall(r"url\(\s*['\"]?([^)'\"]+)", attrs.get("style", "")):
            if self._is_external(url):
                self.external.append(url)

    @staticmethod
    def _is_external(url: str) -> bool:
        return bool(re.match(r"^(https?:)?//", url, re.I))

    def inline_css_external(self) -> list[str]:
        return css_external("".join(self._style_text))


def css_external(css: str) -> list[str]:
    found = [u for u in re.findall(r"url\(\s*['\"]?([^)'\"]+)", css) if re.match(r"^(https?:)?//", u, re.I)]
    found += [u for u in re.findall(r"@import\s+(?:url\()?\s*['\"]?([^'\")\s;]+)", css) if re.match(r"^(https?:)?//", u, re.I)]
    return found


# ---------------------------------------------------------------- helpers


def walk_files(root: Path):
    for path in sorted(root.rglob("*")):
        if path.is_file() and not (set(path.relative_to(root).parts) & SKIP_DIRS):
            yield path


def rel(path: Path, root: Path) -> str:
    return str(path.relative_to(root))


def short(items, limit=4) -> str:
    items = list(items)
    text = ", ".join(items[:limit])
    return text + (f" and {len(items) - limit} more" if len(items) > limit else "")


def find_chrome(explicit: str | None) -> str | None:
    if explicit:
        return explicit if Path(explicit).exists() else None
    env = os.environ.get("CHROME_PATH")
    if env and Path(env).exists():
        return env
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        found = shutil.which(name)
        if found:
            return found
    return None


# ---------------------------------------------------------------- static checks


def static_checks(root: Path, results: list) -> dict[Path, Page]:
    add = lambda check, status, evidence: results.append((check, status, evidence))  # noqa: E731
    pages: dict[Path, Page] = {}
    for path in walk_files(root):
        if path.suffix.lower() in (".html", ".htm"):
            parser = Page()
            parser.feed(path.read_text(encoding="utf-8", errors="replace"))
            pages[path] = parser

    if not pages:
        add("HTML pages found", "Fail", "No .html files in the site folder")
        return pages
    add("HTML pages found", "Pass", f"{len(pages)} page(s): {short(rel(p, root) for p in pages)}")

    # title, lang, viewport
    problems = []
    for path, page in pages.items():
        missing = [n for n, ok in (("title", page.title.strip()), ("lang", page.lang), ("viewport tag", page.viewport)) if not ok]
        if missing:
            problems.append(f"{rel(path, root)} lacks {', '.join(missing)}")
    add("Title, lang and viewport tag", "Fail" if problems else "Pass", "; ".join(problems) or "Present on every page")

    # exactly one h1
    bad = [f"{rel(p, root)} has {pg.h1}" for p, pg in pages.items() if pg.h1 != 1]
    add("Exactly one H1 per page", "Fail" if bad else "Pass", "; ".join(bad) or "1 H1 on every page")

    # description
    nodesc = [rel(p, root) for p, pg in pages.items() if not pg.description]
    add("Meta description", "Warn" if nodesc else "Pass", f"Missing on {short(nodesc)}" if nodesc else "Present on every page")

    # in-page and local links
    broken = []
    checked = 0
    for path, page in pages.items():
        for tag, url in page.links:
            checked += 1
            parsed = urlparse(url)
            target_path = unquote(parsed.path)
            if not target_path:  # same-page anchor
                if parsed.fragment and parsed.fragment not in page.ids and parsed.fragment != "top":
                    broken.append(f"{rel(path, root)} -> #{parsed.fragment}")
                continue
            base = root if target_path.startswith("/") else path.parent
            target = (base / target_path.lstrip("/")).resolve()
            if target.is_dir():
                target = target / "index.html"
            try:
                target.relative_to(root.resolve())
            except ValueError:
                broken.append(f"{rel(path, root)} -> {url} (outside the site folder)")
                continue
            if not target.exists():
                broken.append(f"{rel(path, root)} -> {url}")
            elif parsed.fragment and target in {p.resolve() for p in pages}:
                page_for_target = next(pg for p, pg in pages.items() if p.resolve() == target)
                if parsed.fragment not in page_for_target.ids:
                    broken.append(f"{rel(path, root)} -> {url} (no such section)")
    add(
        "Links and files exist",
        "Fail" if broken else "Pass",
        f"Broken: {short(broken)}" if broken else f"{checked} internal link(s) and file reference(s) all resolve",
    )

    # images
    total_images = sum(pg.images for pg in pages.values())
    no_alt = [f"{rel(p, root)} ({pg.images_no_alt})" for p, pg in pages.items() if pg.images_no_alt]
    if not total_images:
        add("Images have alt text", "N/A", "The site has no images")
    else:
        add("Images have alt text", "Fail" if no_alt else "Pass", f"Missing alt: {short(no_alt)}" if no_alt else f"{total_images} image(s), all with alt")

    # form labels
    fields = unlabeled = 0
    unlabeled_names = []
    for path, page in pages.items():
        for f in page.fields:
            fields += 1
            if not (f["wrapped"] or f["aria"] or (f["id"] and f["id"] in page.label_for)):
                unlabeled += 1
                unlabeled_names.append(f"{rel(path, root)}: {f['name'] or f['id'] or f['tag']}")
    if not fields:
        add("Form fields are labelled", "N/A", "The site has no form fields")
    else:
        add(
            "Form fields are labelled",
            "Fail" if unlabeled else "Pass",
            f"Unlabelled: {short(unlabeled_names)}" if unlabeled else f"{fields} field(s), {fields} label(s)",
        )

    # sensitive fields
    sensitive = []
    for path, page in pages.items():
        for f in page.fields:
            hay = " ".join([f["name"], f["id"], f["autocomplete"], f["placeholder"]])
            if f["type"] == "password" or f["autocomplete"].lower().startswith("cc-") or SENSITIVE_FIELD.search(hay):
                sensitive.append(f"{rel(path, root)}: {f['name'] or f['id'] or f['type']}")
    add(
        "No sensitive-data fields",
        "Fail" if sensitive else "Pass",
        f"Review or remove: {short(sensitive)}" if sensitive else "No password, card, health or ID fields found",
    )

    # external requests
    external = []
    for path, page in pages.items():
        external += page.external + page.inline_css_external()
    for path in walk_files(root):
        if path.suffix.lower() == ".css":
            external += css_external(path.read_text(encoding="utf-8", errors="replace"))
    hosts = sorted({urlparse(u if not u.startswith("//") else "https:" + u).netloc for u in external})
    add(
        "No third-party requests",
        "Warn" if external else "Pass",
        f"{len(external)} resource(s) loaded from {short(hosts)}; each sends visitor data to another server"
        if external
        else "Nothing is loaded from other servers",
    )

    # scripts
    scripts = sum(pg.scripts for pg in pages.values())
    add("JavaScript", "Info", f"{scripts} script tag(s)" + ("" if scripts else "; the site works without JavaScript"))

    # placeholders
    text = {p: " ".join(pg.text_parts) for p, pg in pages.items()}
    lorem = [rel(p, root) for p, t in text.items() if re.search(r"lorem ipsum", t, re.I)]
    add("No filler text", "Fail" if lorem else "Pass", f"'Lorem ipsum' found in {short(lorem)}" if lorem else "No lorem ipsum found")
    marked = sum(len(re.findall(r"\[CLIENT TO CONFIRM\]", t)) for t in text.values())
    add(
        "Missing client facts",
        "Info",
        f"{marked} place(s) marked [CLIENT TO CONFIRM]; resolve before go-live"
        if marked
        else "No [CLIENT TO CONFIRM] markers found; if any content is still a placeholder, check it is marked some other way",
    )
    sample_mail = sorted({m for t in text.values() for m in re.findall(r"[\w.+-]+@example\.(?:com|org|net)", t)})
    for path in pages:
        raw = path.read_text(encoding="utf-8", errors="replace")
        sample_mail += [m for m in re.findall(r"[\w.+-]+@example\.(?:com|org|net)", raw) if m not in sample_mail]
    add("Sample addresses", "Warn" if sample_mail else "Pass", f"Replace before go-live: {short(sorted(set(sample_mail)))}" if sample_mail else "No example.com addresses")

    # secrets
    leaks = []
    for path in walk_files(root):
        if path.name.startswith(".env"):
            leaks.append(f"{rel(path, root)} (an .env file)")
            continue
        if path.suffix.lower() in TEXT_SUFFIXES:
            body = path.read_text(encoding="utf-8", errors="replace")
            for label, pattern in SECRET_PATTERNS:
                if pattern.search(body):
                    leaks.append(f"{rel(path, root)} ({label})")
    add("No secrets in files", "Fail" if leaks else "Pass", f"Found: {short(leaks)}" if leaks else "No keys, tokens or .env files found")
    return pages


# ---------------------------------------------------------------- browser checks

BROWSER_JS = r"""
() => {
  const parse = c => {
    const m = c && c.match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);
    return {r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1};
  };
  const blend = (f, b) => ({r: f.r*f.a + b.r*(1-f.a), g: f.g*f.a + b.g*(1-f.a), b: f.b*f.a + b.b*(1-f.a), a: 1});
  const lum = c => {
    const f = v => { v /= 255; return v <= 0.03928 ? v/12.92 : Math.pow((v+0.055)/1.055, 2.4); };
    return 0.2126*f(c.r) + 0.7152*f(c.g) + 0.0722*f(c.b);
  };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05); };
  const bgOf = el => {
    const layers = [];
    for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.backgroundImage !== 'none') return null;
      const c = parse(cs.backgroundColor);
      if (c && c.a > 0) { layers.push(c); if (c.a === 1) break; }
    }
    let base = {r: 255, g: 255, b: 255, a: 1};
    for (const l of layers.reverse()) base = blend(l, base);
    return base;
  };
  const sel = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') +
    (el.classList.length ? '.' + el.classList[0] : '');
  let checked = 0, unknown = 0, lowest = null;
  const failures = [];
  for (const el of document.body.querySelectorAll('*')) {
    if (['SCRIPT','STYLE','NOSCRIPT','SVG','PATH'].includes(el.tagName.toUpperCase())) continue;
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (!own) continue;
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0 || cs.visibility === 'hidden' || cs.display === 'none') continue;
    if (r.right < 0 || r.bottom < 0) continue;
    const bg = bgOf(el);
    if (!bg) { unknown++; continue; }
    let fg = parse(cs.color);
    if (!fg) { unknown++; continue; }
    fg = blend(fg, bg);
    const size = parseFloat(cs.fontSize), weight = parseInt(cs.fontWeight) || 400;
    const large = size >= 24 || (size >= 18.66 && weight >= 700);
    const need = large ? 3 : 4.5;
    const got = ratio(fg, bg);
    checked++;
    if (!lowest || got < lowest.ratio) lowest = {ratio: got, sel: sel(el)};
    if (got < need) failures.push({sel: sel(el), ratio: Math.round(got*100)/100, need, text: el.textContent.trim().slice(0, 30)});
  }
  const ids = new Set([...document.querySelectorAll('[id]')].map(e => e.id));
  return {
    scrollWidth: document.documentElement.scrollWidth,
    innerWidth: window.innerWidth,
    checked, unknown, lowest, failures
  };
}
"""


def browser_checks(root: Path, pages: dict[Path, Page], chrome: str | None, shots: Path | None, results: list) -> None:
    add = lambda check, status, evidence: results.append((check, status, evidence))  # noqa: E731
    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except ImportError:
        reason = "Playwright is not installed (pip install playwright)"
        for name in ("No horizontal scrolling", "Browser console errors", "Text contrast"):
            add(name, "Skipped", reason)
        return

    page_list = list(pages)[:10]
    scroll_bad, console_bad = [], []
    contrast_bad, contrast_checked, contrast_unknown = [], 0, 0
    lowest = None
    try:
        with sync_playwright() as p:
            launch_args = ["--no-sandbox"] if hasattr(os, "geteuid") and os.geteuid() == 0 else []
            kwargs = {"args": launch_args}
            if chrome:
                kwargs["executable_path"] = chrome
            browser = p.chromium.launch(**kwargs)
            for width, height in WIDTHS:
                context = browser.new_context(viewport={"width": width, "height": height})
                for path in page_list:
                    page = context.new_page()
                    errors: list[str] = []
                    page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
                    page.on("console", lambda m, errors=errors: errors.append(m.text) if m.type == "error" else None)
                    page.goto(path.resolve().as_uri())
                    page.wait_for_timeout(250)
                    data = page.evaluate(BROWSER_JS)
                    label = f"{rel(path, root)} at {width}px"
                    if data["scrollWidth"] > data["innerWidth"] + 1:
                        scroll_bad.append(f"{label} ({data['scrollWidth']}px wide)")
                    if errors:
                        console_bad.append(f"{label}: {errors[0][:80]}")
                    contrast_checked += data["checked"]
                    contrast_unknown += data["unknown"]
                    for f in data["failures"]:
                        contrast_bad.append(f"{label}: {f['sel']} \"{f['text']}\" {f['ratio']} to 1 (needs {f['need']})")
                    if data["lowest"] and (lowest is None or data["lowest"]["ratio"] < lowest["ratio"]):
                        lowest = data["lowest"]
                    if shots:
                        shots.mkdir(parents=True, exist_ok=True)
                        page.screenshot(path=str(shots / f"{path.stem}-{width}.png"), full_page=True)
                    page.close()
                context.close()
            browser.close()
    except Exception as exc:  # browser missing, launch failure, page crash
        reason = f"Browser could not run: {str(exc).splitlines()[0][:120]}"
        for name in ("No horizontal scrolling", "Browser console errors", "Text contrast"):
            add(name, "Skipped", reason)
        return

    widths = " and ".join(f"{w}px" for w, _ in WIDTHS)
    n = len(page_list)
    add("No horizontal scrolling", "Fail" if scroll_bad else "Pass", f"Too wide: {short(scroll_bad)}" if scroll_bad else f"{n} page(s) fit the window at {widths}")
    add("Browser console errors", "Fail" if console_bad else "Pass", f"{short(console_bad, 2)}" if console_bad else f"None at {widths}")
    note = f"; {contrast_unknown} text element(s) over images or gradients were not measured" if contrast_unknown else ""
    if contrast_bad:
        add("Text contrast (4.5 to 1, 3 to 1 for large text)", "Fail", f"{short(contrast_bad, 3)}{note}")
    else:
        low = f"lowest {lowest['ratio']:.2f} to 1 ({lowest['sel']})" if lowest else "no text measured"
        add("Text contrast (4.5 to 1, 3 to 1 for large text)", "Pass", f"{contrast_checked} text element(s) measured, {low}{note}")
    if len(pages) > len(page_list):
        add("Pages opened in the browser", "Warn", f"Only the first {len(page_list)} of {len(pages)} pages were opened")


# ---------------------------------------------------------------- output

NOT_CHECKED = [
    "Real phones, and browsers other than Chrome",
    "Screen readers and keyboard-only use",
    "Whether the form actually delivers messages",
    "Page speed on a real host",
    "Whether the wording, prices and facts are correct",
]


def render(results: list) -> str:
    lines = ["| Check | Result | Evidence |", "| --- | --- | --- |"]
    for check, status, evidence in results:
        lines.append(f"| {check} | {status} | {evidence.replace('|', '/')} |")
    counts = {s: sum(1 for _, st, _ in results if st == s) for s in ("Pass", "Fail", "Warn", "Info", "Skipped", "N/A")}
    lines += ["", "Totals: " + ", ".join(f"{n} {s}" for s, n in counts.items() if n), "", "Not checked automatically:"]
    lines += [f"- {item}" for item in NOT_CHECKED]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check a client site. Exits 1 if any check fails.")
    parser.add_argument("site", help="Folder with the site, for example projects/maple-lane-cafe/site")
    parser.add_argument("--chrome", help="Path to Chrome or Chromium (default: look for one)")
    parser.add_argument("--no-browser", action="store_true", help="Skip the browser checks")
    parser.add_argument("--screenshots", help="Folder to save full-page screenshots at each width")
    args = parser.parse_args()

    root = Path(args.site)
    if not root.is_dir():
        print(f"Site folder not found: {args.site}", file=sys.stderr)
        return 2
    root = root.resolve()

    results: list = []
    pages = static_checks(root, results)
    if args.no_browser:
        for name in ("No horizontal scrolling", "Browser console errors", "Text contrast"):
            results.append((name, "Skipped", "Run with --no-browser"))
    elif pages:
        browser_checks(root, pages, find_chrome(args.chrome), Path(args.screenshots) if args.screenshots else None, results)

    print(f"Site check: {args.site}\n")
    print(render(results))
    return 1 if any(status == "Fail" for _, status, _ in results) else 0


if __name__ == "__main__":
    sys.exit(main())

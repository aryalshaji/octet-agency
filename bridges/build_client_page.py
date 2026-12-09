#!/usr/bin/env python3
"""Make or refresh a client's project page.

    python bridges/build_client_page.py <project-slug>
    python bridges/build_client_page.py --all

The page shows the client how far their project has come, a demo copy of their website,
and a box for feedback. It is written to docs/clients/<project-code>/ and published with
GitHub Pages. Every employee runs this command after it updates STATUS.md.

What goes on the page:
  - the six stages in plain words, taken from the State column of STATUS.md
  - the demo: a copy of site/ with a "DEMO" banner and watermark on every page
  - "What we still need from you", if the project has a NEEDED.md
  - a feedback box that prepares an email to the owner

What never goes on the page: STATUS.md notes, test reports, dist/ (the final files),
the handover files, or the client's email address.

The page is unlisted and not password-protected. Anyone who has the link can open it.
Because the repository is public, a client's site/ folder is public too. For real clients,
use a private repository.
"""
from __future__ import annotations

import argparse
import html
import os
import re
import secrets
import shutil
import sys
from pathlib import Path

from common import ROOT, load_env
from projects import PROJECTS_DIR, parse_status, scan_projects

OUT_DIR = ROOT / "docs" / "clients"
CODE_ALPHABET = "abcdefghjkmnpqrstuvwxyz23456789"
CLIENT_STAGES = [
    "We read your request",
    "We plan your website",
    "We build your website",
    "We check it carefully",
    "We prepare it to go live",
    "Handover after payment",
]
MAX_NEEDED = 20
MAX_COPY_BYTES = 25 * 1024 * 1024

BANNER = (
    '<div style="position:sticky;top:0;z-index:2147483647;background:#101C1A;color:#fff;'
    "font:600 14px/1.4 system-ui,sans-serif;padding:9px 14px;text-align:center\">"
    "DEMO preview by Octet for {name}. This is not the final website.</div>"
)
WATERMARK = (
    "<style>body::after{content:\"DEMO\";position:fixed;inset:0;display:grid;place-items:center;"
    "font:900 22vw/1 system-ui,sans-serif;color:rgba(0,0,0,.06);transform:rotate(-20deg);"
    "pointer-events:none;z-index:2147483646}</style>"
)
NOINDEX = '<meta name="robots" content="noindex,nofollow">'


def slug_exists(slug: str) -> bool:
    return (PROJECTS_DIR / slug / "STATUS.md").is_file()


def project_code(slug: str) -> str:
    """Return the project's code, creating CLIENT.md with a new random code the first time."""
    client_file = PROJECTS_DIR / slug / "CLIENT.md"
    if client_file.exists():
        match = re.search(r"Project code:\s*([a-z0-9-]+)", client_file.read_text(encoding="utf-8"))
        if match:
            return match.group(1)
    code = f"{slug[:20].strip('-')}-" + "".join(secrets.choice(CODE_ALPHABET) for _ in range(6))
    client_file.write_text(
        f"# Client page: {slug}\n\n"
        f"Project code: {code}\n\n"
        "The client opens their project page with this code. Send the link to the client yourself.\n"
        "Do not put the client's email address in this file.\n",
        encoding="utf-8",
    )
    return code


def client_state(index: int, state: str) -> tuple[str, str]:
    """Return (label, css class) for one stage, in words a client understands."""
    if state == "Done":
        return "Done", "done"
    if state == "In progress":
        return "In progress", "now"
    if state == "Needs approval":
        if index == 5:
            return "Ready. Waiting for payment and final approval", "wait"
        return "Being reviewed", "now"
    if state == "Blocked":
        return "Being fixed", "now"
    return "Not started", "todo"


def needed_items(slug: str) -> list[str]:
    path = PROJECTS_DIR / slug / "NEEDED.md"
    if not path.is_file():
        return []
    items = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"\s*[-*]\s+(.*\S)", line)
        if match:
            items.append(match.group(1)[:200])
    return items[:MAX_NEEDED]


def inject_demo(text: str, name: str) -> str:
    """Add the banner, the watermark and noindex to one HTML page."""
    banner = BANNER.format(name=html.escape(name))
    head_add = NOINDEX + WATERMARK
    if re.search(r"</head>", text, flags=re.I):
        text = re.sub(r"</head>", lambda m: head_add + m.group(0), text, count=1, flags=re.I)
    else:
        text = head_add + text
    if re.search(r"<body[^>]*>", text, flags=re.I):
        text = re.sub(r"<body[^>]*>", lambda m: m.group(0) + banner, text, count=1, flags=re.I)
    else:
        text = banner + text
    return text


def build_demo(slug: str, name: str, target: Path) -> bool:
    """Copy site/ to target with the demo banner on every page. Return True if a demo was made."""
    if target.exists():
        shutil.rmtree(target)
    source = PROJECTS_DIR / slug / "site"
    if not source.is_dir() or not any(source.rglob("*.html")):
        return False
    total = 0
    for path in source.rglob("*"):
        if path.is_symlink() or not path.is_file() or any(part.startswith(".") for part in path.relative_to(source).parts):
            continue
        total += path.stat().st_size
        if total > MAX_COPY_BYTES:
            raise SystemExit(f"site/ for {slug} is larger than 25 MB. Remove large files and run again.")
        destination = target / path.relative_to(source)
        destination.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix.lower() in (".html", ".htm"):
            destination.write_text(inject_demo(path.read_text(encoding="utf-8", errors="replace"), name), encoding="utf-8")
        else:
            shutil.copy2(path, destination)
    return (target / "index.html").exists()


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>__NAME__: your project with Octet</title>
<style>
  :root{--bg:#F5F1E8;--surface:#FFFDF8;--ink:#1E1B16;--muted:#6B6458;--line:#E2DBCC;--accent:#0E7C66;--orange:#F47230;--serif:Georgia,"Times New Roman",serif;--sans:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 var(--sans)}
  .wrap{width:min(860px,100% - 32px);margin:0 auto}
  header{background:#101C1A;color:#fff;padding:14px 0}
  header .wrap{display:flex;justify-content:space-between;align-items:center;gap:12px}
  .brand{font:700 22px/1 var(--serif)}
  .code{font:500 13px/1.2 ui-monospace,Menlo,Consolas,monospace;color:#9FC4B8}
  h1{font:700 clamp(28px,5vw,40px)/1.15 var(--serif);margin:36px 0 8px}
  h2{font:700 24px/1.2 var(--serif);margin:0 0 12px}
  .lead{color:var(--muted);margin:0 0 28px;font-size:18px}
  section{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:22px;margin:0 0 20px}
  ol.stages{list-style:none;margin:0;padding:0}
  ol.stages li{display:grid;grid-template-columns:30px 1fr;gap:12px;padding:11px 0;border-top:1px solid var(--line);align-items:start}
  ol.stages li:first-child{border-top:0}
  .dot{width:24px;height:24px;border-radius:50%;border:2px solid #AEB6B1;margin-top:3px;position:relative}
  .done .dot{background:var(--accent);border-color:var(--accent)}
  .done .dot::after{content:"";position:absolute;left:7px;top:3px;width:5px;height:10px;border:solid #fff;border-width:0 2px 2px 0;transform:rotate(45deg)}
  .now .dot{border-color:var(--orange);background:radial-gradient(circle,var(--orange) 0 45%,transparent 50%)}
  .wait .dot{border-color:var(--orange);border-style:dashed}
  .stages b{display:block}
  .stages span.s{color:var(--muted);font-size:15px}
  .btn{display:inline-block;background:var(--accent);color:#fff;text-decoration:none;font-weight:600;padding:11px 20px;border-radius:9px;border:0;font:600 16px/1.2 var(--sans);cursor:pointer}
  .btn.line{background:transparent;color:var(--accent);border:2px solid var(--accent);padding:9px 18px}
  .note{color:var(--muted);font-size:15px;margin:12px 0 0}
  ul.needed{margin:0;padding-left:20px}
  label{display:block;font-weight:600;font-size:14px;margin:0 0 5px}
  textarea,input{width:100%;font:inherit;font-size:16px;padding:9px 11px;border:1px solid var(--line);border-radius:8px;background:#fff;color:var(--ink)}
  textarea{min-height:130px;resize:vertical}
  .row{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px;align-items:center}
  [hidden]{display:none!important}
  a{color:var(--accent)}
  a:focus-visible,button:focus-visible,textarea:focus-visible,input:focus-visible{outline:3px solid var(--orange);outline-offset:2px}
  footer{color:var(--muted);font-size:14px;padding:6px 0 40px}
</style>
</head>
<body>
<header><div class="wrap"><span class="brand">Octet</span><span class="code">Project __CODE__</span></div></header>
<main class="wrap">
  <h1>__NAME__</h1>
  <p class="lead">__HEADLINE__</p>

  <section aria-labelledby="h-progress">
    <h2 id="h-progress">Where your project is</h2>
    <ol class="stages">
__STAGES__
    </ol>
  </section>

  <section aria-labelledby="h-demo">
    <h2 id="h-demo">Your demo website</h2>
__DEMO__
  </section>
__NEEDED__
  <section aria-labelledby="h-feedback">
    <h2 id="h-feedback">Your feedback</h2>
    <p class="note" style="margin-top:0">Tell us what you would like to change: words, photos, colours, the order of things. We will update your demo and you can look again.</p>
    <form id="fb" data-email="__EMAIL__" data-code="__CODE__" data-name="__NAME__">
      <label for="fb-text" style="margin-top:14px">Your suggestions</label>
      <textarea id="fb-text" required maxlength="1500"></textarea>
      <div class="row"><button class="btn" type="submit">Prepare my feedback</button></div>
    </form>
    <div id="fb-out" hidden>
      <p><b>Your feedback is ready.</b> It has not been sent yet. Send it from your own email.</p>
      <div class="row">
        <a class="btn" id="fb-open" href="#">Open in my email app</a>
        <button class="btn line" type="button" id="fb-copy">Copy the text</button>
        <button class="btn line" type="button" id="fb-edit">Change it</button>
      </div>
      <p class="note">No email app? Copy the text and send it from Gmail or another mail service to <a id="fb-addr" href="#"></a>.</p>
      <label for="fb-preview" style="margin-top:14px">Your message</label>
      <textarea id="fb-preview" readonly></textarea>
    </div>
  </section>

  <section aria-labelledby="h-final">
    <h2 id="h-final">The final website</h2>
    <p style="margin:0">When you are happy with the demo and the payment is received, the owner checks everything once more and sends you the final website with a short guide. The demo on this page is not the final version.</p>
  </section>
</main>
<footer class="wrap">Octet is a student project (Riga Nordic University). Only people who have this link can open this page, but it has no password, so please do not share the link.</footer>
<script>
(function(){
  var form=document.getElementById('fb'),out=document.getElementById('fb-out');
  if(!form)return;
  var email=form.getAttribute('data-email'),code=form.getAttribute('data-code'),name=form.getAttribute('data-name');
  var addr=document.getElementById('fb-addr');
  if(email){addr.href='mailto:'+email;addr.textContent=email;}else{addr.parentNode.hidden=true;}
  function clean(s){return String(s).replace(/\\r\\n?/g,'\\n').replace(/[\\u0000-\\u0008\\u000b\\u000c\\u000e-\\u001f\\u007f]/g,'').trim().slice(0,1500);}
  function body(t){return 'Hello Octet,\\n\\nFeedback for my project '+code+' ('+name+'):\\n\\n'+t+'\\n';}
  var current='';
  form.addEventListener('submit',function(e){
    e.preventDefault();
    var t=clean(document.getElementById('fb-text').value);
    if(!t)return;
    current=body(t);
    var subject='Feedback: '+code;
    document.getElementById('fb-open').href='mailto:'+email+'?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent(current.replace(/\\n/g,'\\r\\n'));
    document.getElementById('fb-preview').value='To: '+email+'\\nSubject: '+subject+'\\n\\n'+current;
    form.hidden=true;out.hidden=false;
  });
  document.getElementById('fb-copy').addEventListener('click',function(){
    var ta=document.getElementById('fb-preview');
    try{navigator.clipboard.writeText(ta.value);}catch(e){ta.select();document.execCommand('copy');}
    this.textContent='Copied';
  });
  document.getElementById('fb-edit').addEventListener('click',function(){out.hidden=true;form.hidden=false;document.getElementById('fb-text').focus();});
})();
</script>
</body>
</html>
"""


def render_page(slug: str, code: str, title: str, stages: list[dict], has_demo: bool, email: str) -> str:
    name = html.escape(title)
    items, headline = [], None
    for index, label in enumerate(CLIENT_STAGES):
        state = stages[index]["state"] if index < len(stages) else "Not started"
        text, css = client_state(index, state)
        if headline is None and css != "done":
            headline = f"Right now: {label.lower()}." if css != "wait" else "Your website is ready. The last step is payment and the owner's final approval."
        items.append(
            f'      <li class="{css}"><span class="dot" aria-hidden="true"></span>'
            f"<div><b>{index + 1}. {html.escape(label)}</b><span class=\"s\">{html.escape(text)}</span></div></li>"
        )
    if headline is None:
        headline = "Your final website has been delivered. Thank you!"
    if has_demo:
        demo = (
            '    <p style="margin:0 0 14px">This is a copy of your website as it looks today. It has a DEMO banner on every page. '
            "It changes as we work, so come back to see updates.</p>\n"
            '    <a class="btn" href="demo/" target="_blank" rel="noopener">Open your demo website</a>'
        )
    else:
        demo = '    <p style="margin:0">Your demo will appear here as soon as the first version is built.</p>'
    needed = needed_items(slug)
    needed_html = ""
    if needed:
        lis = "\n".join(f"      <li>{html.escape(item)}</li>" for item in needed)
        needed_html = (
            '\n  <section aria-labelledby="h-needed">\n    <h2 id="h-needed">What we still need from you</h2>\n'
            f'    <ul class="needed">\n{lis}\n    </ul>\n  </section>\n'
        )
    page = PAGE
    for token, value in {
        "__NAME__": name,
        "__CODE__": html.escape(code),
        "__HEADLINE__": html.escape(headline),
        "__STAGES__": "\n".join(items),
        "__DEMO__": demo,
        "__NEEDED__": needed_html,
        "__EMAIL__": html.escape(email, quote=True),
    }.items():
        page = page.replace(token, value)
    return page


def build(slug: str) -> Path:
    if not slug_exists(slug):
        raise SystemExit(f"No project '{slug}'. Run: python bridges/projects.py")
    project = parse_status(PROJECTS_DIR / slug / "STATUS.md")
    if not project:
        raise SystemExit(f"projects/{slug}/STATUS.md has no stage table.")
    email = os.environ.get("PUBLIC_CONTACT_EMAIL", "").strip()
    if not email or "@" not in email:
        raise SystemExit("Set PUBLIC_CONTACT_EMAIL in bridges/.env. It is shown on the client's page for feedback.")
    code = project_code(slug)
    target = OUT_DIR / code
    target.mkdir(parents=True, exist_ok=True)
    title = project["title"] or slug
    has_demo = build_demo(slug, title, target / "demo")
    (target / "index.html").write_text(render_page(slug, code, title, project["stages"], has_demo, email), encoding="utf-8")
    base = os.environ.get("PUBLIC_SITE_BASE", "").strip().rstrip("/")
    print(f"Client page for {slug}: docs/clients/{code}/index.html" + (" (demo included)" if has_demo else " (no demo yet)"))
    if base:
        print(f"Link for the client, once it is pushed and GitHub Pages is on: {base}/clients/{code}/")
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description="Make or refresh a client's project page.")
    parser.add_argument("slug", nargs="?", help="Project folder name under projects/")
    parser.add_argument("--all", action="store_true", help="Refresh the page of every project")
    args = parser.parse_args()
    load_env()
    if args.all:
        for project in scan_projects():
            build(project["slug"])
    elif args.slug:
        build(args.slug)
    else:
        parser.error("Give a project slug, or use --all")


if __name__ == "__main__":
    sys.exit(main())

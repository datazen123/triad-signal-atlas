"""Builds the Cloudflare Pages demo from this repository's own site/index.html.

    python demo-cloudflare/build.py OUT_DIR [--src site/index.html] [--banner TEXT] [--banner-link URL] [--link-text TEXT]

Banner settings can also come from DEMO_BANNER, DEMO_BANNER_LINK and DEMO_BANNER_LINK_TEXT.
The demo moves the powers web and channels ahead of the Peace Lab, adds a banner, swaps the canonical
link for noindex, and writes Cloudflare _headers. Mobile fixes now live in template/atlas.html.
Deploy by hand (no credentials are stored in this repository):
    npx wrangler pages deploy OUT_DIR --project-name <project>
"""
import argparse
import html
import os
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--src", default=str(ROOT / "site" / "index.html"))
ap.add_argument("--banner", default=os.environ.get("DEMO_BANNER") or "Demo · under construction. Data and methods are still being checked.")
ap.add_argument("--banner-link", default=os.environ.get("DEMO_BANNER_LINK") or "https://idea-trail.pages.dev")
ap.add_argument("--link-text", default=os.environ.get("DEMO_BANNER_LINK_TEXT") or "Idea Trail ↗")
args = ap.parse_args()

out = pathlib.Path(args.out)
out.mkdir(parents=True, exist_ok=True)
h = pathlib.Path(args.src).read_text(encoding="utf-8")


def grab(id_):
    global h
    m = re.search(r'  <section id="%s".*?</section>\n\n?' % id_, h, re.S)
    if not m:
        raise SystemExit(f"section {id_} not found in {args.src}")
    h = h[:m.start()] + h[m.end():]
    return m.group(0)


web, ch = grab("sec-web"), grab("sec-ch")
i = h.index('  <section id="sec-peace"')
h = h[:i] + web + "\n" + ch + "\n" + h[i:]
# nav order: powers web and channels first
old_nav = '<a href="#sec-peace">Peace Lab</a><a href="#sec-sky">Sources</a><a href="#sec-ch">Channels</a><a href="#sec-web">Powers web</a>'
if old_nav in h:
    h = h.replace(old_nav, '<a href="#sec-web">Powers web</a><a href="#sec-ch">Channels</a><a href="#sec-peace">Peace Lab</a><a href="#sec-sky">Sources</a>')
h = re.sub(r'<link rel="canonical" href="[^"]*">', '<meta name="robots" content="noindex">', h, count=1)
css = """<style id="demo-css">
.demo-banner{position:sticky;top:0;z-index:1000;display:block;margin:0;padding:6px 12px;font:600 12px/1.35 system-ui,sans-serif;text-align:center;background:#f5c542;color:#1a1300;text-decoration:none;min-height:24px}
.demo-banner u{white-space:nowrap}
</style>
</head>"""
h = h.replace("</head>", css, 1)
e = html.escape
link = f' <u>{e(args.link_text)}</u>' if args.link_text else ""
tag = (f'<a class="demo-banner" href="{e(args.banner_link)}" role="note">{e(args.banner)}{link}</a>' if args.banner_link
       else f'<p class="demo-banner" role="note">{e(args.banner)}</p>')
h = h.replace("<body>", "<body>\n" + tag, 1)
(out / "index.html").write_text(h, encoding="utf-8")
og = ROOT / "site" / "og.png"
if og.exists():
    (out / "og.png").write_bytes(og.read_bytes())
(out / "_headers").write_text("""/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  Cross-Origin-Opener-Policy: same-origin
  X-Robots-Tag: noindex
  Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'none'
""")
print("ok", out / "index.html", len(h))

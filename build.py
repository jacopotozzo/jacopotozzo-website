#!/usr/bin/env python
"""Build the static personal site.

Reads plain text content from content/*.yaml, renders the Jinja2 templates in
templates/, and writes a self-contained static site to docs/.

    python build.py            # build into docs/
    python build.py --serve    # build, then serve docs/ at http://localhost:8000

Nothing else is needed: the output is HTML + CSS and can be uploaded anywhere.
"""

import argparse
import html
import re
import shutil
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
TEMPLATES = ROOT / "templates"
STATIC = ROOT / "static"
OUT = ROOT / "docs"
# Extra folders copied verbatim into the built site, if they exist and are not empty.
ASSET_DIRS = ["papers", "figures"]

LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
STRONG_RE = re.compile(r"\*\*([^*]+)\*\*")
EM_RE = re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)")


def fmt(text):
    """Escape HTML, then apply a small inline subset: **bold**, *italic*, [text](url)."""
    if text is None:
        return Markup("")
    out = html.escape(str(text).strip())
    out = re.sub(r"\s*\n\s*", " ", out)
    out = LINK_RE.sub(r'<a href="\2">\1</a>', out)
    out = STRONG_RE.sub(r"<strong>\1</strong>", out)
    out = EM_RE.sub(r"<em>\1</em>", out)
    return Markup(out)


def load(name):
    path = CONTENT / name
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


LINKS_FILE = ROOT / "papers" / "links.yaml"

ITEM_FIELDS = ("title", "authors", "year", "status", "outlet", "kind",
               "abstract", "note", "links", "featured", "badge")
CV_FIELDS = ("period", "title", "place", "detail")


def load_link_repository():
    """Named links kept in papers/links.yaml, reusable from any content file."""
    if not LINKS_FILE.is_file():
        return {}
    with LINKS_FILE.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


# One icon per kind of destination; the three working-paper labels share the
# document icon. A link can override it with its own "icon:" field, and a label
# that is not listed here gets no icon.
LINK_ICONS = {
    "draft": "doc", "boi wp": "doc", "ssrn wp": "doc", "wp": "doc",
    "published": "journal", "journal": "journal",
    "voxeu": "news", "article": "news", "media coverage": "news", "press": "news",
    "lavoce": "news", "lavoce.info": "news",
    "slides": "slides", "video": "video", "talk": "video",
    "code": "code", "replication": "code", "data": "data",
}


def icon_for(label):
    return LINK_ICONS.get(str(label or "").strip().lower())


def resolve_links(item, repository):
    """Turn {ref: key} entries into real {label, url} links."""
    resolved = []
    for link in item.get("links") or []:
        key = link.get("ref")
        if key is None:
            link.setdefault("icon", icon_for(link.get("label")))
            resolved.append(link)
            continue
        if key not in repository:
            raise SystemExit(
                f"Unknown link ref '{key}' on '{item.get('title')}'. "
                f"Add it to {LINKS_FILE.relative_to(ROOT)} or fix the spelling."
            )
        entry = dict(repository[key])
        entry.update({k: v for k, v in link.items() if k != "ref"})
        entry.setdefault("icon", icon_for(entry.get("label")))
        resolved.append(entry)
    return resolved or None


def link_coauthors(text, pages):
    """Turn a co-author's name into a link to their page, wherever it appears.

    The map lives under "coauthors" in content/site.yaml, so a name and its
    address are written once and used on every page. A name already written as
    a link in the content file is left alone.
    """
    if not text or not pages:
        return text
    out = str(text)
    for name, url in pages.items():
        out = re.sub(rf"(?<!\[){re.escape(str(name))}(?!\])",
                     f"[{name}]({url})", out, count=1)
    return out


def decorate(data, repository=None, coauthors=None):
    """Fill optional fields and add derived ones (meta line, primary link)."""
    repository = repository or {}
    data.setdefault("page_title", "")
    data.setdefault("intro", "")
    for group in data.get("groups") or []:
        for item in group.get("items") or []:
            for field in ITEM_FIELDS:
                item.setdefault(field, None)
            item["links"] = resolve_links(item, repository)
            item["authors"] = link_coauthors(item["authors"], coauthors)
            bits = [item[k] for k in ("authors", "year", "status", "outlet", "kind")]
            item["meta"] = " · ".join(str(b).strip() for b in bits if b)
            item["primary_link"] = item["links"][0]["url"] if item["links"] else None
            item["slug"] = re.sub(r"[^a-z0-9]+", "-",
                                  str(item["title"]).lower()).strip("-")[:48]
    return data


def decorate_cv(data):
    data.setdefault("page_title", "CV")
    data.setdefault("intro", "")
    data.setdefault("pdf", None)
    data.setdefault("contact", [])
    for section in data.get("sections") or []:
        for entry in section.get("entries") or []:
            for field in CV_FIELDS:
                entry.setdefault(field, None)
    return data


def decorate_site(site):
    for field in ("name", "tagline", "domain", "footer_note"):
        site.setdefault(field, "")
    site.setdefault("photo", None)
    site.setdefault("photo_alt", site.get("name", ""))
    site.setdefault("home_papers", {})
    site.setdefault("subtitle", [])
    site.setdefault("intro", [])
    site.setdefault("links", [])
    site.setdefault("nav", [])
    site.setdefault("redirects", {})
    site.setdefault("contact", {}) or {}
    site["contact"] = site["contact"] or {}
    site["contact"].setdefault("email", "")
    site["contact"].setdefault("city", "")
    return site


def home_papers(site, research):
    """Items shown on the home page: those flagged featured in research.yaml."""
    cfg = site.get("home_papers") or {}
    items = [it
             for group in (research.get("groups") or [])
             for it in (group.get("items") or [])
             if it.get("featured")]
    return {"title": cfg.get("title", "Papers"), "items": items}


def photo_src(site):
    """Return the photo path if the file is actually there, else None."""
    path = site.get("photo")
    if path and (ROOT / path).is_file():
        return path
    return None


def copy_assets():
    junk = shutil.ignore_patterns(".DS_Store", "._*", ".git*", "links.yaml")
    shutil.copytree(STATIC, OUT, dirs_exist_ok=True, ignore=junk)
    for name in ASSET_DIRS:
        src = ROOT / name
        if src.is_dir() and any(src.iterdir()):
            shutil.copytree(src, OUT / name, dirs_exist_ok=True, ignore=junk)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--serve", action="store_true", help="serve docs/ after building")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()

    site = decorate_site(load("site.yaml"))
    repository = load_link_repository()
    coauthors = site.get("coauthors") or {}
    research = decorate(load("research.yaml"), repository, coauthors)
    policy = decorate(load("policy.yaml"), repository, coauthors)
    cv = decorate_cv(load("cv.yaml"))

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES)),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["fmt"] = fmt
    # Cache-busting token so browsers pick up stylesheet changes immediately.
    css_version = int((STATIC / "style.css").stat().st_mtime)
    js_version = int((STATIC / "site.js").stat().st_mtime)
    icon_version = int((STATIC / "favicon.svg").stat().st_mtime)

    pages = [
        ("index.html", "index.html", {"page": "index", "page_title": None,
                                      "papers": home_papers(site, research),
                                      "photo": photo_src(site)}),
        ("research.html", "items.html", {"page": "research",
                                         "page_title": research.get("page_title", "Research"),
                                         "data": research}),
        ("policy.html", "items.html", {"page": "policy",
                                       "page_title": policy.get("page_title", "Policy"),
                                       "data": policy}),
        ("cv.html", "cv.html", {"page": "cv",
                                "page_title": cv.get("page_title", "CV"),
                                "data": cv}),
        ("404.html", "404.html", {"page": "404",
                                  "page_title": "Page not found"}),
    ]

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    for filename, template, ctx in pages:
        rendered = env.get_template(template).render(site=site, css_version=css_version, js_version=js_version, icon_version=icon_version, **ctx)
        (OUT / filename).write_text(rendered, encoding="utf-8")
        print(f"wrote docs/{filename}")

    copy_assets()

    # Addresses from the old Google Sites version that search engines still
    # index. Each becomes a small page that forwards to its replacement.
    redirect_template = env.get_template("redirect.html")
    for old, new in (site.get("redirects") or {}).items():
        target = "/" + str(new).lstrip("/")
        out = OUT / str(old).strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(redirect_template.render(site=site, target=target),
                       encoding="utf-8")
        print(f"wrote docs/{old}/index.html -> {target}")

    # Needed only by GitHub Pages; harmless elsewhere.
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    if site.get("domain"):
        (OUT / "CNAME").write_text(site["domain"] + "\n", encoding="utf-8")
    print(f"done — open {OUT / 'index.html'}")

    if args.serve:
        import functools
        import http.server
        import socketserver

        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        with socketserver.TCPServer(("", args.port), handler) as httpd:
            print(f"serving http://localhost:{args.port} — ctrl-c to stop")
            httpd.serve_forever()


if __name__ == "__main__":
    main()

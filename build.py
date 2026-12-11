#!/usr/bin/env python3
"""Builds the website from the Markdown files in content/ into _site/.

You never need to run this yourself: GitHub runs it automatically every
time you add or change a file. To build on your own computer:
    pip install -r requirements.txt
    python build.py
"""
import datetime as dt
import html
import math
import re
import shutil
import sys
from pathlib import Path
from xml.sax.saxutils import escape

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
OUT = ROOT / "_site"

# --explicit-index writes links as folder/index.html (used for offline previews)
EXPLICIT_INDEX = "--explicit-index" in sys.argv

config = yaml.safe_load((ROOT / "site.yml").read_text(encoding="utf-8"))
SITE_URL = str(config.get("url", "")).rstrip("/")
BUILD_ID = dt.datetime.now().strftime("%Y%m%d%H%M")

env = Environment(
    loader=FileSystemLoader(ROOT / "templates"),
    autoescape=select_autoescape(["html"]),
)


def to_date(value):
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    text = str(value).strip()
    for fmt in ("%Y-%m-%d", "%Y-%m"):
        try:
            return dt.datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"Could not read date '{value}'. Use the form 2026-12-15.")


def read_markdown(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not match:
        raise ValueError(f"{path.name}: the file must start with a --- block (see _template.md)")
    meta = yaml.safe_load(match.group(1)) or {}
    body = match.group(2)
    return meta, body


def render_body(body):
    out = markdown.markdown(body, extensions=["extra", "smarty", "sane_lists"])
    # Paragraphs that start with "Source:" or "Sources:" get a quieter style.
    out = re.sub(r"<p>(Sources?:)", r'<p class="sources"><strong>\1</strong>', out)
    # Long links in source notes should wrap on phones.
    out = out.replace("<a href=", '<a rel="noopener" href=')
    return out


def slug_from(path):
    name = path.stem
    name = re.sub(r"^\d{4}-\d{2}(-\d{2})?-", "", name)
    return re.sub(r"[^a-z0-9-]+", "-", name.lower()).strip("-")


def word_count(text):
    return len(re.findall(r"\w+", text))


def strip_tags(text):
    return html.unescape(re.sub(r"<[^>]+>", "", text))


def load(kind):
    items = []
    for path in sorted((CONTENT / kind).glob("*.md")):
        if path.name.startswith("_"):
            continue  # templates and drafts
        meta, body = read_markdown(path)
        if meta.get("draft"):
            continue
        item = dict(meta)
        item["slug"] = meta.get("slug") or slug_from(path)
        item["date"] = to_date(meta["date"])
        item["body_html"] = render_body(body)
        words = word_count(body)
        item["read_minutes"] = max(1, math.ceil(words / 220))
        item["kind"] = kind
        items.append(item)
    items.sort(key=lambda i: (i["date"], str(i.get("linkedin_id", ""))), reverse=True)
    return items


def drive_links(file_id):
    if not file_id:
        return {}
    return {
        "view": f"https://drive.google.com/file/d/{file_id}/view",
        "preview": f"https://drive.google.com/file/d/{file_id}/preview",
        "download": f"https://drive.google.com/uc?export=download&id={file_id}",
    }


def link(root, path):
    """Builds a relative link to a site path such as 'analysis/' or ''."""
    if EXPLICIT_INDEX and (path == "" or path.endswith("/")):
        path = path + "index.html"
    return root + path if (root + path) else "./"


def write(rel_dir, template, **ctx):
    depth = len([p for p in rel_dir.split("/") if p])
    root = "../" * depth
    ctx.update(
        site=config,
        root=root,
        link=lambda p: link(root, p),
        year=dt.date.today().year,
        build_id=BUILD_ID,
        canonical=f"{SITE_URL}/{rel_dir}" if SITE_URL else "",
    )
    html_out = env.get_template(template).render(**ctx)
    if EXPLICIT_INDEX:
        html_out = re.sub(r'href="((?:\.\./)+[^":#]*/)"', r'href="\1index.html"', html_out)
        html_out = html_out.replace(
            "</title>",
            '</title>\n<meta name="claude:search" content="Preview of a personal website for an independent '
            'policy and strategic affairs analyst. Readers browse analytical articles and long-form research '
            'reports on security and geopolitics. Clean editorial layout like a think-tank site, with serif '
            'headings, navy and gold accents.">', 1)
    target = OUT / rel_dir / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html_out, encoding="utf-8")
    return f"/{rel_dir}"


def fmt_day(d):
    return f"{d.day} {d.strftime('%B %Y')}"


def fmt_month(d):
    return d.strftime("%B %Y")


env.filters["day"] = fmt_day
env.filters["month"] = fmt_month


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "static", OUT / "static")
    # Files in public/ are copied to the top of the site as they are
    # (for example Google Search Console verification files).
    public = ROOT / "public"
    if public.exists():
        for f in public.iterdir():
            if f.is_file():
                shutil.copy(f, OUT / f.name)
    # GitHub Pages: serve files as they are, and use the custom domain if set.
    (OUT / ".nojekyll").write_text("")
    if config.get("custom_domain"):
        (OUT / "CNAME").write_text(str(config["custom_domain"]).strip() + "\n")

    articles = load("articles")
    reports = load("reports")
    briefs = load("briefs")
    for item in articles + reports:
        item["pdf_links"] = drive_links(item.get("pdf_drive_id"))

    pages = {}
    for path in sorted((CONTENT / "pages").glob("*.md")):
        meta, body = read_markdown(path)
        pages[path.stem] = {**meta, "body_html": render_body(body)}

    urls = []
    urls.append(write("", "home.html", articles=articles, reports=reports, briefs=briefs,
                      page_title=None, description=config["description"]))
    urls.append(write("analysis/", "articles.html", articles=articles,
                      page_title="Analysis", description=config["analysis_intro"]))
    for a in articles:
        others = [x for x in articles if x["slug"] != a["slug"]][:3]
        urls.append(write(f"analysis/{a['slug']}/", "article.html", item=a, others=others,
                          page_title=a["title"], description=strip_tags(a.get("summary", "")),
                          og_type="article"))
    urls.append(write("briefs/", "briefs.html", briefs=briefs,
                      page_title="Briefs", description=config.get("briefs_intro", "")))
    for b in briefs:
        if b.get("linkedin_id"):
            b["linkedin_url"] = f"https://www.linkedin.com/feed/update/urn:li:activity:{b['linkedin_id']}/"
        urls.append(write(f"briefs/{b['slug']}/", "brief.html", item=b,
                          page_title=b["title"], description=strip_tags(b.get("summary", "")),
                          og_type="article", og_image=b.get("image")))
    urls.append(write("reports/", "reports.html", reports=reports,
                      page_title="Research Reports", description=config["reports_intro"]))
    for r in reports:
        urls.append(write(f"reports/{r['slug']}/", "report.html", item=r,
                          page_title=r["title"], description=strip_tags(r.get("summary", "")),
                          og_type="article"))
    for name, page in pages.items():
        urls.append(write(f"{name}/", "page.html", page=page,
                          page_title=page.get("title"), description=page.get("description", "")))

    # 404 page lives at the site root so it uses absolute links.
    nf = env.get_template("404.html").render(site=config, root="/", link=lambda p: "/" + p,
                                             year=dt.date.today().year, page_title="Page not found",
                                             description="", canonical="")
    (OUT / "404.html").write_text(nf, encoding="utf-8")

    write_feed(articles + reports + briefs)
    write_sitemap(urls)
    print(f"Built {len(articles)} articles, {len(reports)} reports, {len(pages)} pages into _site/")


def write_feed(items):
    items = sorted(items, key=lambda i: i["date"], reverse=True)[:30]
    base = SITE_URL or ""
    entries = []
    for i in items:
        section = {"articles": "analysis", "reports": "reports", "briefs": "briefs"}[i["kind"]]
        url = f"{base}/{section}/{i['slug']}/"
        pub = dt.datetime.combine(i["date"], dt.time(9, 0)).strftime("%a, %d %b %Y %H:%M:%S +0530")
        entries.append(
            "<item>"
            f"<title>{escape(i['title'])}</title>"
            f"<link>{escape(url)}</link><guid>{escape(url)}</guid>"
            f"<pubDate>{pub}</pubDate>"
            f"<description>{escape(strip_tags(i.get('summary', '')))}</description>"
            "</item>"
        )
    feed = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
        f"<title>{escape(config['title'])}</title><link>{escape(base + '/')}</link>"
        f"<description>{escape(config['description'])}</description><language>en</language>"
        + "".join(entries) + "</channel></rss>\n"
    )
    (OUT / "feed.xml").write_text(feed, encoding="utf-8")


def write_sitemap(urls):
    if not SITE_URL:
        return
    body = "".join(f"<url><loc>{escape(SITE_URL + u)}</loc></url>" for u in urls)
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n',
        encoding="utf-8",
    )
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")


if __name__ == "__main__":
    build()

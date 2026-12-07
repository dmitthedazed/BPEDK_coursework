#!/usr/bin/env python3
"""Збирає для GitHub Pages переадресації зі старої адреси на новий домен.

Сайт переїхав з dmitthedazed.github.io/BPEDK_coursework/ на bpfk-kursova.occaecat.tech.
Для кожної сторінки website/ пишемо заглушку з canonical, meta refresh і JS-переходом
(зберігає #якір), а 404.html переносить будь-який інший шлях. Запуск: build_pages_redirect.py OUT
"""
import html, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "website")
NEW = "https://bpfk-kursova.occaecat.tech/"
OLD_PREFIX = "/BPEDK_coursework/"

STUB = """<!doctype html>
<html lang="uk"><head><meta charset="utf-8">
<title>Сайт переїхав · bpfk-kursova.occaecat.tech</title>
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={url}">
<script>{js}</script>
</head><body><p>Сайт переїхав: <a href="{url}">{url}</a></p></body></html>
"""
JS_PAGE = "location.replace({url!r}+location.search+location.hash)"
JS_404 = ("var p=location.pathname;if(p.indexOf({old!r})===0)p=p.slice({n});else p=p.replace(/^\\//,'');"
          "location.replace({new!r}+p+location.search+location.hash)")


def main(out):
    for d, _, fs in os.walk(WEB):
        for f in fs:
            if not f.endswith(".html"):
                continue
            rel = os.path.relpath(os.path.join(d, f), WEB).replace(os.sep, "/")
            if rel == "404.html":
                continue
            path = rel[:-len("index.html")] if rel.endswith("index.html") else rel
            url = NEW + path
            dst = os.path.join(out, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "w") as fh:
                fh.write(STUB.format(url=html.escape(url), js=JS_PAGE.format(url=url)))
    with open(os.path.join(out, "404.html"), "w") as fh:
        fh.write(STUB.format(url=NEW, js=JS_404.format(old=OLD_PREFIX, n=len(OLD_PREFIX), new=NEW)))
    with open(os.path.join(out, "robots.txt"), "w") as fh:
        fh.write(f"User-agent: *\nAllow: /\n\nSitemap: {NEW}sitemap.xml\n")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "pages"
    os.makedirs(out, exist_ok=True)
    main(out)

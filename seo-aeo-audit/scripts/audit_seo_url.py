#!/usr/bin/env python3
"""
Zero-dependency SEO, AEO, and GEO auditor for live URLs or local HTML files.
Inspects title, meta description, canonical, robots, Open Graph, JSON-LD, headings,
image alt coverage, and (for live URLs) /robots.txt, /sitemap.xml, and /llms.txt.
"""

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Dict, List, Optional


class SEOHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_title = False
        self.title_parts: List[str] = []
        self.in_jsonld = False
        self.jsonld_buf: List[str] = []
        self.jsonld_blocks: List[Any] = []
        self.jsonld_errors: int = 0
        self.meta: Dict[str, str] = {}
        self.canonical: Optional[str] = None
        self.headings: Dict[str, int] = {"h1": 0, "h2": 0, "h3": 0}
        self.images_total = 0
        self.images_missing_alt = 0
        self.active_heading: Optional[str] = None
        self.h1_texts: List[str] = []
        self.h1_buf: List[str] = []

    def handle_starttag(self, tag: str, attrs: List[tuple]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        t = tag.lower()
        if t == "title":
            self.in_title = True
        elif t == "meta":
            key = (attr_map.get("name") or attr_map.get("property") or "").lower()
            if key:
                self.meta[key] = attr_map.get("content", "")
        elif t == "link" and "canonical" in attr_map.get("rel", "").lower().split():
            self.canonical = attr_map.get("href")
        elif t == "script" and attr_map.get("type", "").lower() == "application/ld+json":
            self.in_jsonld = True
            self.jsonld_buf = []
        elif t in self.headings:
            self.headings[t] += 1
            if t == "h1":
                self.active_heading = "h1"
                self.h1_buf = []
        elif t == "img":
            self.images_total += 1
            if "alt" not in attr_map:
                self.images_missing_alt += 1

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "title":
            self.in_title = False
        elif t == "script" and self.in_jsonld:
            self.in_jsonld = False
            raw = "".join(self.jsonld_buf).strip()
            if raw:
                try:
                    self.jsonld_blocks.append(json.loads(raw))
                except json.JSONDecodeError:
                    self.jsonld_errors += 1
        elif t == "h1" and self.active_heading == "h1":
            self.active_heading = None
            text = "".join(self.h1_buf).strip()
            if text:
                self.h1_texts.append(text)

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
        if self.in_jsonld:
            self.jsonld_buf.append(data)
        if self.active_heading == "h1":
            self.h1_buf.append(data)


def audit_html(html: str, source: str) -> Dict[str, Any]:
    parser = SEOHTMLParser()
    parser.feed(html)

    title = "".join(parser.title_parts).strip()
    desc = parser.meta.get("description", "").strip()
    robots = parser.meta.get("robots", "").strip()

    issues: List[Dict[str, str]] = []
    if not title:
        issues.append({"severity": "P1", "msg": "Missing <title> tag"})
    elif len(title) > 65:
        issues.append({"severity": "P3", "msg": f"<title> is {len(title)} chars (target 50-60)"})

    if not desc:
        issues.append({"severity": "P1", "msg": "Missing meta description"})
    elif len(desc) > 165:
        issues.append({"severity": "P3", "msg": f"Meta description is {len(desc)} chars (target 140-160)"})

    if "noindex" in robots.lower():
        issues.append({"severity": "P0", "msg": f"Page has noindex directive: {robots}"})

    if not parser.canonical:
        issues.append({"severity": "P1", "msg": "Missing <link rel='canonical'>"})

    if parser.headings["h1"] == 0:
        issues.append({"severity": "P1", "msg": "Missing <h1> heading"})
    elif parser.headings["h1"] > 1:
        issues.append({"severity": "P2", "msg": f"Multiple <h1> tags found ({parser.headings['h1']})"})

    if not parser.jsonld_blocks and parser.jsonld_errors == 0:
        issues.append({"severity": "P2", "msg": "No JSON-LD Schema.org structured data found"})
    if parser.jsonld_errors > 0:
        issues.append({"severity": "P1", "msg": f"{parser.jsonld_errors} invalid JSON-LD block(s)"})

    if not parser.meta.get("og:title") or not parser.meta.get("og:image"):
        issues.append({"severity": "P2", "msg": "Incomplete Open Graph tags (og:title / og:image)"})

    if parser.images_missing_alt > 0:
        issues.append({"severity": "P2", "msg": f"{parser.images_missing_alt}/{parser.images_total} <img> tags missing alt attribute"})

    return {
        "source": source,
        "title": title,
        "title_length": len(title),
        "description_length": len(desc),
        "canonical": parser.canonical,
        "robots_meta": robots or None,
        "headings": parser.headings,
        "h1_texts": parser.h1_texts,
        "jsonld_count": len(parser.jsonld_blocks),
        "images": {"total": parser.images_total, "missing_alt": parser.images_missing_alt},
        "issues": issues,
    }


def check_url_exists(url: str) -> Dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "SEO-AEO-Audit/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            return {"url": url, "status": resp.status, "ok": 200 <= resp.status < 300}
    except urllib.error.HTTPError as e:
        return {"url": url, "status": e.code, "ok": False}
    except Exception as e:
        return {"url": url, "status": None, "ok": False, "error": str(e)}


def audit_target(target: str) -> Dict[str, Any]:
    if target.startswith(("http://", "https://")):
        req = urllib.request.Request(target, headers={"User-Agent": "SEO-AEO-Audit/1.0"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            html = resp.read().decode("utf-8", errors="replace")
            status = resp.status
        report = audit_html(html, target)
        report["http_status"] = status
        parsed = urllib.parse.urlparse(target)
        base = f"{parsed.scheme}://{parsed.netloc}"
        report["site_files"] = {
            "robots_txt": check_url_exists(f"{base}/robots.txt"),
            "sitemap_xml": check_url_exists(f"{base}/sitemap.xml"),
            "llms_txt": check_url_exists(f"{base}/llms.txt"),
        }
        return report

    html = Path(target).read_text(encoding="utf-8", errors="replace")
    return audit_html(html, target)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit a live URL or local HTML file for SEO, AEO, and GEO signals.")
    parser.add_argument("target", help="URL (https://...) or path to local HTML file")
    parser.add_argument("--json", action="store_true", help="Output structured JSON")
    args = parser.parse_args()

    try:
        report = audit_target(args.target)
    except Exception as exc:
        print(f"Error auditing {args.target}: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"SEO/AEO/GEO Audit: {report['source']}")
        print(f"  Title ({report['title_length']} chars): {report['title'] or 'MISSING'}")
        print(f"  Canonical: {report['canonical'] or 'MISSING'} | JSON-LD blocks: {report['jsonld_count']}")
        print(f"  Headings: {report['headings']} | Images missing alt: {report['images']['missing_alt']}/{report['images']['total']}")
        for issue in report["issues"]:
            print(f"  [{issue['severity']}] {issue['msg']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

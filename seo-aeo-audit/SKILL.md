---
name: seo-aeo-audit
description: >
  Comprehensive SEO, AEO (Answer Engine Optimization), and GEO (Generative Engine Optimization)
  auditing and implementation skill. Inspects either live web URLs (HTTP headers, robots.txt,
  sitemap.xml, llms.txt, rendered HTML, JSON-LD) OR directly inside source codebases (Next.js,
  Astro, Nuxt, Laravel, Django, Vite/HTML) to diagnose indexation, semantic structure, Core Web
  Vitals, and AI citation readiness. Researches niche SERP/AI expectations and proposes prioritized,
  code-ready improvements. Trigger when asked to "audit SEO", "improve AEO/GEO", "check llms.txt",
  "optimize for ChatGPT/Perplexity/AI search", "inspect meta tags/JSON-LD", or "suggest SEO fixes".
metadata:
  author: yash
  version: "1.0"
  scope: "seo, aeo, geo, generative-search, llms-txt, json-ld, schema-org, technical-seo, core-web-vitals"
allowed-tools: Bash(python3:*) Bash(curl:*) Read Write
---

# SEO, AEO & GEO Audit Protocol

An operational protocol for auditing and upgrading **traditional Search Engine Optimization (SEO)**, **Answer Engine Optimization (AEO)**, and **Generative Engine Optimization (GEO)** from either live HTTP responses or directly inside application source code.

---

## 1. Dual-Mode Inspection Workflow

```mermaid
flowchart TD
    A["Target Input\n(Live URL or Local Codebase)"] --> B{"Inspection Mode"}
    B -- "Live URL / Running Server" --> C["Mode A: Live Web Request\n(scripts/audit_seo_url.py + robots.txt + sitemap.xml + llms.txt)"]
    B -- "Repository / Source Code" --> D["Mode B: Direct Codebase Audit\n(SSR vs CSR, metadata exports, JSON-LD, semantic HTML)"]
    C --> E["Niche & SERP / AI Citation Research\n(Target queries, PAA questions, entity E-E-A-T, missing schemas)"]
    D --> E
    E --> F["Prioritized Recommendations (P0 -> P3)\n+ Code-Ready Patches (HTML, JSON-LD, llms.txt, Framework Meta)"]
```

### Mode A: Live Web Request Inspection
When given a live URL (or `http://127.0.0.1:PORT`):
1. Run `python3 seo-aeo-audit/scripts/audit_seo_url.py <url> --json` (or `curl -sIL`) to inspect HTTP status, redirect chains, `X-Robots-Tag`, `<title>`, meta description, canonical, Open Graph, JSON-LD blocks, heading hierarchy, and image `alt`s.
2. Check `/robots.txt`, `/sitemap.xml`, and `/llms.txt` (plus `/llms-full.txt` if docs/content-heavy).
3. Verify that critical content and JSON-LD are present in the **initial HTML response** (not only injected client-side after JS hydration, which many AI crawlers skip).

### Mode B: Direct Codebase Inspection
When inspecting source files directly (Next.js, Astro, Nuxt, Laravel, Django, Vite/HTML):
1. Locate metadata definitions (`generateMetadata`, `metadata` exports, `<Head>`, Blade/Jinja base layouts, `index.html`).
2. Check dynamic `sitemap` / `robots` routes and `public/llms.txt`.
3. Audit rendering strategy: flag pure CSR (`useEffect` data fetching on marketing/docs/product pages) and recommend SSR/SSG/ISR for indexable routes.
4. Inspect heading hierarchy (`<h1>`–`<h3>`), `<img alt>`, semantic landmarks (`<main>`, `<article>`, `<nav>`), and structured data components.

---

## 2. Niche & AI Search Research

Before suggesting generic changes, research the site's specific domain and target audience:
1. Identify the primary topic, product category, and top 3–5 user search intents from the inspected pages/code.
2. Research current SERP / AI-answer expectations in that niche (featured snippets, People Also Ask questions, comparison queries, official entity signals).
3. Map missing **Schema.org** types (`Organization`, `Article`, `FAQPage`, `HowTo`, `SoftwareApplication`, `Product`, `BreadcrumbList`) and missing **AEO answer blocks** (concise 40–60 word direct answers right below question headings).

---

## 3. Priority Triage (`P0`–`P3`)

- **P0 — Indexation & Crawl Blockers:** Accidental `noindex` / `Disallow: /`, broken canonicals pointing to wrong domain, `5xx`/redirect loops, or empty CSR shell for crawlers.
- **P1 — High-Impact SEO & AEO/GEO:** Missing/duplicate `<title>` and meta descriptions, multiple or missing `<h1>`, missing `sitemap.xml` / `llms.txt`, AI search bots blocked unintentionally in `robots.txt`, missing direct-answer blocks.
- **P2 — Structured Data & Authority:** Missing/invalid JSON-LD (`Organization`, `Article`, `FAQPage`, `Product`, `BreadcrumbList`), missing Open Graph/Twitter cards, weak E-E-A-T author/date/source signals, missing internal cross-links.
- **P3 — Polish & Performance:** Missing image `width`/`height` (CLS), missing LCP `fetchpriority="high"`, long URL slugs, minor alt-text refinements.

---

## 4. Reference Guides & Audit Tooling

- **Traditional Technical SEO & Framework Patterns:** [`references/technical-seo-checklist.md`](references/technical-seo-checklist.md)
- **AEO / GEO, `llms.txt`, AI Crawlers & JSON-LD Templates:** [`references/aeo-geo-playbook.md`](references/aeo-geo-playbook.md)
- **Zero-Dependency Live/HTML Auditor:** `python3 seo-aeo-audit/scripts/audit_seo_url.py <url_or_html_file> [--json]`

---

## 5. Mandatory Pre-Delivery Checklist

Before delivering any SEO/AEO/GEO audit or code patch:
- [ ] Inspected actual live HTTP/HTML output **or** actual codebase metadata/layout files (never guessed).
- [ ] Checked both **traditional SEO** (`title`, description, canonical, `robots.txt`, `sitemap.xml`, headings, `alt`) **and** **AEO/GEO** (`llms.txt`, AI crawler rules, JSON-LD, direct-answer formatting, E-E-A-T).
- [ ] Verified JSON-LD syntax is valid JSON and matches visible page content (no spammy/hidden schema).
- [ ] Provided prioritized (`P0`–`P3`), copy-pasteable code changes tailored to the detected framework.

# Traditional Technical SEO Checklist

## 1. Crawlability & Indexation
- [ ] **HTTP Status & Redirects:** Canonical URLs return `200 OK` (no `301` chains > 1 hop, no accidental `302` for permanent moves, no `404`/`5xx` linked internally).
- [ ] **`robots.txt`:** Valid syntax, references `Sitemap: https://domain.com/sitemap.xml`, does not accidentally `Disallow: /` or block CSS/JS assets needed for rendering.
- [ ] **Meta Robots / `X-Robots-Tag`:** Production pages do not leak `noindex, nofollow` from staging configs; admin/auth/internal search routes *do* use `noindex`.
- [ ] **Canonical Tags:** Every indexable page has `<link rel="canonical" href="https://...">` using absolute HTTPS URLs (prevents `?utm_*` / trailing-slash duplicate indexing).
- [ ] **XML Sitemap:** Lists only canonical `200 OK` indexable URLs with accurate `<lastmod>` dates; no `noindex` or `404` URLs inside.

---

## 2. On-Page & Semantic HTML
- [ ] **Unique `<title>` (50–60 chars):** Primary keyword near the front, brand at the end (`Primary Topic — Brand`).
- [ ] **Unique Meta Description (140–160 chars):** Actionable summary improving CTR; no duplicate boilerplate across routes.
- [ ] **Heading Hierarchy:** Exactly **one** `<h1>` matching page intent; nested `<h2>` -> `<h3>` without skipping levels for styling.
- [ ] **Images:** Descriptive `alt` attributes on content images (`alt=""` on decorative), explicit `width`/`height` (prevents CLS), modern formats (`WebP`/`AVIF`).
- [ ] **Open Graph & Twitter Cards:** `og:title`, `og:description`, `og:image` (absolute URL, 1200x630), `og:url`, `og:type`, `twitter:card=summary_large_image`.
- [ ] **Internationalization (`hreflang`):** Bidirectional `hreflang` + `x-default` for multi-language/region sites.

---

## 3. Rendering & Core Web Vitals
- [ ] **SSR / SSG / ISR over Pure CSR:** Marketing, blog, docs, and product pages must render full HTML + metadata on the server.
- [ ] **LCP:** Preload or set `fetchpriority="high"` on the hero image; avoid `loading="lazy"` on above-the-fold images.
- [ ] **CLS:** Reserve space for images, ads, embeds, and web fonts (`font-display: swap`).
- [ ] **INP:** Keep main thread responsive; defer non-critical third-party scripts.

---

## 4. Framework Inspection Targets
- **Next.js (App Router):** `app/layout.tsx`, `app/**/page.tsx` (`generateMetadata`), `app/sitemap.ts`, `app/robots.ts`, `public/llms.txt`.
- **Astro / Nuxt / SvelteKit:** Base layout `<head>`, `@astrojs/sitemap` or `sitemap.xml` route, SSR/prerender config.
- **Laravel / Django:** Base Blade/Jinja layout (`@yield('meta')`, `{% block meta %}`), dynamic sitemap controller/view, `public/llms.txt` or route.

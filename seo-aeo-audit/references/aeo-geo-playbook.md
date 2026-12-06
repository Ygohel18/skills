# AEO & GEO Playbook (Answer Engines & Generative Search)

Optimize pages so AI search engines (ChatGPT Search, Perplexity, Google AI Overviews, Claude) can **crawl, parse, trust, and cite** your content accurately.

---

## 1. AI Crawler Policy (`robots.txt`)

Distinguish **AI Search/Citation crawlers** (which drive referral traffic and citations) from **AI Model Training crawlers**:

```text
# Allow AI Search & Citation bots
User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: PerplexityBot
Allow: /

# Optional: control training-only crawlers per business policy
User-agent: GPTBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: ClaudeBot
Allow: /
```

Never block `OAI-SearchBot` or `PerplexityBot` if you want visibility in AI search answers.

---

## 2. `llms.txt` Standard (`/llms.txt`)

Serve a clean Markdown index at `/llms.txt` (and optionally `/llms-full.txt` for docs) so LLMs can discover your most authoritative pages without HTML noise:

```markdown
# Brand / Product Name

> Concise 1–2 sentence summary of what the product does, who it is for, and its core value.

## Core Documentation
- [Getting Started](https://example.com/docs/getting-started): Install and configure in 5 minutes.
- [API Reference](https://example.com/docs/api): Endpoints, authentication, and rate limits.

## Key Guides & Comparisons
- [Pricing & Plans](https://example.com/pricing): Free tier, Pro, and Enterprise details.
- [Security & Compliance](https://example.com/security): SOC 2, encryption, and data retention.
```

---

## 3. Citation-Ready Content & E-E-A-T Signals

AI answer engines extract **self-contained, verifiable facts**:
1. **Direct Answer Blocks:** After question-style `<h2>` headings (*"What is X?"*, *"How does Y work?"*), place a crisp **40–60 word** factual summary paragraph immediately before deep-dive details.
2. **Structured Comparisons:** Use real HTML `<table>`s for pricing, feature matrices, and X-vs-Y comparisons (avoid text baked into PNGs).
3. **Original Data & Attribution:** Include concrete numbers, benchmarks, timestamps (`datePublished`, `dateModified`), author bios/credentials, and outbound citations to primary sources.
4. **Server-Rendered Text:** Ensure key copy and tables are in initial HTML (no hydration-only placeholders).

---

## 4. Copy-Paste JSON-LD Schema.org Templates

### `Organization` + `WebSite`
```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "Example Corp",
  "url": "https://example.com",
  "logo": "https://example.com/logo.png",
  "sameAs": [
    "https://github.com/example",
    "https://x.com/example"
  ]
}
</script>
```

### `FAQPage` (High-Yield for AEO & AI Overviews)
```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "How does Example work?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Example connects to your repository and runs automated checks on every pull request."
      }
    }
  ]
}
</script>
```

### `SoftwareApplication` / `Article`
- For SaaS/devtools, include `SoftwareApplication` (`applicationCategory`, `operatingSystem`, `offers`).
- For guides/blog posts, include `Article` (`headline`, `datePublished`, `dateModified`, `author` with `@type: Person` and `url`/`sameAs`).

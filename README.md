# Agent Skills

A collection of production-grade, language-agnostic AI agent skills built to the [Agent Skills Specification](https://agentskills.io/specification).

These skills give AI coding agents operational checklists, security guardrails, design token mappings, and engineering standards across the entire software development lifecycle.

---

## Skills Catalog

| Skill | Description | Primary Triggers |
|---|---|---|
| [`aaa-threejs-realism`](./aaa-threejs-realism) | 12-module AAA PBR, shader, lighting, shadow, bloom, and ACES tone-mapping spec for Three.js/WebGL and Blender 4.5. | `threejs realism`, `PBR`, `normal mapping`, `roughness map`, `ACES tone mapping` |
| [`accessibility-audit`](./accessibility-audit) | Audit web UI against WCAG 2.2 AA, ARIA APG patterns, 4.5:1 contrast, and keyboard navigation. | `a11y audit`, `WCAG compliant`, `add ARIA`, `screen reader` |
| [`agent-skills-authoring`](./agent-skills-authoring) | Meta-skill for authoring, structuring, and validating new agent skills against the specification. | `author a skill`, `create skill`, `SKILL.md spec` |
| [`api-design`](./api-design) | Design REST & GraphQL contracts, RFC 9457 error models, status codes, pagination, and OpenAPI specs. | `design an API`, `add endpoint`, `review API contract`, `REST vs GraphQL` |
| [`autonomous-feature-discovery`](./autonomous-feature-discovery) | High-depth 7-pass codebase mining to autonomously discover missing features, workflow dead-ends, and `FEAT-XXX` specs. | `what feature is missing`, `what should we build next`, `suggest new features`, `feature discovery` |
| [`ci-cd-pipeline`](./ci-cd-pipeline) | Design and optimize pipelines with fast-fail topologies, lockfile caching, and deployment safety. | `set up CI`, `GitHub Actions workflow`, `pipeline slow`, `deploy safety` |
| [`code-review`](./code-review) | Review PRs using a 3-tier severity triage (`[BLOCKER]`, `[SHOULD-FIX]`, `[NIT]`) and constructive phrasing. | `review this PR`, `review this diff`, `is this ready to merge` |
| [`design-system-adapter`](./design-system-adapter) | Adapt any UI to 15 design systems (M3, Apple HIG, Liquid Glass, Carbon, Polaris, Fluent 2, etc.). | `make this look like M3`, `apply Apple HIG`, `IBM Carbon style`, `Polaris` |
| [`docker-and-containers`](./docker-and-containers) | Author multi-stage Dockerfiles, minimal base images, non-root users, and Trivy security scans. | `write a Dockerfile`, `containerize app`, `why is image so big`, `compose` |
| [`docs-and-adr`](./docs-and-adr) | Write 30-second READMEs, Keep a Changelog releases, and immutable Architecture Decision Records (ADRs). | `write a README`, `write an ADR`, `add changelog entry`, `document decision` |
| [`efficient-codebase-exploration`](./efficient-codebase-exploration) | High-speed, token-conscious codebase exploration: batch file reads, import-graph tracing, and strict dependency pruning. | `explore codebase`, `batch read files`, `inspect project`, `token efficient exploration`, `fast explore` |
| [`ffmpeg-media-engineer`](./ffmpeg-media-engineer) | Hardware-aware `ffmpeg` & `ffprobe` transcoding, `-filter_complex` graphs, `loudnorm`, GIFs/sprites, and safe batch scripts. | `ffmpeg`, `ffprobe`, `transcode video`, `compress mp4`, `loudnorm`, `palettegen` |
| [`fork-upstream-patcher`](./fork-upstream-patcher) | Fetch unpatched upstream diffs since any date/SHA locally and apply them to custom forks in verified 3-way batches. | `patch from diff`, `sync custom fork`, `pull upstream since date`, `batch patch` |
| [`git-commit-workflow`](./git-commit-workflow) | Enforce pre-commit diff checks, secret scanning, Conventional Commits, and safety guardrails. | `git commit`, `commit these changes`, `check git diff`, `prepare PR` |
| [`laravel-go-cheatsheet`](./laravel-go-cheatsheet) | Idiomatic Laravel for Go (`laravel/go-framework`) reference: routing, validation, `model.Query`, migrations, policies, queues, and `tests.New(t)`. | `laravel go`, `laravel/go`, `go-framework`, `model.Query`, `schema.Create` |
| [`laravel-go-from-php`](./laravel-go-from-php) | Port Laravel PHP apps to official Laravel for Go with concept maps, Go pitfalls, and side-by-side examples. | `port laravel to go`, `laravel php to go`, `migrate laravel to golang` |
| [`laravel-go-getting-started`](./laravel-go-getting-started) | Set up, configure PostgreSQL/SQLite, run (`go run .`, `npm run dev`), and deploy official `github.com/laravel/go` apps. | `laravel/go setup`, `go run . migrate`, `laravel go layout`, `laravel cloud go` |
| [`laravel-rust-cheatsheet`](./laravel-rust-cheatsheet) | Idiomatic Laravel Rust patterns for routes, `#[laravel::input]`, `#[model]`, migrations, Inertia, jobs, workflows, and `#[laravel::test]`. | `laravel-rust`, `#[model]`, `#[laravel::input]`, `#[workflow]`, `#[laravel::test]` |
| [`laravel-rust-from-php`](./laravel-rust-from-php) | Port Laravel PHP apps (Eloquent, FormRequest, controllers, jobs, policies, Blade) to idiomatic Laravel Rust. | `port laravel to rust`, `laravel php to rust`, `rust equivalent of`, `livewire in rust` |
| [`laravel-rust-getting-started`](./laravel-rust-getting-started) | Scaffold, configure, run, and deploy official Laravel Rust (`laravel new --rust`) apps and Laravel Cloud builds. | `laravel new --rust`, `laravel dev`, `laravel migrate`, `deploy laravel rust` |
| [`learning-content-generator`](./learning-content-generator) | Generate structured learning content (lessons, study guides, modules, quizzes, glossaries) and build/update `.docx` files. | `learning content`, `study guide`, `lesson plan`, `course outline`, `exam prep` |
| [`mcp-multitenant-restful`](./mcp-multitenant-restful) | Dual-mode (standalone + multi-tenant) MCP server blueprint with `/api/v1/*`, `/admin/*`, Swagger `/docs`, `/portal`, AES-256-GCM, SSRF protection, and Dokploy. | `mcp multi-tenant`, `mcp rest api`, `mcp portal`, `dokploy mcp` |
| [`package-security-vetting`](./package-security-vetting) | Audit third-party packages, prevent typosquatting/dependency confusion, and lock dependency hashes. | `add a dependency`, `npm install`, `pip install`, `is package safe` |
| [`recursive-codebase-intelligence`](./recursive-codebase-intelligence) | Self-recursive autonomous engineering across Mode 1 Discovery, Mode 2 Evolution, and Mode 3 Continuous Intelligence with `.agent/` memory. | `audit and evolve`, `discovery mode`, `continuous intelligence`, `build .agent memory` |
| [`replicate-api`](./replicate-api) | Run OpenAI (GPT-4o), Anthropic (Claude 3.5), Google (Gemini 2.0), FLUX, Kling, and Minimax via Replicate API. | `replicate`, `replicate api`, `gpt-4o`, `claude on replicate`, `gemini on replicate`, `flux` |
| [`reverse-compromise-defense`](./reverse-compromise-defense) | Prevent AI agents from reverse compromise via hostile `.git` repos, pickle blobs, config helpers, and backdoored SDKs. | `reverse compromise`, `honeypot defense`, `git-dumper trap`, `untrusted pickle`, `sandbox agent` |
| [`secrets-and-config-management`](./secrets-and-config-management) | Separate secrets from config, enforce `.env.example`, CI vaults, secret rotation, and Gitleaks scanning. | `add an API key`, `store credential`, `committed secret`, `secrets in CI` |
| [`seo-aeo-audit`](./seo-aeo-audit) | Audit traditional SEO, AEO, and GEO (`llms.txt`, JSON-LD, AI bots, SSR/CSR) via live URLs or directly inside codebases. | `audit SEO`, `improve AEO/GEO`, `check llms.txt`, `optimize for AI search`, `JSON-LD` |
| [`testing-strategy`](./testing-strategy) | Structure test pyramids, test contracts over implementation details, eliminate flaky tests, and framework idioms. | `write tests for this`, `what should I test`, `test is flaky`, `test coverage` |
| [`threejs-3d-game-builder`](./threejs-3d-game-builder) | Architect and build strict true-3D browser games in Three.js across Voxel, Low-Poly, Stylized PBR, and High-Poly GLTF styles. | `3D game`, `Three.js game`, `WebGL game`, `voxel game`, `low-poly 3D` |
| [`ui-clone-skill`](./ui-clone-skill) | Screenshot-to-code UI cloning, design system tokenization, and custom multi-stack component generation. | `clone this UI`, `screenshot to code`, `build component library` |
| [`ui-slop-remediation`](./ui-slop-remediation) | Audit and transform vibecoded AI slop (purple gradients, glows, emoji badges, hype copy) into crafted UI. | `unslop`, `de-slop`, `clean up AI UI`, `slop remediation`, `fix vibecoded interface` |
| [`universal-coding-standards`](./universal-coding-standards) | 10 universal engineering pillars (naming, error handling, SRP, security, testing) across any language. | `write code`, `refactor this`, `is this good code`, `clean code standards` |
| [`web-app-security-audit`](./web-app-security-audit) | Audit web apps for logic bugs, injection sinks, SSRF, XSS, and RCE across Python (Django/FastAPI), PHP (Laravel/CodeIgniter), and Node (Next/Nest/Express). | `audit web security`, `Django security audit`, `FastAPI check`, `Laravel audit`, `CodeIgniter check`, `SQL injection audit` |
| [`windows-app-architecture`](./windows-app-architecture) | Architecture, DPAPI security, HTTP pipeline, LibVLC playback, and packaging for .NET 10 WPF Windows clients. | `Stream.Windows`, `XStream.Windows`, `WPF MVVM`, `DPAPI auth`, `LibVLC` |
| [`windows-fluent-ui`](./windows-fluent-ui) | Native Windows 11 Fluent Design XAML views, system brushes, reusable controls, and WPF layout pitfall fixes (`MC3093`). | `WPF XAML`, `Fluent UI`, `StreamStyles.xaml`, `MC3093`, `SmokeHarness` |

---

## Directory Structure

Each skill follows the `agentskills.io` specification with progressive disclosure:

```text
skill-name/
├── SKILL.md             # Core instructions, frontmatter metadata, and operational checklist
└── references/          # Deep documentation, language deltas, worked examples, and templates
```

---

## Installation & Usage

### Antigravity IDE / Gemini
Copy any skill folder into your project's customization directory:
```bash
# Workspace level:
mkdir -p .agents/skills
cp -r /path/to/skill-name .agents/skills/

# Or global configuration:
mkdir -p ~/.gemini/config/skills
cp -r /path/to/skill-name ~/.gemini/config/skills/
```

### Other AI Coding Agents (Claude Code, Cursor, Copilot)
Point your agent at the target `SKILL.md` or add it to your project's agent rules. The agent will read the operational checklist and load reference files on demand.

---

## Author

Created and maintained by **[@ygohel18](https://github.com/ygohel18)**.

## License

[MIT](LICENSE)

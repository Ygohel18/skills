---
name: laravel-rust-getting-started
description: >
  Set up, scaffold, run, and ship a new Laravel Rust project (the official Laravel framework for Rust,
  built on Axum, Tokio and SQLx; `laravel new my-app --rust`; the `laravel-rust` crate). Make sure to
  use this skill whenever the user mentions Laravel Rust, Laravel for Rust, `laravel new --rust`,
  installing the new Laravel CLI, `laravel dev` or `laravel migrate` in a Rust app, choosing a database
  driver for Laravel Rust, the Laravel Rust project layout, or deploying a Laravel Rust binary or putting
  it on Laravel Cloud, even if they never say "getting started". Do not use for Laravel PHP, and do not
  use for the unofficial portside-labs port.
metadata:
  author: yash
  version: "1.0"
  scope: "laravel-rust, setup, scaffolding, cli, database, postgresql, deployment, laravel-cloud"
---

# Laravel Rust: getting started

Laravel Rust is the official Rust framework from the Laravel team. It reached its first public beta on Dec 1, 2026. It is not a transliteration of Laravel PHP: it keeps the conventions (routes, models, queues, validation, Inertia) but the APIs are idiomatic Rust, and many things are checked at compile time.

> **Sibling Standards:**
> - For idiomatic Laravel Rust code patterns and APIs, see [`laravel-rust-cheatsheet`](../laravel-rust-cheatsheet/SKILL.md).
> - For porting or migrating an existing Laravel PHP app to Rust, see [`laravel-rust-from-php`](../laravel-rust-from-php/SKILL.md).

It is a `0.x` beta, so APIs can change before 1.0. That drives the most important rule in this skill:

**Inside a scaffolded project, the project's own docs beat anything in this skill or in your memory.** New apps ship `AGENTS.md`, `CLAUDE.md`, seven agent skills under `.agents/skills/`, and the `laravel-rust` crate bundles Markdown docs that match the version in `Cargo.lock`. Before writing code in a project, read `AGENTS.md` and run `.agents/skills/writing-laravel-rust-apps/scripts/docs-path.sh` to get the local docs folder, then read the relevant page. Laravel PHP method names from memory are usually wrong here.

## Make sure it is the right framework

Two different things are called "Laravel Rust":

- **Official**: crate `laravel-rust`, repo `laravel/rust-framework`, skeleton `laravel/rust`, created with `laravel new <name> --rust`, docs at laravel.com/rust/docs.
- **Unofficial port** by portside-labs: installed with `laravel-rust new`, claims to port Laravel 13. It is a different codebase with different APIs.

If the user's commands or repo do not match the official one, say so and ask which they mean before giving instructions.

## Prerequisites

- Rust 1.99 or newer (install or update with rustup: `rustup update`)
- Node.js 22.18+ or 24.11+
- Git

## Install the CLI and create an app

```bash
# macOS / Linux
curl -fsSL https://laravel.com/install.sh | sh
# Windows (PowerShell)
powershell -ExecutionPolicy Bypass -c "irm https://laravel.com/install.ps1 | iex"

# open a new terminal, then
laravel --version          # should print "Laravel CLI ..."
laravel new my-app --rust  # --rust skips the language prompt
cd my-app
```

The new `laravel` CLI replaces `php artisan` for Rust apps. The installer puts the binary in `~/.laravel/bin`.

**PATH conflict:** Laravel Herd and the old Composer `laravel/installer` also install a `laravel` command. If `laravel --version` is wrong, run `which -a laravel` and move `~/.laravel/bin` ahead of Herd's PATH line in the shell profile.

`laravel new` downloads the skeleton, writes an `APP_KEY` into `.env`, installs frontend dependencies, and does a first Cargo compile. Expect a couple of minutes the first time. The default frontend is Inertia v3 with React 19, TypeScript, Tailwind CSS v4 and Vite Plus.

## Configure the database

New apps default to **PostgreSQL**. Each driver is a Cargo feature on `laravel-rust`, so only the drivers you enable get compiled in. PostgreSQL, MySQL, MariaDB and SQLite are supported.

With the default PostgreSQL setup, ensure your database exists and configure `.env`:

```dotenv
# .env (default: PostgreSQL)
DB_CONNECTION=pgsql
DATABASE_URL=postgres://postgres:password@127.0.0.1:5432/my_app
```

If you need to switch to SQLite for local or single-file deployments, enable the `database-sqlite` Cargo feature and update `.env`:

```toml
# Cargo.toml: optional switch to SQLite and enable the local Reverb WebSocket server
laravel-rust = { version = "0.1", features = ["database-sqlite", "reverb"] }
```

```dotenv
# .env (SQLite alternative)
DB_CONNECTION=sqlite
DATABASE_URL=sqlite://storage/app/database.sqlite?mode=rwc
```

`?mode=rwc` makes SQLite create the file on first connection. I have not verified the exact Cargo feature name for MySQL, so check the bundled docs instead of guessing.

## Daily commands

```bash
laravel migrate        # run migrations (forward-only, compiled into the binary)
laravel dev            # server with auto-rebuild + queue worker + Vite, in one terminal
laravel list           # every command the app has
laravel route:list
laravel make:migration create_posts_table
cargo test             # tests run in parallel
cargo clippy --all-targets
```

A seeded or freshly cloned starter kit usually needs: `npm install`, `cp .env.example .env`, `laravel key:generate`, `laravel migrate:fresh`, `laravel dev`.

## Project layout

```
my-app/
├── .agents/skills/        # 7 built-in agent skills
├── AGENTS.md, CLAUDE.md   # conventions for coding agents
├── Cargo.toml             # dependencies + laravel-rust Cargo features
├── build.rs               # rebuilds when migrations are added
├── database/{migrations,seeders}/
├── resources/{css,js/pages,views}/   # views/app.html is the Inertia root
├── src/
│   ├── app.rs             # Application::configure(): routes, auth, middleware
│   ├── main.rs, lib.rs
│   ├── testing.rs         # test harness + refresh_database()
│   ├── config/  console/  events/  listeners/  models/
│   ├── http/{handlers,middleware}/
│   └── routes/            # web.rs, api.rs, channels.rs
└── tests/                 # #[laravel::test] integration tests
```

Two conventions that trip people up:

1. The library crate name is always `app` (tests do `use app::models::Monitor`), even if the package is renamed.
2. Rust only compiles modules declared in `src/lib.rs` and each folder's `mod.rs`. After you declare a module, Laravel auto-discovers commands, jobs, workflows, listeners, config sections and schedules by their attributes, so nothing needs registering in `app.rs`.

For writing handlers, models, jobs and tests, use the [`laravel-rust-cheatsheet`](../laravel-rust-cheatsheet/SKILL.md) skill (or the project's own skills if present). For porting an existing Laravel PHP app, use [`laravel-rust-from-php`](../laravel-rust-from-php/SKILL.md).

## Shipping

Short version: `npm run build`, then `cargo build --release`, then ship the single binary plus `public/`, `resources/views/` and `storage/`, and run `./my-app migrate --force` before starting it. Laravel Cloud detects Laravel Rust automatically. For the full checklist (env vars, queue worker under systemd, scheduler cron, Cloud build/deploy commands, caveats), read [references/deploy.md](references/deploy.md).

## Honest caveats to pass on

- It is a beta: breaking changes are possible before 1.0, and a few small feature gaps remain. Do not recommend it for a mission-critical launch next week without saying so.
- Cold release builds are slow (around 3 minutes on Laravel Cloud versus about 27 seconds for PHP). Incremental local rebuilds are fast.
- Livewire does not run on Laravel Rust; Inertia is the default UI approach.
- The 18x speed figure comes from Laravel's own benchmarks on Laravel Cloud. Cite it as a vendor benchmark.

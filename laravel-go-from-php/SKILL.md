---
name: laravel-go-from-php
description: >
  Port, translate, or migrate Laravel PHP code to Laravel for Go (`github.com/laravel/go` and
  `github.com/laravel/go-framework`), and answer "what is the Laravel Go equivalent of X?".
  Use whenever converting, rewriting, or incrementally migrating a Laravel PHP app, controller,
  Eloquent model, FormRequest, job, policy, Blade view, migration, or Pest/PHPUnit test to
  Laravel for Go, or when a developer hits Go compile errors caused by PHP habits (lazy loading,
  `$fillable`, `facades.*`, implicit global helpers without `ctx`/`*web.Request`, `down()` rollbacks).
  Not for Goravel (`goravel/goravel`).
metadata:
  author: yash
  version: "1.0"
  scope: "laravel-go, laravel-php, migration, porting, eloquent, form-request, golang"
---

# Porting Laravel PHP to Laravel for Go

Laravel for Go (`github.com/laravel/go-framework`) keeps Laravel's architecture and conventions while rewriting the APIs in idiomatic Go on top of `net/http` and `context.Context`. It is **not** a 1:1 PHP transliteration or Goravel (`facades.*`). Keep the domain design and conventions; rewrite the implementation in idiomatic Go.

> **Sibling Standards:**
> - For project setup, `go run .` CLI commands, and database drivers, see [`laravel-go-getting-started`](../laravel-go-getting-started/SKILL.md).
> - For idiomatic Laravel for Go code patterns, see [`laravel-go-cheatsheet`](../laravel-go-cheatsheet/SKILL.md).

Rules that make ports go well:

1. **Check the project's docs, don't transliterate PHP or Goravel.** Inside a `laravel/go` repo, read `.agents/skills/` and `go-framework/docs/` before writing code.
2. **Let the Go compiler guide the port.** After porting each layer, run `go test ./...` or `go build ./...` to catch type mismatches, missing `ctx`/`r` arguments, and nil-pointer issues immediately.
3. **State clearly what has no direct equivalent** instead of inventing PHP-style wrappers.

## Concept map

| Laravel PHP | Laravel for Go (`laravel/go-framework`) |
|---|---|
| `php artisan ...` | `go run . <command>` locally (`migrate`, `make:migration`, `route:list`, `queue:work`, `schedule:run`); `./app <command>` in production |
| `composer.json` | `go.mod` (`require github.com/laravel/go-framework`) |
| `bootstrap/app.php` | `bootstrap/app.go` (`Options() laravel.Options`) |
| `routes/web.php`, `api.php` | `routes/web.go` (`Web`), `routes/api.go` (`API`) |
| Controller class | Handler functions in `handlers/<resource>/*.go` taking `*web.Request` returning `*web.Response` |
| `FormRequest` + `rules()` | Input struct with `json` tags + `Rules() validation.Rules` + `r.Validate(...)` |
| `$fillable` / `$guarded` | Explicit input struct fields bound via `r.Bind` / `r.Validate` |
| Eloquent model | Plain Go struct in `models/*.go` (pointer fields for nullable SQL columns, `db:",default"`) |
| `Model::where(...)->get()` | `model.Query[models.Post]().Where(...).Get(r)` |
| `DB::raw` / query builder | `db` package taking `ctx` / `r` |
| Migration `up()` / `down()` | Forward-only function `func(ctx context.Context) error` using `schema.Create` / `schema.Alter`, registered in `database/migrations/migrations.go` (`All`) |
| Job + `ShouldQueue` | Job struct in `jobs/` with `Handle` method, dispatched via `queue.Dispatch` |
| Event / Listener | Plain struct in `events/`; listener function in `listeners/` registered in `listeners.All`; `event.Dispatch` |
| Policy class | Ability functions in `policies/` returning `auth.Ability[models.User]`; checked via `auth.Authorize(r, ...)` |
| Artisan command | Console command in `commands/` |
| `app/Console/Kernel` schedule | `Schedule(ctx context.Context, s *schedule.Schedule)` in `commands/schedule.go` |
| Pest / PHPUnit | `go test ./...` in `tests/feature/*_test.go` using `tests.New(t)` |
| Blade / Inertia PHP | `resources/views/` or built-in `inertia` package (React/Vue/Svelte + Vite Plus) |

## PHP habits that break in Go

- **Forgetting `ctx` / `*web.Request`:** In Go there is no global request/container facade. `*web.Request` implements `context.Context` and carries the active DB connection, transaction, and logger—pass `r` (or `ctx`) explicitly to `model.Query`, `db`, `auth.Authorize`, etc.
- **Expecting lazy loading:** Do not rely on magic property access (`$post->user`) firing implicit queries inside loops. Query and load needed relations explicitly.
- **Non-pointer fields for nullable columns:** Nullable SQL columns scan as `nil`; declare them as `*string`, `*time.Time`, `*int64`, etc., or scanning `NULL` will fail.
- **Expecting `down()` rollbacks:** Migrations are forward-only functions registered in `database/migrations/migrations.go`. To revert a schema change, generate a new forward migration.
- **Importing `facades.*` or `gorm`:** Those belong to Goravel/Larago, not official `github.com/laravel/go-framework`.
- **Ignoring `err` returns:** Always check returned `error` values and return `web.Fail(err)` from handlers.

## No equivalent (say so plainly)

- **Livewire & Flux UI (Livewire):** No Go port exists. Use **Inertia** (React 19, Vue, or Svelte, with live props over WebSockets/polling) or server-rendered views in `resources/views/`.
- **Composer packages (Filament, Nova, Cashier, Spatie, etc.):** None carry over directly; replace with native Go packages (`net/http`-compatible middleware/handlers work directly) or build the feature in Go.
- **Migration rollbacks (`migrate:rollback`):** Write a new forward migration instead.

## Porting workflow

1. **Inventory** the PHP app: routes, models, FormRequests, policies, jobs, events, scheduled tasks, Blade/Livewire views, and Composer packages (flag Livewire and heavy Composer packages up front).
2. **Choose a strategy:**
   - *Incremental (recommended for production apps):* Run Laravel for Go alongside the PHP app sharing the same PostgreSQL/MySQL database (supported on Laravel Cloud), migrating high-throughput endpoints or background workers first.
   - *Full rewrite:* Best for small/new services.
3. **Port in order:** schema/migrations -> models -> validation input structs & policies -> handlers & routes -> jobs/events/schedules -> frontend (Inertia pages carry over cleanly; Blade views need rewriting) -> feature tests (`tests.New(t)`).
4. **Verify after each layer:** `go test ./...` and `go build ./...`, plus `npm run build` for Inertia frontend assets.

For side-by-side examples (migration, model, validation + handler, policy, test), read [references/php-to-go-examples.md](references/php-to-go-examples.md). For general Go patterns, use [`laravel-go-cheatsheet`](../laravel-go-cheatsheet/SKILL.md).

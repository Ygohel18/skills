---
name: laravel-rust-from-php
description: >
  Port, translate, or migrate Laravel PHP code to Laravel Rust (the official Rust framework from Laravel),
  and answer "what is the Laravel Rust equivalent of X?". Make sure to use this skill whenever the user
  wants to convert, rewrite, migrate, or incrementally move a Laravel PHP app, controller, Eloquent model,
  FormRequest, job, policy, Blade view, migration or test to Laravel Rust, asks how a PHP Laravel concept
  maps to Rust, mentions Livewire or Composer packages in a Laravel Rust context, or hits Rust compiler
  errors that look like PHP habits (wrong method names, lazy loading, $fillable, acting_as, Faker arguments).
metadata:
  author: yash
  version: "1.0"
  scope: "laravel-rust, laravel-php, migration, porting, eloquent, form-request"
---

# Porting Laravel PHP to Laravel Rust

Laravel Rust is Laravel reimagined in idiomatic Rust. It is not a blind port, so there is no automatic converter, and PHP method names do not carry over. Keep the architecture and conventions; rewrite the code.

> **Sibling Standards:**
> - For project setup, CLI commands, database drivers, and deployment, see [`laravel-rust-getting-started`](../laravel-rust-getting-started/SKILL.md).
> - For idiomatic Laravel Rust code patterns and APIs, see [`laravel-rust-cheatsheet`](../laravel-rust-cheatsheet/SKILL.md).

Rules that make ports go well:

1. **Look up APIs, don't transliterate.** Inside a project, run `.agents/skills/writing-laravel-rust-apps/scripts/docs-path.sh` and read the matching page in the bundled docs. Outside a project, use laravel.com/rust/docs. The framework is a `0.x` beta, so signatures may change.
2. **Let the compiler be the reviewer.** After each ported unit run `cargo check` or `cargo test` and fix what it reports. Most PHP-habit mistakes show up as "no method named ..." errors that point at the exact line.
3. **Say what has no equivalent** instead of inventing one (see the list below).

## Concept map

| Laravel PHP | Laravel Rust |
|---|---|
| `php artisan ...` | `laravel ...` CLI (`laravel migrate`, `laravel dev`, `laravel make:migration`, `laravel route:list`, `laravel queue:work`); in production `./app queue:work` |
| `composer.json` | `Cargo.toml` (database drivers and extras such as `reverb` are Cargo features) |
| `routes/web.php`, `api.php`, `channels.php` | `src/routes/web.rs`, `api.rs`, `channels.rs` |
| Controller class | handler functions in `src/http/handlers/*.rs` |
| `route('name')` | `route!(handler, &model)` and `redirect!(handler)` macros, checked at compile time |
| Route model binding | take the model as a handler parameter (`monitor: Monitor`); 404 is automatic |
| FormRequest + `rules()` | `#[laravel::input]` struct with `#[validate(...)]` fields |
| `$fillable` / `$guarded` | `fills = Model` on the input struct plus `create!(Model { ..input })` |
| Eloquent model | `#[model]` struct with typed fields |
| Casts / enums / JSON columns | typed fields: `db::Enum`, `db::Json`, `db::Embed`, `Decimal`, `Uuid`, `Encrypted<T>` |
| `->with('rel')` | `.with(Model::rel)`; **there is no lazy loading** |
| Query builder / `where()` | `Model::query().filter(Model::col.eq(x) & ...)` |
| `DB::raw` / raw SQL | `db::query!("... {var} ...")`, which binds captures as parameters |
| Migration with `up()`/`down()` | `pub async fn migrate(tx)` only; **forward-only, no rollback** |
| Job + `ShouldQueue` + `SerializesModels` | `#[derive(Queueable)]` struct + `#[job] impl` (models are stored by primary key automatically) |
| Event / Listener | `#[derive(Event)]`, `#[listener]` functions in `src/listeners/` |
| Broadcasting | `#[event(broadcast(..))]`; Reverb server included behind the `reverb` feature |
| Policy | `#[policy] impl` colocated with the model; `user.authorize(Policy::ability, &model).await?` |
| Mailable | `#[derive(Mailable)]` struct; Resend and SES transports |
| Artisan command | `#[command("name:here")] async fn` |
| Scheduler | `#[schedule::tasks] fn schedule(schedule: &mut Schedule)` |
| Model factory | `#[factory(Model)]` colocated with the model; `Model::factory().create().await?` |
| Pest / PHPUnit | `#[laravel::test]` with an `Application` argument |
| Blade | built-in views (MiniJinja) under `resources/views/`, or Inertia pages |
| Inertia (PHP adapter) | built in: `inertia::render("Page", props! { ... })` |
| `config/*.php` | typed sections in `src/config/` plus `.env` |
| Cache, session, filesystem | all present: memory/database/Redis cache, sessions, local and S3-compatible storage |
| Social login (Socialite-like) | built in for Google, GitHub, Microsoft |
| Feature flags (Pennant-like) | built in (`laravel::feature::table!()`) |

## PHP habits that break

- **Lazy loading.** Accessing `$post->comments` and letting it query is gone. Declare the relation with `#[has_many]` / `#[belongs_to]` and load it with `.with(...)` up front. Audit every PHP loop that touched a relation.
- **Mass assignment.** No `$fillable`. An input struct only fills the columns it declares, so extra request keys are ignored.
- **Authorization on input.** Every input struct must declare `#[validate(anyone)]`, `#[validate(authenticated)]`, or a custom `authorize` function, or it will not compile. Port the old `authorize()` method deliberately.
- **Partial updates.** Use `Sometimes<T>` for PATCH-style fields (omitted vs present); `Sometimes<Option<T>>` when the client may explicitly clear a column with null.
- **Faker.** The Rust `Faker` methods take no arguments: `fake.sentence()`, not `fake.sentence(5)`.
- **Test helpers.** `acting_as` and `from` chain after the verb: `app.post("/ideas").acting_as(&user)`, not `app->actingAs($user)->post(...)`.
- **Dropping fakes.** `let _ = queue::fake();` drops the fake immediately. Bind it: `let queues = queue::fake();`.
- **Current user.** In middleware or handlers use the request/extractor APIs (`request.user().await?` returns an `Option<User>`, or an `Authenticated(user): Authenticated<User>` handler parameter), not guessed PHP-style auth calls.
- **Secrets.** `PasswordHash` and `RememberToken` do not implement `Serialize`; mark them `#[serde(skip)]` on `User`.
- **Workflow names.** Give `#[workflow(name = "...")]` an explicit name so renaming the struct never orphans runs stored in the database.

## No equivalent (say so plainly)

- **Livewire**: there is no Rust port. Replace with Inertia v3 (React, Vue or Svelte) using live props (refresh on broadcast events), polling and deferred props, or with server-rendered views plus htmx or Alpine.
- **Flux UI (Livewire)**: use Flux for React; there is an official starter kit, `laravel/laravel-rust-flux-react`.
- **Raw SMTP mail**: not bundled. Use Resend or SES, or write a custom transport.
- **Migration rollbacks** (`down()`, `migrate:rollback`): write a new forward migration.
- **Composer packages** (Filament, Nova, Cashier, Spatie packages and so on): none carry over. Look for a Rust crate or rebuild the feature. I have not confirmed Rust equivalents for Horizon, Telescope or Pulse; tracing via OpenTelemetry is built in.

## Porting workflow

1. **Inventory** the PHP app: routes, models and relations, form requests, jobs, events, mail, policies, Blade/Livewire views, scheduled tasks, packages. Flag Livewire and package dependencies first because they decide feasibility.
2. **Pick a strategy.**
   - *Incremental (recommended for anything mature):* run a Rust app next to the PHP app against the same database (Laravel Cloud allows a PHP and a Rust app in one org and region to share a managed Postgres or MySQL database). Move hot endpoints or queue processors first. Decide which app owns migrations.
   - *Full rewrite:* only for small apps.
3. **Port in this order:** migrations/schema, then models and relations, then input structs, then handlers and routes, then jobs/mail/events/commands/schedule, then frontend (Inertia pages mostly carry over; Blade pages need rewriting), then tests.
4. **Verify after each layer** with `cargo test`, `cargo clippy --all-targets`, and for Inertia apps `npm run types:check` and `npm run build`.
5. **Report back** with: the Rust code, a short list of semantic differences the user should know about (lazy loading, authorization, rollbacks), and anything left unported.

For side-by-side examples (model, FormRequest, controller, job, policy, test), read [references/php-to-rust-examples.md](references/php-to-rust-examples.md). For general Rust code patterns, use the [`laravel-rust-cheatsheet`](../laravel-rust-cheatsheet/SKILL.md) skill.

---
name: laravel-rust-cheatsheet
description: >
  Reference for writing idiomatic Laravel Rust code, covering routes and handlers, `#[laravel::input]`
  validation, `#[model]` structs and typed queries, forward-only migrations, `create!`/`update!`,
  policies, Inertia responses, queued jobs, durable `#[workflow]`s, events and broadcasting,
  `#[command]` and scheduling, concurrency helpers (`task::try_join!`), and `#[laravel::test]` testing.
  Make sure to use this skill whenever the user asks you to write, explain, review, or debug Laravel
  Rust code (Axum/Tokio-based, `laravel-rust` crate), especially when the project's own `.agents/skills`
  or bundled docs are not available in the conversation. Not for Laravel PHP.
metadata:
  author: yash
  version: "1.0"
  scope: "laravel-rust, rust, axum, tokio, orm, postgresql, migrations, inertia, testing"
---

# Laravel Rust cheatsheet

Patterns for the official Laravel Rust framework (`laravel-rust` 0.1.x, beta). Everything here is compiled from the launch material and a community walkthrough, so treat it as a starting point.

> **Sibling Standards:**
> - For project setup, CLI commands, database drivers, and deployment, see [`laravel-rust-getting-started`](../laravel-rust-getting-started/SKILL.md).
> - For porting or migrating an existing Laravel PHP app to Rust, see [`laravel-rust-from-php`](../laravel-rust-from-php/SKILL.md).

**Verify before you trust it.** If a project is open, read its `AGENTS.md` and run `.agents/skills/writing-laravel-rust-apps/scripts/docs-path.sh` to find the bundled docs for the installed version, and prefer those over this file. The project also has seven built-in skills (`writing-laravel-rust-apps`, `database-and-models`, `validation-and-input`, `auth-and-authorization`, `queues-and-workflows`, `testing-laravel-rust-apps`, `inertia-frontend`) that take priority over this one. Signatures I'm unsure about are marked "check the docs".

## Where things live

Routes in `src/routes/{web,api,channels}.rs`; handlers in `src/http/handlers/`; models (with their factory and policy) in `src/models/`; jobs, workflows, events, listeners, console commands in their own folders under `src/`; migrations in `database/migrations/`; tests in `tests/`. Declare each module in `src/lib.rs` or the folder's `mod.rs`; after that, attribute-based discovery registers it.

## App wiring (`src/app.rs`)

```rust
pub fn configure() -> ApplicationBuilder {
    Application::configure()
        .with_migrations(laravel::db::migrations!("database/migrations"))
        .with_auth(|auth, _| { auth.session::<model::Users<User>>(); })
        .with_routing(|routing, _| {
            routing.web(routes::web::routes)
                   .api(routes::api::routes)
                   .channels(routes::channels::routes)
                   .health("/up");
        })
        .with_middleware(|middleware, _| {
            middleware.web(|web| { web.append(inertia::middleware(HandleInertiaRequests)); });
        })
}
```

Web routes get sessions, encrypted cookies, CSRF and Inertia middleware. API routes are stateless and prefixed with `/api`.

## Routes and handlers

```rust
use laravel::prelude::*;

pub fn routes(route: &mut Router) {
    route.get("/", ideas::index);
    route.middleware(Authenticate).group(|route| {          // laravel::auth::{Authenticate, RedirectIfAuthenticated}
        route.post("/ideas", ideas::store);
        route.delete("/ideas/{idea}", ideas::destroy);       // {idea:slug} binds a custom column
    });
    route.fallback(async || laravel::abort(404));
}
```

- A handler parameter of a model type (`idea: Idea`) loads the row by primary key and returns 404 if missing.
- `Authenticated(user): Authenticated<User>` guarantees a signed-in user.
- `Valid(input): Valid<MyInput>` runs validation before the body executes.
- Return `laravel::Result<T>` where `T` can be `Json<..>`, `(StatusCode, Json<..>)`, `Redirect`, an Inertia `Page`, and so on.
- Generate URLs from handlers: `route!(posts::show, &post)`, `redirect!(posts::index)`. Renaming a handler breaks the build instead of leaving a stale string.

## Input structs and validation

```rust
#[laravel::input(fills = Post)]
#[validate(authenticated)]                 // anyone | authenticated | custom authorize fn; required
pub struct StorePost {
    #[validate(required, max_length(120))]
    pub title: String,
    #[validate(required, url, unique(Post::url))]
    pub url: String,
    #[validate(min_value(10), max_value(3600))]
    pub interval_seconds: Sometimes<i64>,  // Missing vs Present(v); Sometimes<Option<T>> to allow explicit null
}
```

`fills = Post` makes it a fill struct, so `create!(Post { ..input })` only writes the declared columns. Use `Password` for plaintext password inputs (redacted in logs). Failure behavior: browsers are redirected back with errors and old input; JSON clients get 422.

## Models and queries

```rust
#[model]
pub struct Idea {
    pub id: i64,
    pub user_id: i64,
    pub title: String,
    #[default] pub votes: i64,
    #[default] pub status: IdeaStatus,       // enum deriving `Enum`
    pub created_at: Timestamp,
    pub updated_at: Timestamp,

    #[belongs_to] pub user: BelongsTo<User>,
    #[has_many]   pub votes_rel: HasMany<IdeaVote>,
}
```

```rust
let open = Idea::query()
    .filter(Idea::status.eq(IdeaStatus::Open) & Idea::votes.lte(10))   // & | ! combine conditions
    .order_by(Idea::id.asc())                                          // other operators/orderings: check the docs
    .with(Idea::user)                                                  // eager load, no lazy loading
    .get().await?;
let one = Idea::find(id).await?;            // Option<Idea>
let n = Idea::query().count().await?;
let first = Idea::query().filter(...).first().await?;
```

Write with macros:

```rust
let idea = create!(Idea { user_id: user.id, title }).await?;
update!(idea { status: IdeaStatus::Shipped }).await?;
update!(idea { votes += 1 }).await?;          // atomic SQL increment
idea.delete().await?;
```

Other pieces:

- Transactions: `db::transaction(async |_tx| { ...; Ok(()) }).await?`
- Raw SQL, safely bound: `db::query!("SELECT * FROM ideas WHERE status = {status} AND id IN {...ids}")`
- Rich types: `db::Enum`, `db::Json`, `db::Embed`, `Decimal`, `Uuid` (v7), `Ulid`, `IpAddr`, `Encrypted<T>`, `Vector`, `PasswordHash`, `RememberToken`. `PasswordHash` and `RememberToken` are not serializable; mark them `#[serde(skip)]` on `User`.
- Factories live with the model: `#[factory(Idea)] pub struct IdeaFactory;` with `fn definition(fake: &mut Faker) -> impl IntoCreate<Idea>` using `create!(...)`. Faker methods take no arguments (`fake.sentence()`). State helpers: `self.state(|m, _| m.status(IdeaStatus::Shipped))`. Use `Idea::factory().create().await?`.

## Migrations (forward-only)

```rust
use laravel::db::AnyTransaction;

pub async fn migrate(tx: &mut AnyTransaction<'_>) -> laravel::Result<()> {
    tx.schema().create("checks", |table| {
        table.id();
        table.foreign_id("monitor_id").constrained().cascade_on_delete();
        table.integer("status_code");
        table.boolean("ok");
        table.text("error").nullable();
        table.string("slug").length(64).unique();
        table.timestamps();
        table.index(["monitor_id", "created_at"]);
    }).await
}
```

Create with `laravel make:migration create_checks_table`. There is no `down()`; to undo a change write a new migration. PostgreSQL is the default database driver; migrations are transactional on PostgreSQL (and SQLite) and compiled into the binary (`build.rs` rebuilds when one is added). Framework tables are macros: `laravel::queue::tables!();`, `laravel::workflow::tables!();`, `laravel::feature::table!();`.

## Policies

```rust
pub struct IdeaPolicy;

#[policy]
impl IdeaPolicy {
    pub fn delete(user: &User, idea: &Idea) -> bool { user.is_admin || user.id == idea.user_id }
    pub fn update_status(user: &User, _i: &Idea) -> Access {
        if user.is_admin { Access::allow() } else { Access::deny("Admins only.") }
    }
}
// in a handler
user.authorize(IdeaPolicy::update_status, &idea).await?;
```

## Inertia

```rust
pub async fn index() -> laravel::Result<Page> {
    let (ideas, total) = task::try_join!(Idea::query().get(), Idea::query().count())?;
    Ok(inertia::render("Ideas/Index", props! { ideas, total }))
}
```

Pages are React/Vue/Svelte components under `resources/js/pages/` (new apps use React 19 + TypeScript). Share data on every page from `HandleInertiaRequests`; get the user there with `let user: Option<User> = request.user().await?;`. Supported: deferred props, live props (refresh on broadcast events), prefetch, polling, flash data, history encryption, SSR (`npm run build:ssr`). A server-rendered alternative lives in `resources/views/`.

## Concurrency helpers

`laravel::task` carries app context and tracing spans: `task::try_join!(a, b, c)?`, `task::select!` (race and cancel the loser), `task::map(items, 5, async |item| ...)` (capped concurrency, order preserved), `task::timeout(5.seconds(), fut)`, `task::background(async move { ... })` (post-response work), `task::spawn_blocking(...)` for CPU-heavy work. Duration helpers like `5.seconds()` come from the `ToSpan` trait (`laravel::time::ToSpan` if the prelude doesn't cover it). The HTTP client is `laravel::http::client::get(url)`.

## Background work, events, commands, mail

Jobs, workflows, events, listeners, console commands, scheduling and mail are in [references/background-and-events.md](references/background-and-events.md). Read it when the task touches any of those.

## Testing

See [references/testing.md](references/testing.md) for `#[laravel::test]`, HTTP assertions, fakes, factories, auth in tests and time travel. Typical verification loop after changes: `cargo test`, `cargo clippy --all-targets`, and for Inertia apps `npm run types:check` and `npm run build`.

## Working style

- Prefer the compiler's feedback over guessing: when a method name is rejected, read the matching bundled doc page rather than trying PHP-style variants.
- Keep a model, its factory and its policy in the same file; split custom verbs into sub-resource handlers (`idea_votes::store`, `idea_statuses::update`) rather than one large handler file.
- When uncertain about an API, say so and point to the docs path instead of presenting a guess as fact.

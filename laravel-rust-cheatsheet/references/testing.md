# Testing Laravel Rust apps

Contents: the test attribute, HTTP assertions, fakes, factories, authentication, workflows and time, verification loop, pitfalls.

Based on the Laravel Rust launch material and a community walkthrough for `laravel-rust` 0.1.x. Confirm assertion names against the bundled `testing` docs page before using an assertion not shown here.

## Basics

Every `#[laravel::test]` boots an isolated in-memory application with its own database (via `refresh_database()` in `src/testing.rs`), cache and controllable clock. Cargo runs tests in parallel without port conflicts. Tests live in `tests/*.rs` and import the app crate as `app` (the library name is always `app`).

```rust
use laravel::queue;
use laravel::testing::prelude::*;

use app::jobs::RunCheck;
use app::models::{Monitor, MonitorStatus};

#[laravel::test]
async fn creating_a_monitor_persists_and_queues_a_check(app: Application) -> laravel::Result<()> {
    let queues = queue::fake();            // bind to a variable

    app.post("/api/monitors")
        .json(json!({ "name": "Blog", "url": "https://example.com", "interval_seconds": 30 }))
        .await
        .assert_created()
        .assert_json_path("name", "Blog")
        .assert_json_path("status", "up");

    queues.assert_pushed::<RunCheck>();
    Ok(())
}
```

Tests that return nothing can omit the `Result` return type (see `invalid_monitor_payload_returns_422` below).

## HTTP assertions seen in practice

```rust
app.post("/api/monitors").json(json!({ "name": "", "url": "not-a-url" }))
    .await
    .assert_unprocessable()                          // 422
    .assert_invalid(&["name", "url"]);               // fields that failed validation

app.patch(format!("/api/monitors/{}", monitor.id))
    .json(json!({ "status": "paused" }))
    .await
    .assert_ok()
    .assert_json_path("status", "paused");
```

Others used: `assert_created()`, `assert_ok()`, `assert_json_path(path, value)`. For 403, 404, redirects and so on, look up the exact assertion names in the testing docs instead of guessing.

## Authentication and request modifiers

Modifiers chain **after** the verb, not before it:

```rust
app.post("/ideas").acting_as(&user).json(json!({ "title": "Dark mode" })).await.assert_created();
app.post("/login").from("/login").json(json!({ ... })).await;   // sets the referer for back-redirects
```

PHP-style `app.acting_as(&user).post(...)` does not compile.

## Factories

```rust
let monitor = Monitor::factory().create().await?;
let down = Monitor::factory().down().create().await?;     // custom state defined on the factory
```

Define factories next to the model with `#[factory(Model)]`. Inside `definition`, `fake` methods take no arguments (`fake.word()`, `fake.sentence()`, `fake.unique().word()`).

## Fakes

`queue::fake()` returns a handle. Keep it alive for the whole test:

```rust
let queues = queue::fake();     // correct
// let _ = queue::fake();       // WRONG: `_` drops it immediately and disables the fake
```

Then assert with `queues.assert_pushed::<MyJob>()`. Similar fakes exist for other services (mail, events and so on); check the docs for their names.

## Workflows and time travel

```rust
#[laravel::test]
async fn outage_escalates_if_monitor_stays_down(app: Application) -> laravel::Result<()> {
    let monitor = Monitor::factory().down().create().await?;

    let run = app.workflow(EscalateOutage { monitor_id: monitor.id }).await;
    run.assert_step_ran("send initial alert");
    run.assert_sleeping();

    app.travel(5.minutes());       // move the controllable clock forward
    run.advance().await;

    run.assert_step_ran("send escalation alert");
    run.assert_completed_with("escalated".to_string());
    Ok(())
}
```

## Verification loop

After a change, run in this order and fix what each reports:

```bash
cargo test
cargo clippy --all-targets
npm run types:check      # Inertia/TypeScript apps
npm run build            # frontend bundle
```

Incremental test rebuilds are typically around a second, and the in-memory test apps run quickly, so run tests often.

## Pitfalls

- Binding the fake: never `let _ = queue::fake();`.
- Modifier order: verb first, then `.acting_as(...)` / `.from(...)`.
- Faker takes no arguments.
- Remember the crate is `app` in test imports even if the package was renamed.
- New migrations need a rebuild (`build.rs` handles it), and tests use `refresh_database()` from `src/testing.rs` for a clean schema.
- A test that touches an input struct must satisfy its authorization attribute: an `authenticated` input needs `.acting_as(&user)`.

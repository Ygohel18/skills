# Jobs, workflows, events, commands, scheduling, mail

Contents: queued jobs, durable workflows, events and broadcasting, console commands, scheduling, mail.

Patterns come from the Laravel Rust launch material and a community walkthrough for `laravel-rust` 0.1.x. Confirm exact signatures in the bundled docs (`docs-path.sh`), especially for retries, job middleware, chains, batches and mail sending, which are only named here and not shown.

## Queued jobs

```rust
use laravel::queue::{Queueable, job};
use laravel::prelude::*;

#[derive(Queueable)]
pub struct RunCheck {
    pub monitor: Monitor,     // serialized as its primary key; fresh row reloaded before handle()
}

#[job]
impl RunCheck {
    async fn handle(mut self) -> laravel::Result<()> {
        // work; use `?` freely
        Ok(())
    }
}

// dispatch from anywhere
RunCheck { monitor: monitor.clone() }.dispatch().await?;
```

- No registration: once the module is declared in `lib.rs`/`mod.rs`, jobs are discovered automatically.
- Drivers share one API: database, Redis, Amazon SQS, and Laravel Cloud managed queues. Create the database queue tables with `laravel::queue::tables!();` in a migration.
- Extras that exist: service injection via `Inject<T>`, retries, job middleware, chains, batches (check the queues page for syntax).
- Run a worker with `laravel queue:work` (or `./app queue:work` in production). `laravel dev` already starts one locally.

## Durable workflows

For flows that span minutes to weeks (onboarding sequences, outage escalation, approvals). Write the whole flow as one async function; each step runs once and its result is saved, and sleeping consumes no worker resources. Workflows run on your existing queue workers.

```rust
use laravel::queue::Queueable;
use laravel::time::ToSpan;
use laravel::workflow::{Run, workflow};

#[derive(Queueable)]
pub struct EscalateOutage { pub monitor_id: i64 }

#[workflow(name = "monitors.escalate_outage")]     // always set an explicit name
impl EscalateOutage {
    async fn handle(self, run: &Run) -> laravel::Result<String> {
        run.step("send initial alert", async {
            tracing::warn!(monitor_id = self.monitor_id, "monitor down");
            Ok::<_, laravel::Error>(())
        }).await?;

        run.sleep(5.minutes()).await?;

        let still_down = run.step("check monitor status", async {
            let m = Monitor::find(self.monitor_id).await?;
            Ok::<_, laravel::Error>(matches!(m.map(|m| m.status), Some(MonitorStatus::Down)))
        }).await?;

        if still_down {
            run.step("send escalation alert", async { Ok::<_, laravel::Error>(()) }).await?;
            return Ok("escalated".into());
        }
        Ok("recovered".into())
    }
}

// start one
EscalateOutage { monitor_id }.start().await?;
```

- Step names identify saved results, so keep them stable.
- Create the workflow tables with `laravel::workflow::tables!();` in a migration.
- Waiting on outside input: `run.wait_for(token)` for webhooks, and signed resume URLs (`/_workflow/resume`) for human approval links.
- Inspect runs: `laravel workflow:list`, `workflow:show`, `workflow:retry`, `workflow:cancel`.

## Events and broadcasting

```rust
use laravel::event::Event;

#[derive(Event)]
#[event(broadcast(public = "monitors"))]            // or private = "orders.{order_id}"
pub struct MonitorStatusChanged {
    pub monitor_id: i64,
    pub name: String,
    pub status: MonitorStatus,
    pub latency_ms: i64,
}

MonitorStatusChanged { monitor_id, name, status, latency_ms }.dispatch().await?;
```

- Only `pub` fields go over the wire; `pub(crate)` and private fields are not broadcast.
- Authorize private and presence channels in `src/routes/channels.rs`, using the same extractors and route model binding as HTTP handlers.
- Listeners are `#[listener]` functions in `src/listeners/`.
- Realtime server: enable the `reverb` Cargo feature, then run `laravel reverb:start` locally (Pusher protocol, works with Laravel Echo and the `useEcho` React hook). On Laravel Cloud, switch env vars to managed Reverb.
- Inertia "live props" re-fetch a page when a matching broadcast event fires.

## Console commands

```rust
use laravel::console::{Console, command};

/// Print a summary of all registered monitors      <- doc comment becomes the description
#[command("monitors:summary")]
async fn monitors_summary(console: &mut Console) -> laravel::Result<()> {
    for m in Monitor::query().order_by(Monitor::id.asc()).get().await? {
        console.line(format!("[#{}] {}", m.id, m.name));
    }
    Ok(())
}
```

Run with `laravel monitors:summary`; list all with `laravel list`.

## Scheduling

```rust
use laravel::schedule::{self, Schedule};

#[schedule::tasks]
fn schedule(schedule: &mut Schedule) {
    schedule.call(dispatch_due_checks).every_minute();
}

async fn dispatch_due_checks() -> laravel::Result<()> {
    for monitor in Monitor::query().filter(Monitor::status.ne(MonitorStatus::Paused)).get().await? {
        RunCheck { monitor }.dispatch().await?;
    }
    Ok(())
}
```

On a plain server add one cron entry that runs `./app schedule:run` every minute. On Laravel Cloud the built-in scheduler handles it, including waking an app that scaled to zero. Other cadences besides `every_minute()` exist; check the scheduling page.

## In-process ticks

For state that lives inside one process (buffered metrics, view counters), register repeating in-process ticks that run on an interval and execute a final time during graceful shutdown. See the concurrency/tasks page for the exact API.

## Mail

Typed mailable structs: derive `Mailable`, pass fields to a template, and Laravel renders both HTML and plain-text versions. Transports: Resend and Amazon SES (first-party), mailer failover, attachments, and a local `log` mailer for development. Raw SMTP is not bundled (write a custom transport if needed). Returning a mailable from a local-only route previews it in the browser. Check the mail page for the exact send/queue call.

## Other built-ins worth knowing

OpenTelemetry tracing (enable the `opentelemetry` feature, set `OTEL_EXPORTER_OTLP_ENDPOINT`; requests, SQL with literals redacted, cache, outgoing HTTP, jobs and workflow steps emit spans), social login (Google, GitHub, Microsoft), persistent feature flags, server-rendered `<head>` metadata, file storage (local and S3-compatible), encryption.

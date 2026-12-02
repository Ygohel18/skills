# Side-by-side: Laravel PHP to Laravel Rust

Contents: migration, model, form request + controller, policy, job, test.

The Rust snippets follow code shown in the Laravel Rust launch material and a detailed community walkthrough written against `laravel-rust` 0.1.x. Because the framework is in beta, confirm signatures against the bundled docs (`docs-path.sh`) before relying on them.

## Migration

PHP:

```php
Schema::create('monitors', function (Blueprint $table) {
    $table->id();
    $table->string('name', 120);
    $table->string('url')->unique();
    $table->integer('interval_seconds')->default(60);
    $table->integer('last_latency_ms')->nullable();
    $table->timestamps();
});
// plus a down() that drops the table
```

Rust (`database/migrations/<timestamp>_create_monitors_table.rs`, forward-only):

```rust
use laravel::db::AnyTransaction;

pub async fn migrate(tx: &mut AnyTransaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .create("monitors", |table| {
            table.id();
            table.string("name").length(120);
            table.string("url").unique();
            table.integer("interval_seconds").default(60);
            table.integer("last_latency_ms").nullable();
            table.timestamps();
        })
        .await
}
```

Framework tables (queues, cache, workflows, feature flags) are one macro line, e.g. `laravel::workflow::tables!();` or `laravel::queue::tables!();`.

## Model

PHP:

```php
class Monitor extends Model
{
    protected $fillable = ['name', 'url', 'interval_seconds'];
    protected $casts = ['status' => MonitorStatus::class];

    public function checks(): HasMany { return $this->hasMany(Check::class); }
}
```

Rust:

```rust
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize, Enum)]
#[serde(rename_all = "snake_case")]
pub enum MonitorStatus { Up, Down, Paused }

#[model]
pub struct Monitor {
    pub id: i64,
    pub name: String,
    pub url: String,
    #[default]
    pub interval_seconds: i64,
    #[default]
    pub status: MonitorStatus,
    pub created_at: Timestamp,
    pub updated_at: Timestamp,

    #[has_many]
    pub checks: HasMany<Check>,
}
```

Differences: no `$fillable` (the input struct decides what is writable), casts become field types, and the relation must be loaded explicitly with `.with(Monitor::checks)`.

## FormRequest + controller

PHP:

```php
class StoreMonitorRequest extends FormRequest
{
    public function authorize(): bool { return true; }
    public function rules(): array
    {
        return [
            'name' => ['required', 'max:120'],
            'url' => ['required', 'url', 'unique:monitors,url'],
            'interval_seconds' => ['sometimes', 'integer', 'min:10', 'max:3600'],
        ];
    }
}

public function store(StoreMonitorRequest $request)
{
    $monitor = Monitor::create($request->validated());
    RunCheck::dispatch($monitor);
    return response()->json($monitor, 201);
}
```

Rust:

```rust
#[laravel::input(fills = Monitor)]
#[validate(anyone)]            // the old authorize(); required, or it won't compile
pub struct StoreMonitor {
    #[validate(required, max_length(120))]
    pub name: String,
    #[validate(required, url, unique(Monitor::url))]
    pub url: String,
    #[validate(min_value(10), max_value(3600))]
    pub interval_seconds: Sometimes<i64>,
}

pub async fn api_store(
    Valid(input): Valid<StoreMonitor>,
) -> laravel::Result<(StatusCode, Json<Monitor>)> {
    let monitor = create!(Monitor { ..input }).await?;
    RunCheck { monitor: monitor.clone() }.dispatch().await?;
    Ok((StatusCode::CREATED, Json(monitor)))
}
```

The handler body only runs after validation passes. On failure, API clients get a 422 JSON response and browsers are redirected back with errors.

Route model binding, update and delete:

```rust
route.get("/monitors/{monitor}", monitors::api_show);   // {monitor:slug} binds on a custom column

pub async fn api_update(mut monitor: Monitor, Valid(input): Valid<UpdateMonitor>)
    -> laravel::Result<Json<Monitor>> {
    update!(monitor { ..input }).await?;
    Ok(Json(monitor))
}

pub async fn api_destroy(monitor: Monitor) -> laravel::Result<StatusCode> {
    monitor.delete().await?;
    Ok(StatusCode::NO_CONTENT)
}
```

Atomic counters and transactions:

```rust
db::transaction(async |_tx| {
    // ...
    update!(idea { votes += 1 }).await?;   // generates an atomic SQL increment
    Ok(())
}).await?;
```

## Policy

PHP:

```php
public function updateStatus(User $user, Idea $idea): Response
{
    return $user->is_admin
        ? Response::allow()
        : Response::deny('Only administrators can change roadmap status.');
}
```

Rust (colocated in the model file):

```rust
pub struct IdeaPolicy;

#[policy]
impl IdeaPolicy {
    pub fn update_status(user: &User, _idea: &Idea) -> Access {
        if user.is_admin { Access::allow() }
        else { Access::deny("Only administrators can change roadmap status.") }
    }

    pub fn delete(user: &User, idea: &Idea) -> bool {
        user.is_admin || user.id == idea.user_id
    }
}

// in a handler
user.authorize(IdeaPolicy::update_status, &idea).await?;
```

## Job

PHP:

```php
class RunCheck implements ShouldQueue
{
    use Queueable, SerializesModels;
    public function __construct(public Monitor $monitor) {}
    public function handle(): void { /* ... */ }
}
RunCheck::dispatch($monitor);
```

Rust:

```rust
#[derive(Queueable)]
pub struct RunCheck {
    pub monitor: Monitor,   // stored as its primary key, reloaded before handle() runs
}

#[job]
impl RunCheck {
    async fn handle(mut self) -> laravel::Result<()> {
        // ...
        Ok(())
    }
}

RunCheck { monitor }.dispatch().await?;
```

Jobs are auto-discovered once their module is declared; nothing to register. Retries, middleware, chains, batches and `Inject<T>` service injection exist; see the queues page of the docs for exact syntax.

## Test

PHP (Pest):

```php
it('creates a monitor and queues a check', function () {
    Queue::fake();
    $this->postJson('/api/monitors', ['name' => 'Blog', 'url' => 'https://example.com'])
        ->assertCreated()
        ->assertJsonPath('name', 'Blog');
    Queue::assertPushed(RunCheck::class);
});
```

Rust:

```rust
use laravel::queue;
use laravel::testing::prelude::*;
use app::jobs::RunCheck;

#[laravel::test]
async fn creating_a_monitor_queues_a_check(app: Application) -> laravel::Result<()> {
    let queues = queue::fake();   // bind it; `let _ =` would drop the fake

    app.post("/api/monitors")
        .json(json!({ "name": "Blog", "url": "https://example.com" }))
        .await
        .assert_created()
        .assert_json_path("name", "Blog");

    queues.assert_pushed::<RunCheck>();
    Ok(())
}
```

Each `#[laravel::test]` boots an isolated in-memory app with its own database, cache and controllable clock, and Cargo runs tests in parallel. Authenticated requests chain after the verb: `app.post("/ideas").acting_as(&user)`.

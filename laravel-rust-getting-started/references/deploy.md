# Deploying a Laravel Rust app

Contents: self-hosting, Laravel Cloud, sharing a database with a PHP app, caveats.

## Self-hosting (single binary)

```bash
npm run build              # frontend bundle into public/
cargo build --release      # one binary in target/release/<app>
```

A real SQLite + Reverb + Inertia app compiled to a binary of roughly 40 MB with about 20-30 MB of idle memory. The binary holds the web server, queue worker, scheduler, console commands and migrations.

Ship the binary together with:

- `public/` (built assets)
- `resources/views/` (templates and the Inertia root view)
- `storage/` (only if you use the local disk)

Set the environment:

```dotenv
APP_ENV=production
APP_DEBUG=false
APP_KEY=<fresh key from `laravel key:generate`>
SERVER_HOST=0.0.0.0
DB_CONNECTION=pgsql
DATABASE_URL=postgres://user:password@127.0.0.1:5432/my_app
```

Run:

```bash
./my-app migrate --force   # migrations are compiled in; no source files needed
./my-app                   # starts the web server
```

Other processes:

- Queue worker: `./my-app queue:work`, kept alive by systemd (or similar) next to the web server.
- Scheduler: one cron line calling `./my-app schedule:run` every minute.
- Restarts: the app handles `SIGTERM` gracefully, draining in-flight requests (20 seconds by default), so rolling restarts are safe.

## Laravel Cloud

Push the repo to GitHub and connect it. Cloud detects Laravel Rust and offers managed Postgres or MySQL, Valkey caches, scale-to-zero compute, managed queues, managed Reverb WebSockets, object storage and a built-in scheduler.

Typical commands:

```bash
# Build
cargo build --release
npm ci && npm run build

# Deploy
my-app migrate --force
```

Replace `my-app` with the package name from `Cargo.toml`.

## Gradual adoption next to a PHP app

On Laravel Cloud, a Laravel PHP app and a Laravel Rust app in the same organization and region can attach to the same managed PostgreSQL or MySQL database. That allows moving heavy endpoints or background processors to Rust one route at a time while the PHP app keeps running. Both apps must agree on the schema, so decide which app owns migrations.

## Caveats

- Cold Cloud builds take around three minutes because release builds do type checking, macro expansion and LLVM optimization. Use build caching if you deploy many small changes.
- Cloud's managed queues are wired for Laravel Rust, Laravel PHP, Symfony and Rails; other Rust frameworks that run on Cloud do not get managed queues.
- Raw SMTP is not bundled for mail. Use the first-party Resend or Amazon SES transports, or write a custom transport.
- Verify these steps against the version-matched docs (`docs-path.sh` inside a project, or laravel.com/rust/docs) because the framework is in beta.

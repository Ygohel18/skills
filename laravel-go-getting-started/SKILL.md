---
name: laravel-go-getting-started
description: >
  Set up, scaffold, run, and ship a new Laravel for Go project (the official Laravel framework for Go,
  built on `net/http`, `github.com/laravel/go` skeleton, and `github.com/laravel/go-framework`).
  Make sure to use this skill whenever the user mentions Laravel Go, Laravel for Go, `laravel/go`,
  `laravel/go-framework`, `go run . key:generate`, `go run . migrate`, choosing a database driver
  for Laravel for Go, the Laravel for Go project layout, or building/deploying a Laravel for Go binary
  on Laravel Cloud, even if they never say "getting started". Do not use for Laravel PHP, and do not
  use for community ports like Goravel (`goravel/goravel`) or Larago.
metadata:
  author: yash
  version: "1.0"
  scope: "laravel-go, setup, scaffolding, cli, database, postgresql, deployment, laravel-cloud"
---

# Laravel for Go: getting started

Laravel for Go is the official Go framework from the Laravel team (`github.com/laravel/go` skeleton + `github.com/laravel/go-framework`). It is built directly on Go's standard `net/http` package (`*web.Request` embeds `*http.Request` and implements `context.Context`), keeping Laravel conventions (routing, middleware, sessions, validation, models, migrations, queues, Inertia) in idiomatic Go.

> **Sibling Standards:**
> - For idiomatic Laravel for Go code patterns and APIs, see [`laravel-go-cheatsheet`](../laravel-go-cheatsheet/SKILL.md).
> - For porting or migrating an existing Laravel PHP app to Go, see [`laravel-go-from-php`](../laravel-go-from-php/SKILL.md).

It is an early `v0.1.x` release, so APIs can evolve before 1.0. That drives the most important rule in this skill:

**Inside a scaffolded project, the project's own docs and `.agents/skills/` beat anything in this skill or in your memory.** New `laravel/go` apps ship seven built-in agent skills under `.agents/skills/` (`writing-laravel-go-apps`, `database-and-models`, `validation-and-input`, `auth-and-authorization`, `queues-and-workflows`, `testing-laravel-go-apps`, `inertia-frontend`), and `github.com/laravel/go-framework` includes Markdown docs under `docs/`. Read those local files when working inside a project rather than guessing Laravel PHP or Goravel APIs.

## Make sure it is the right framework

Several Go projects use Laravel-inspired names:

- **Official**: skeleton `github.com/laravel/go`, framework `github.com/laravel/go-framework`, module `app` (by default), `go run . <command>` CLI.
- **Community ports (different codebases & APIs)**: **Goravel** (`github.com/goravel/goravel`, uses `facades.*`, `artisan`), **Larago** (`larago-go/larago`, uses Gin + GORM).

If the user's imports or commands (`facades.Schema()`, `gorm.Model`, `artisan`) do not match `github.com/laravel/go-framework`, say so and ask which framework they mean before giving instructions.

## Prerequisites

- Go **1.27** or newer
- Node.js **22.18+**
- PostgreSQL (default database)

## Bootstrap and run an app

New applications start from the `github.com/laravel/go` skeleton (or the `laravel/omega-workspace` setup while `go-framework` is linked via a local `replace` directive in `go.mod`):

```bash
go run . key:generate
go run . migrate
npm install
npm run dev
```

- `go run . key:generate` creates `.env` from `.env.example` and writes `APP_KEY` for cookie/session encryption.
- `npm run dev` runs four processes side by side: the Go app server (`http://127.0.0.1:8000`), a queue worker, the scheduler, and Vite (with React 19, TypeScript, Tailwind, and Vite Plus), restarting Go processes on `.go` or `.env` changes.
- To run only the Go server (e.g., API work) without Vite, run `go run .` (defaults to `serve`) or `go run . serve --port 8080`.

> **Module naming note:** The skeleton's `go.mod` names the module `app`, so internal imports start with `app/` (e.g., `app/models`, `app/routes`). If you rename the module in `go.mod`, update all `app/` imports to match.

## Configure the database

New apps default to **PostgreSQL** via `DATABASE_URL` in `.env`:

```dotenv
DATABASE_URL=postgres://postgres@127.0.0.1/laravel
```

PostgreSQL, MySQL, MariaDB, and SQLite are supported. To switch to a named connection defined in your database configuration, set `DB_CONNECTION` in `.env`:

```dotenv
DB_CONNECTION=sqlite
```

`go test ./...` runs each test against isolated test databases (`laravel_test_1`, `laravel_test_2`, ...) derived from `DATABASE_URL` (ignoring `DB_CONNECTION`). To test against another engine, override `DATABASE_URL` for that run:

```bash
DATABASE_URL=mysql://root@127.0.0.1/laravel go test ./...
```

## Daily commands

```bash
go run .                          # serve the app on 127.0.0.1:8000
go run . serve --host=0.0.0.0 --port=8080
go run . migrate                  # create DB if needed and run pending migrations
go run . make:migration create_posts_table
go run . route:list               # list registered routes
go run . queue:work               # run the queue worker
go run . schedule:run             # run due scheduled tasks
go run . list                     # list every available command
go test ./...                     # run feature and unit tests
```

## Project layout

```text
my-app/
├── .agents/skills/        # 7 built-in agent skills
├── bootstrap/app.go       # Options(): routes, views, middleware, schedule
├── commands/              # custom console commands + schedule.go
├── database/
│   ├── migrations/        # Go migrations + migrations.go (All list)
│   └── seeders/
├── events/                # plain Go event structs
├── handlers/              # HTTP handlers grouped by resource/feature
├── jobs/                  # queued job structs with Handle()
├── listeners/             # event listener functions + All list
├── models/                # plain Go structs representing tables
├── resources/{css,js,views}/
├── routes/{web,api}.go    # Web() and API() route definitions
├── services/              # application/domain services
├── tests/feature/         # HTTP feature tests using tests.New(t)
├── go.mod                 # module app, go 1.27, laravel/go-framework
└── main.go                # calls laravel.Run(bootstrap.Options())
```

## Production build & Laravel Cloud

Compile frontend assets and bundle the Go server, migrations, and commands into a single binary:

```bash
npm run build
go build -o app .
./app migrate --force
./app
```

In containers, set `SERVER_HOST=0.0.0.0` so the binary listens on all interfaces. On **Laravel Cloud**, the server automatically binds to the platform-assigned port unless `SERVER_HOST` or `SERVER_PORT` is overridden.

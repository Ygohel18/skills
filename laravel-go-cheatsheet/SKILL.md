---
name: laravel-go-cheatsheet
description: >
  Reference for writing idiomatic Laravel for Go code (`github.com/laravel/go-framework`), covering
  `bootstrap.Options()`, `routing.Router` and `*web.Request` handlers, struct validation with `Rules()`
  and `r.Validate`, `model.Query[T]()` typed queries, forward-only `schema.Create` migrations,
  `policies` abilities with `auth.Authorize`, Inertia responses, queued jobs, events/listeners,
  `commands/schedule.go`, and `tests.New(t)` feature testing. Use whenever writing, reviewing, or
  debugging official Laravel for Go code, especially when `.agents/skills` or local docs are unavailable.
  Not for Laravel PHP or Goravel (`goravel/goravel`).
metadata:
  author: yash
  version: "1.0"
  scope: "laravel-go, golang, net-http, orm, postgresql, migrations, inertia, testing"
---

# Laravel for Go cheatsheet

Patterns for the official **Laravel for Go** framework (`github.com/laravel/go-framework` `v0.1.0`, built on Go 1.27 `net/http`).

> **Sibling Standards:**
> - For project setup, `go run .` CLI commands, database setup, and deployment, see [`laravel-go-getting-started`](../laravel-go-getting-started/SKILL.md).
> - For porting an existing Laravel PHP app to Go, see [`laravel-go-from-php`](../laravel-go-from-php/SKILL.md).

**Verify against project docs first.** Inside a `laravel/go` project, check `.agents/skills/` (`writing-laravel-go-apps`, `database-and-models`, `validation-and-input`, `auth-and-authorization`, `queues-and-workflows`, `testing-laravel-go-apps`, `inertia-frontend`) and `go-framework/docs/` for exact signatures matching your installed version.

## Where things live

- Entrypoint: `main.go` calls `laravel.Run(bootstrap.Options())`.
- App wiring: `bootstrap/app.go`.
- Routes: `routes/web.go` (`Web`) and `routes/api.go` (`API`).
- Handlers: `handlers/<resource>/` (e.g., `handlers/posts`).
- Models: `models/` (plain Go structs, one file per model).
- Policies: `policies/` (ability functions returning `auth.Ability[models.User]`).
- Migrations: `database/migrations/` + registered in `All` inside `database/migrations/migrations.go`.
- Events, listeners, jobs, commands: `events/`, `listeners/`, `jobs/`, `commands/`.
- Tests: `tests/feature/*_test.go` using `tests.New(t)`.

## App wiring (`bootstrap/app.go`)

```go
package bootstrap

import (
	laravel "github.com/laravel/go-framework"
	"github.com/laravel/go-framework/auth"
	"github.com/laravel/go-framework/config"
	"github.com/laravel/go-framework/inertia"

	"app/models"
	"app/resources"
	"app/routes"
)

func Options() laravel.Options {
	return laravel.Options{
		Routes: laravel.Routes{
			Web: routes.Web,
			API: routes.API,
		},
		Views: resources.Views,
		Middleware: func(m *laravel.Middleware, cfg *config.Config) {
			m.Web.Append(auth.Session[models.User]{})
			m.Web.Append(inertia.Middleware)
		},
	}
}
```

## Routes and handlers

```go
package routes

import (
	"github.com/laravel/go-framework/config"
	"github.com/laravel/go-framework/routing"
	"github.com/laravel/go-framework/web"

	"app/handlers/posts"
)

func Web(route *routing.Router, cfg *config.Config) {
	route.Get("/greeting", func(r *web.Request) *web.Response {
		return web.Text("Hello World")
	})
	route.Get("/posts", posts.Index).Name("posts.index")
	route.Post("/posts", posts.Store).Name("posts.store")
}
```

- `*web.Request` embeds `*http.Request` and implements `context.Context`, so pass `r` directly to `model.Query`, `db`, `auth.Authorize`, etc.
- Handlers return `*web.Response` (`web.Text(...)`, `web.JSON(...)`, `web.Fail(err)`, Inertia responses, redirects).

## Input structs and validation

Describe input as a Go struct with `json` tags and a `Rules()` method keyed by the `json` field name, then validate with `r.Validate(...)`:

```go
type StorePostInput struct {
	Title string `json:"title"`
	Body  string `json:"body"`
}

func (i StorePostInput) Rules() validation.Rules {
	return validation.Rules{
		"title": {"required", "max:120"},
		"body":  {"required"},
	}
}
```

When validation fails, browser/Inertia requests redirect back with errors and old input; API/JSON clients receive a `422` JSON validation response.

## Models and queries

Models are plain Go structs in `models/` — no embedded base struct is required. Use pointers for nullable SQL columns and `db:",default"` for columns with database defaults:

```go
// models/post.go
package models

import "time"

type Post struct {
	ID          int64      `json:"id"`
	UserID      int64      `json:"user_id"`
	Title       string     `json:"title"`
	Body        *string    `json:"body"`
	Votes       int64      `json:"votes" db:",default"`
	PublishedAt *time.Time `json:"published_at"`
	CreatedAt   time.Time  `json:"created_at"`
	UpdatedAt   time.Time  `json:"updated_at"`
}
```

Query with generic `model.Query[T]()`, passing `r` (or `ctx`):

```go
posts, err := model.Query[models.Post]().
	Where("votes", ">", 100).
	WhereNotNull("published_at").
	Latest("published_at").
	Get(r)
if err != nil {
	return web.Fail(err)
}
return web.JSON(posts)
```

## Migrations (forward-only, registered in `All`)

Generate with `go run . make:migration create_posts_table`, which adds the migration to `All` in `database/migrations/migrations.go`. Migrations compile into the binary and use `schema.Create` / `schema.Alter`:

```go
// database/migrations/2026_12_01_120000_create_posts_table.go
package migrations

import (
	"context"

	"github.com/laravel/go-framework/schema"
)

func createPostsTable(ctx context.Context) error {
	return schema.Create(ctx, "posts", func(table *schema.Blueprint) {
		table.ID()
		table.ForeignID("user_id").Constrained().CascadeOnDelete()
		table.String("title")
		table.Timestamp("published_at").Nullable()
		table.Timestamps()

		table.Index("user_id", "published_at")
	})
}
```

## Authorization (Policies)

Policies live in `policies/` as functions returning `auth.Ability[models.User]`:

```go
// policies/post.go
package policies

import (
	"github.com/laravel/go-framework/auth"

	"app/models"
)

func UpdatePost(post *models.Post) auth.Ability[models.User] {
	return func(user *models.User) error {
		return auth.Allow(user.ID == post.UserID)
	}
}
```

Check in a handler:

```go
if err := auth.Authorize(r, policies.UpdatePost(&post)); err != nil {
	return web.Fail(err)
}
```

Use `auth.Deny("...")` when you need a custom `403` denial message.

## Queues, events, and scheduling

- **Queues:** Define a job struct in `jobs/` with a `Handle` method, dispatch with `queue.Dispatch`, and run workers via `go run . queue:work` (database, Redis, SQS, or Laravel Cloud). For fire-and-forget in-process work, use `r.Background(...)`.
- **Events & Listeners:** Define plain event structs in `events/` (no tags/methods needed; add `BroadcastOn` to broadcast to browsers). Listeners in `listeners/` take `(ctx context.Context, e events.OrderPlaced) error`, register in `listeners.All`, and fire via `event.Dispatch`.
- **Scheduling:** Define schedules in `commands/schedule.go` (`Schedule(ctx context.Context, s *schedule.Schedule)`) and pass via `Options.Schedule` in `bootstrap/app.go`:

```go
func Schedule(ctx context.Context, s *schedule.Schedule) {
	s.Call("prune-recent-users", func(ctx context.Context) error {
		_, err := db.Table("recent_users").Delete(ctx)
		return err
	}).Daily()
}
```

## Feature testing (`tests.New(t)`)

Tests live in `tests/feature/*_test.go` (`package feature_test`) and run via `go test ./...` without starting a TCP server:

```go
package feature_test

import (
	"testing"

	"app/tests"
)

func TestTheWelcomePageRenders(t *testing.T) {
	client := tests.New(t)

	client.Get("/").AssertOK()
}
```

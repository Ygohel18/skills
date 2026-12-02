# Side-by-side: Laravel PHP to Laravel for Go

Contents: migration, model, validation + handler, policy, feature test.

These examples target the official `github.com/laravel/go-framework` (`v0.1.0`). Always verify exact signatures against your project's `.agents/skills/` and `go-framework/docs/`.

## Migration

PHP:

```php
Schema::create('posts', function (Blueprint $table) {
    $table->id();
    $table->foreignId('user_id')->constrained()->cascadeOnDelete();
    $table->string('title');
    $table->timestamp('published_at')->nullable();
    $table->timestamps();
    $table->index(['user_id', 'published_at']);
});
```

Go (`database/migrations/2026_12_01_120000_create_posts_table.go`, forward-only, registered in `All` in `migrations.go`):

```go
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

## Model

PHP:

```php
class Post extends Model
{
    protected $fillable = ['user_id', 'title', 'body', 'published_at'];
    protected $casts = ['published_at' => 'datetime'];
}
```

Go (`models/post.go`):

```go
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

## Policy

PHP:

```php
class PostPolicy
{
    public function update(User $user, Post $post): bool
    {
        return $user->id === $post->user_id;
    }
}
```

Go (`policies/post.go`):

```go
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

## Feature test

PHP (Pest):

```php
test('the welcome page renders', function () {
    $this->get('/')->assertOk();
});
```

Go (`tests/feature/welcome_test.go`):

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

# Reference: Database Schema, REST Contracts & Dokploy Blueprint

Contents: PostgreSQL tables & RLS, RFC 9457 error mapping, `ConnectionService` pattern, Dokploy `mcp-postgres` healthcheck.

## 1. PostgreSQL Tables (`001_initial_schema.sql`)

| Table | Key Columns | Purpose |
|---|---|---|
| `tenants` | `id (UUID)`, `name`, `slug (UNIQUE)`, `status (active\|suspended\|disabled)`, `plan`, `metadata` | Customer accounts |
| `api_keys` | `id`, `tenant_id`, `name`, `key_prefix`, `key_hash (UNIQUE)`, `permissions (JSONB)`, `last_used_at`, `expires_at`, `revoked_at` | Hashed `mcp_live_...` keys |
| `connections` | `id`, `tenant_id`, `name`, `provider`, `hostname`, `port`, `username`, `encrypted_credentials`, `configuration`, `status`, `is_default` | Encrypted provider connections (`UNIQUE(tenant_id, name)`, partial unique `is_default`) |
| `tool_permissions` | `id`, `tenant_id`, `api_key_id (nullable)`, `tool_name`, `permission (allow\|deny)` | Per-tenant and per-key overrides |
| `tenant_preferences` | `id`, `tenant_id (UNIQUE)`, `settings (JSONB)` | Execution defaults |
| `audit_logs` | `id`, `tenant_id`, `api_key_id`, `connection_id`, `tool_name`, `action`, `status`, `request_metadata`, `execution_duration`, `created_at` | Sanitized audit trail |

Enable Row-Level Security (`tenant_isolation_policy`) on all tenant-owned tables using `current_setting('app.tenant_id', true)` and set it inside `withTenantTransaction` via `SELECT set_config('app.tenant_id', $1, true)`.

---

## 2. RFC 9457 Error Mapping (`restApi.ts`)

```json
{
  "type": "https://mcp.example.com/errors/permission_denied",
  "title": "PERMISSION DENIED",
  "status": 403,
  "code": "PERMISSION_DENIED",
  "detail": "API key lacks required permission \"connections:create\"",
  "instance": "/api/v1/connections"
}
```

| Error Code / Condition | HTTP Status |
|---|---|
| `AUTH_FAILED` (missing, invalid, expired, revoked key) | `401 Unauthorized` (+ `WWW-Authenticate`) |
| `PERMISSION_DENIED` (suspended tenant, RBAC, SSRF block) | `403 Forbidden` |
| `SERVER_NOT_FOUND` (missing or cross-tenant resource) | `404 Not Found` |
| PostgreSQL `23505` (duplicate name/slug) | `409 Conflict` |
| `INVALID_PARAMS` / `CONFIG_ERROR` | `422 Unprocessable Content` |
| `RATE_LIMITED` | `429 Too Many Requests` (+ `Retry-After`) |
| `NETWORK_ERROR` / `TIMEOUT` | `502 Bad Gateway` / `504 Gateway Timeout` |

---

## 3. Standard `ConnectionService` Pattern

Keep validation, SSRF checks, remote probing, and encrypted persistence in `src/multitenant/connectionService.ts`:
- `add(tenantId, input)` -> validate -> `validateConnectionTarget` -> `connections.create` -> `probe` -> `connections.update(status)`
- `update(tenantId, connectionId, input)` -> verify ownership -> `validateConnectionTarget` if host/port changed -> `connections.update`
- `test(tenantId, connectionId?)` -> `connections.get` or `getDefault` -> `probe` -> `connections.update(status)`

Both `restApi.ts` and `managementTools.ts` call `ConnectionService` directly with zero duplicated logic.

---

## 4. Dokploy `mcp-postgres` Self-Healing Healthcheck

```yaml
    healthcheck:
      test:
        - "CMD-SHELL"
        - |
          set -e
          U="$${POSTGRES_USER:-mcp}"
          D="$${POSTGRES_DB:-mcp_db}"
          pg_isready -h 127.0.0.1 || exit 1
          SU=""
          for candidate in "$$U" postgres mcp; do
            if psql -U "$$candidate" -d postgres -c "SELECT 1" >/dev/null 2>&1; then
              SU="$$candidate"
              break
            fi
          done
          [ -n "$$SU" ] || exit 1
          printf "DO \$\$BEGIN IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = '%s') THEN CREATE USER \"%s\" WITH SUPERUSER; END IF; END\$\$;\nALTER USER \"%s\" WITH PASSWORD :'pw';\n" "$$U" "$$U" "$$U" | psql -U "$$SU" -d postgres -v ON_ERROR_STOP=1 -v pw="$$POSTGRES_PASSWORD" >/dev/null
          if ! psql -U "$$SU" -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname='$$D'" | grep -q 1; then
            psql -U "$$SU" -d postgres -c "CREATE DATABASE \"$$D\" OWNER \"$$U\";" >/dev/null
          fi
      interval: 10s
      timeout: 5s
      retries: 5
```

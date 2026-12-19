---
name: mcp-multitenant-restful
description: >
  Standard blueprint for building or upgrading any MCP server into a dual-mode
  (standalone + multi-tenant) platform with a RESTful management API (/api/v1/*),
  operator admin API (/admin/*), Swagger UI (/docs) with separate Admin vs User
  categories, self-service connection portal (/portal), AES-256-GCM credential
  encryption, SSRF protection, and Dokploy deployment. Use when creating a new
  MCP server, converting an existing MCP to multi-tenant, adding /api/v1 REST
  endpoints, adding /portal or /docs Swagger UI, or standardizing MCP security
  and deployment across projects.
metadata:
  author: yash
  version: "1.0"
  scope: "mcp, multi-tenant, rest-api, swagger, security, dokploy"
---

# MCP Multi-Tenant & RESTful Platform Standard

An operational blueprint for building a new MCP server or upgrading an existing one so every MCP project shares the same dual-mode architecture, directory layout, REST contracts, security isolation, Swagger docs, and Dokploy deployment.

> **Sibling Standards:**
> - For RESTful routing, RFC 9457 Problem Details, and OpenAPI conventions, see [`api-design`](../api-design/SKILL.md).
> - For multi-stage Dockerfiles, Compose isolation, and container healthchecks, see [`docker-and-containers`](../docker-and-containers/SKILL.md).
> - For `.env` discipline, encryption keys, and credential rotation, see [`secrets-and-config-management`](../secrets-and-config-management/SKILL.md).

---

## Architecture Overview (`MCP_MODE`)

```mermaid
flowchart TD
    Req["Incoming Request / Transport"] --> Mode{"MCP_MODE"}
    Mode -- "standalone (default)" --> Std["stdio / HTTP+SSE\n(.env / local config, no DB)"]
    Mode -- "multi-tenant" --> Auth["Bearer Auth (mcp_live_... / MCP_ADMIN_TOKEN)"]
    Auth --> Ctx["TenantContext + AsyncLocalStorage\n& Session Binding"]
    Ctx --> Guard["RBAC + SSRF Check + ConnectionProvider"]
    Guard --> Svc["ConnectionService & Tool Execution\n(AES-256-GCM + Redactor + Audit)"]
```

---

## 1. Dual Operating Modes (`MCP_MODE`)

- [ ] **1.1 Support `MCP_MODE=standalone` (Default):**
  - Preserve `stdio` and HTTP/SSE transports using `.env` or local config files.
  - **Never** require PostgreSQL or Redis in standalone mode.
- [ ] **1.2 Support `MCP_MODE=multi-tenant`:**
  - Require HTTP transport (`/mcp` Streamable HTTP + `/sse`), PostgreSQL (`DATABASE_URL` or `PGHOST`/`PGUSER`/`PGPASSWORD`/`PGDATABASE`), and `ENCRYPTION_KEY`.
  - Treat Redis (`REDIS_URL`) as optional with an automatic fallback to in-memory cache and rate-limiting.
- [ ] **1.3 Keep Customer Secrets Out of `.env`:**
  - **Never** place customer provider credentials in `.env` when running in multi-tenant mode.

---

## 2. Standard Directory & Module Layout

- [ ] **2.1 Follow the Canonical `src/` Structure:**
  ```text
  src/
  ├── config.ts                        # MCP_MODE, DB/Redis/Encryption/SSRF/Secret-tool flags
  ├── index.ts                         # Mode-aware bootstrap + auto-migrations
  ├── cli/provision.ts                 # Production CLI (node dist/cli/provision.js)
  ├── db/
  │   ├── client.ts                    # pg.Pool wrapper + withTenantTransaction (SET LOCAL app.tenant_id)
  │   ├── migrator.ts                  # Forward-only SQL migration runner
  │   └── migrations/001_initial_schema.sql
  ├── cache/redis.ts                   # CacheBackend (RedisCacheBackend + InMemoryCacheBackend)
  ├── multitenant/
  │   ├── tenantContext.ts             # TenantContext + AsyncLocalStorage
  │   ├── authManager.ts               # ApiKeyAuthStrategy + AuthManager
  │   ├── connectionProvider.ts        # StandaloneConnectionProvider & MultiTenantConnectionProvider
  │   └── connectionService.ts         # Shared add/update/test/probe logic (reused by REST + MCP)
  ├── security/
  │   ├── encryption.ts                # AES-256-GCM (v1:<fp>:<b64>) + ENCRYPTION_PREVIOUS_KEYS rotation
  │   ├── ssrf.ts                      # IP/CIDR/hostname checks + DNS-pinned lookup
  │   ├── apiKeys.ts                   # mcp_live_<b64url> generation, SHA-256 hash, CRUD/rotate/revoke
  │   ├── permissions.ts               # Granular scopes + tool_permissions overrides
  │   ├── destructiveGuard.ts          # HMAC confirmation tokens bound to tenantId
  │   ├── redactor.ts                  # redactWithSecrets (request-scoped, never global in MT mode)
  │   └── audit.ts                     # JSONL (standalone) or PostgreSQL audit_logs (multi-tenant)
  └── server/
      ├── transports.ts                # Express app: /mcp, /sse, /portal, /api/v1, /admin, /docs
      ├── restApi.ts                   # Customer REST API (/api/v1/*) with RFC 9457 Problem Details
      ├── adminApi.ts                  # Operator Admin API (/admin/*) gated by MCP_ADMIN_TOKEN
      ├── openApiSpec.ts               # OpenAPI 3.1.0 spec (Admin Actions vs User-* tags)
      └── portalApp.ts                 # Self-service browser UI (/portal)
  ```

---

## 3. Mandatory Security & Isolation Rules

- [ ] **3.1 No Secrets in AI Chat (`MCP_ALLOW_PLAINTEXT_SECRET_TOOLS`):**
  - Provide `GET /portal` and `POST /api/v1/connections` so customers enter provider API tokens over HTTPS without exposing them to LLM context.
  - Expose a `get_connection_setup_url` MCP tool returning `{ portalUrl, apiEndpoint }`.
  - When `MCP_ALLOW_PLAINTEXT_SECRET_TOOLS=false`, reject `api_token` in `add_connection` / `update_connection` MCP calls with `PERMISSION_DENIED`.
- [ ] **3.2 Per-Request Auth & Session Binding:**
  - Authenticate every HTTP request to `/mcp`, `/sse`, `/message`, and `/api/v1/*` via `Authorization: Bearer mcp_live_...`.
  - Bind `mcp-session-id` (and SSE `sessionId`) to `tenantId` at initialization; reject cross-tenant session reuse with `403`.
- [ ] **3.3 Request-Scoped Isolation:**
  - **Never** store tenant identity or decrypted tokens in globals.
  - Pass `TenantContext` explicitly + `AsyncLocalStorage`, resolve `ConnectionProvider` per request, and scrub outputs with `redactWithSecrets(..., [token])`.
- [ ] **3.4 SSRF Protection:**
  - Validate hostnames and ports on create, update, and execution (`https` default; reject loopback, RFC 1918, CGNAT, link-local, and cloud metadata `169.254.169.254`; pin resolved IP via `lookup` in `https.request`), controllable only via `MCP_ALLOW_PRIVATE_NETWORKS=true`.
- [ ] **3.5 Credential Encryption & API Keys:**
  - Encrypt provider credentials at rest with AES-256-GCM (`v1:<8-hex-fp>:<base64(iv|tag|ciphertext)>`). Never return encrypted or decrypted tokens from any API or tool.
  - Generate API keys as `mcp_live_<32-byte-base64url>`, store only SHA-256 `key_hash`, and return the raw key **once** on creation or rotation.

---

## 4. Standard HTTP Endpoints & Swagger (`/docs`)

- [ ] **4.1 Public Discovery & UI Routes:**
  - `GET /` (health + discovery), `GET /portal` (self-service UI), `GET /docs` (Swagger UI), `GET /docs/openapi.json` (OpenAPI 3.1.0).
- [ ] **4.2 Operator Admin Actions (`/admin/*`, `AdminBearerAuth` via `MCP_ADMIN_TOKEN`):**
  - `GET /admin/tenants`, `POST /admin/tenants`, `PATCH /admin/tenants/:tenantId`.
- [ ] **4.3 User-Level API (`/api/v1/*`, `TenantBearerAuth` via `mcp_live_...`):**
  - `GET /api/v1/me`
  - `GET/POST /api/v1/connections`, `GET/PATCH/DELETE /api/v1/connections/:connectionId`, `POST /api/v1/connections/:connectionId/test`, `POST /api/v1/connections/:connectionId/default`
  - `GET/POST /api/v1/api-keys`, `PATCH/DELETE /api/v1/api-keys/:keyId`, `POST /api/v1/api-keys/:keyId/rotate`
  - `GET/PUT /api/v1/preferences`, `GET /api/v1/audit-logs`
- [ ] **4.4 RFC 9457 Error Format & Swagger Tags:**
  - Always return **RFC 9457 Problem Details** (`application/problem+json`) with exact HTTP status codes (`401`, `403`, `404`, `409`, `422`, `429`, `502`, `504`, `500`). Never return `200 OK` for errors.
  - In `openApiSpec.ts`, separate tags into `Admin Actions`, `User - Connections`, `User - API Keys`, `User - Account & Audit`, and `System`.

---

## 5. Implementation Sequence & Dokploy Packaging

1. **Config & DB:** Wire `config.ts`, `pg.Pool` + `withTenantTransaction`, and `001_initial_schema.sql` with RLS.
2. **Security primitives:** Implement `encryption.ts`, `ssrf.ts`, `apiKeys.ts`, `permissions.ts`, `redactor.ts`, and `audit.ts`.
3. **Multi-tenant core:** Implement `tenantContext.ts`, `authManager.ts`, `connectionProvider.ts`, and shared `connectionService.ts`.
4. **HTTP & Docs:** Wire `transports.ts`, `restApi.ts`, `adminApi.ts`, `openApiSpec.ts`, and `portalApp.ts`.
5. **Build & Dokploy Compose (`docker-compose.dokploy.yml`):**
   - [ ] Copy SQL migrations into `dist/db/migrations` during `npm run build` so production containers (`node dist/index.js`) run without `src/`.
   - [ ] Compile `src/cli/provision.ts` to `dist/cli/provision.js` so `node dist/cli/provision.js` runs in Alpine images without `tsx`.
   - [ ] Use stack-specific service names (`mcp-postgres`, `mcp-redis`) to avoid Docker DNS collisions on shared networks.
   - [ ] Set `DATABASE_URL: ""` and pass discrete `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, `PGDATABASE` so special characters in passwords never break URL parsing.
   - [ ] Include a self-healing `mcp-postgres` healthcheck that syncs `POSTGRES_USER` and `POSTGRES_PASSWORD` if `pgdata` was initialized with different credentials.

---

## References

- [references/endpoints-and-schema.md](references/endpoints-and-schema.md) — Full PostgreSQL schema, RLS policy, RFC 9457 error mapping table, `ConnectionService` flow, and Dokploy `mcp-postgres` healthcheck YAML.

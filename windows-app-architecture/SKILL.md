---
name: windows-app-architecture
description: >
  Architecture, security, networking, media playback, packaging, and testing protocol for native
  .NET 10 WPF Windows desktop clients integrating with Laravel 13 Sanctum APIs (stream-laravel and
  xstream-laravel). Trigger when building, reviewing, debugging, or extending Stream.Windows,
  XStream.Windows, WPF MVVM clients, LibVLC playback, DPAPI auth storage, Windows auto-update,
  or publish.ps1 / build-latest.ps1 scripts.
metadata:
  author: yash
  version: "1.0"
  scope: "windows, wpf, dotnet-10, mvvm, dpapi, libvlc, laravel-sanctum, desktop-architecture"
---

# Windows Desktop Client Architecture (.NET 10 WPF + Laravel 13 API)

Build and maintain **true native Windows desktop clients** (no WebView wrapper) in `windows/` using **WPF on .NET 10** (`net10.0-windows`, `.slnx` solution format, `CommunityToolkit.Mvvm`, CLI-only builds).

> **Sibling Standard:** For Windows 11 Fluent Design XAML views, system brushes, reusable controls, and XAML pitfall fixes, pair with [`windows-fluent-ui`](../windows-fluent-ui/SKILL.md).

---

## 1. Core Architecture & Layout

```text
windows/
├── .gitignore
├── Directory.Build.props          # net10.0-windows, Nullable, WarningsAsErrors, Version/AssemblyVersion/FileVersion
├── <App>.Windows.slnx             # Solution referencing App, Tests, SmokeHarness
├── build-latest.ps1 / .bat        # Stops running publish\latest exe, cleans stale publish/*, outputs publish\latest\
├── publish.ps1                    # Bumps Directory.Build.props, runs Release unit tests, packages + SHA-256 checksum
├── README.md
├── src/<App>.Windows/
│   ├── Config/ApiOptions.cs
│   ├── Models/{Api,Domain}/
│   ├── Resources/StreamStyles.xaml
│   ├── Services/
│   │   ├── Abstractions/
│   │   ├── Api/                   # Typed API clients returning ApiResult<T>
│   │   ├── Auth/                  # DpapiTokenStore + AuthService
│   │   ├── Http/                  # IHttpClientFactory pipeline
│   │   ├── Media/                 # ImageCacheService + LibVlcMediaPlayerService
│   │   ├── Storage/               # JsonSettingsStore + CrashLogger
│   │   └── Update/                # WindowsUpdateService
│   ├── ViewModels/
│   └── Views/                     # Thin XAML views + Controls/ + Converters/
└── tests/
    ├── <App>.Windows.Tests/       # xUnit contract, storage, security, ViewModel, UI polish tests
    └── <App>.Windows.SmokeHarness/# STA thread startup + theme-cycle + DynamicResource verification
```

- **Zero HTTP or file I/O in code-behind** (keep `*.xaml.cs` strictly for UI events like keyboard shortcuts, scroll helpers, and `InitializeComponent()`).
- **Separate app data directories:** `%LOCALAPPDATA%\StreamWindows\` vs `%LOCALAPPDATA%\XStreamWindows\`.
- **Never enable `PublishTrimmed=true`** for WPF apps.

---

## 2. Authentication, Security & Storage

- **Sanctum Bearer tokens:** Encrypted with **Windows DPAPI** (`ProtectedData.Protect`, `DataProtectionScope.CurrentUser`) in `auth.bin`. Never store plaintext tokens on disk or in logs.
- **Settings persistence (`JsonSettingsStore`):** Atomic writes with AV-lock fallback and corrupt-JSON backup; accept an isolated temp directory in constructor for unit tests.
- **Crash & HTTP logging (`CrashLogger` / `RedactingLoggingHandler`):** Always redact `Authorization`, `Cookie`, `token`, and passwords.
- **Layered config:** `appsettings.json` (production HTTPS default) → `appsettings.Development.json` (HTTP loopback, Debug only) → optional gitignored `appsettings.Local.json` → env vars (`STREAM_*` / `XSTREAM_*`) → runtime Settings override. Enforce HTTPS for non-loopback hosts.

---

## 3. HTTP Pipeline & Laravel API Contract Rules

Pipeline order (`IHttpClientFactory`):
`RedactingLoggingHandler` → `BearerAuthHandler` (single-flight 401 expiry via `SemaphoreSlim(1, 1)`) → `RetryResilienceHandler` (idempotent `GET`/`HEAD` only, honoring `Retry-After` on `408/429/502/503/504`).

### Envelope & Error Parsing (`ApiResponseParser`)
- Standard `BaseApiController`: `{ "data": ..., "meta": { "current_page", "last_page", "per_page?", "total" } }`.
- Video feed / comments: `{ "success": true, "data": [...], "pagination": { ... } }`.
- Toggle endpoints (`like`, `subscribe`): flat `{ "success": true, ... }`.
- Errors: handle both **RFC 9457 Problem Details** (`application/problem+json`) and **Laravel 422** (`{ "message", "errors": { field: [...] } }`).

### Backend Parity & Visibility Rules (Verified Bug Fixes)
- **Admin visibility leak:** Consumer catalog endpoints (`TitleController::index`/`show`, `EpisodeController::show`) **must** enforce `publiclyVisible()` by default even for `admin`/`publisher` sessions (with explicit `?include_hidden=1` opt-in). Eager-loaded `videos` relations **must** filter `where('approved', true)`.
- **xstream-laravel route naming:** Use `/api/v1/models` and `/api/v1/models/{slug}` (do not reintroduce `/api/v1/performers` aliases). `ChannelPerformerApiController::showChannel()` and `showPerformer()` return embedded `videos`, `shorts`, and `photo_posts`.
- **Photo comments:** `PhotoApiController::show()` eager-loads `comments.user`.

---

## 4. Media Playback (Optional) & Image Caching

### Video Playback (`IMediaPlayerService` — LibVLC is Optional)
- **Do not add LibVLC directly to every project.** Only install `LibVLCSharp.WPF` + `VideoLAN.LibVLC.Windows` when the app actually requires native video playback with HLS (`.m3u8`), MKV/WebM, captions, or custom auth headers (~100 MB native binaries).
- Always hide playback behind an `IMediaPlayerService` abstraction so non-streaming or lightweight WPF apps skip LibVLC completely.
- **When LibVLC IS used (`LibVlcMediaPlayerService`):**
  - Use **`EnsureInitializedAsync()`** and **`StopAsync()`** serialized with `_opLock` (`SemaphoreSlim`), and retain/dispose `_currentMedia` cleanly so UI threads never block on native teardown.
  - In `PlayerView.xaml.cs`, `await vm.MediaPlayerService.EnsureInitializedAsync()`, verify `IsLoaded` before assigning `VlcVideoView.MediaPlayer`, and call `_ = vm.StopAndSaveAsync()` on `Unloaded`.
  - Route non-HTTP local/private media through `GET /api/v1/videos/{id}/media`, which authenticates via Bearer header **or** `?token=` query parameter (`AppendTokenIfNeeded()` appends `?token=` only for `/api/v1/` and `/videos/` paths if not already present).
  - Always attach buffering & reliability options:
    ```csharp
    media.AddOption(":network-caching=1500");
    media.AddOption(":http-reconnect");
    media.AddOption(":http-user-agent=XStream.Windows/1.0");
    ```
  - Heartbeat `POST /playback/progress` periodically and support resume (`:start-time=`).

### Image Cache (`ImageCacheService`)
- Always inject `IApiBaseUrlProvider` and lazy `Func<IAuthService>` (registered in `App.xaml.cs`).
- Resolve relative paths against the API origin authority (`ResolveUrl()`), and rewrite same-host `/photos/media/{id}` URLs to **`/api/v1/photos/media/{id}`** so desktop Bearer auth works instead of hitting the web session route.
- Throttle concurrent downloads with **`SemaphoreSlim(4, 4)`**, enable `AllowAutoRedirect = true` (required for S3 `302` signed redirects), timeout `20s`, memory cache cap `220` entries, and bounded disk cache under `%LOCALAPPDATA%\<App>Windows\cache\images\`.

---

## 5. Windows In-App Update & Packaging

- Backend supports platform-scoped releases (`platform` column on `app_releases`, `WindowsPackageValidationService`, `AppDownloadLog::release()` relation for platform-scoped download counts).
- Never invoke Android APK update endpoints as a Windows updater.
- **`build-latest.ps1` / `build-latest.bat`**: Stops any running process launched from `publish\latest`, cleans old `publish/*` folders, builds a predictable `windows\publish\latest\<App>.Windows.exe`.
- **`publish.ps1`**: Bumps `Directory.Build.props`, runs `dotnet test -c Release` (prevents **`MSB3027`** file-lock collisions if the user has the `Debug` exe open), publishes, and writes a SHA-256 checksum.

---

## 6. Low-Load CLI Verification

```powershell
dotnet build <App>.Windows.slnx -m:2 --disable-build-servers
dotnet test tests\<App>.Windows.Tests\<App>.Windows.Tests.csproj -c Release -m:2 --disable-build-servers
dotnet run --project tests\<App>.Windows.SmokeHarness\<App>.Windows.SmokeHarness.csproj --disable-build-servers
```

Verify in `SmokeHarness`: STA thread startup, `Dark` → `Light` → `System` theme cycling, all `DynamicResource` brush keys resolve non-null, clean `Show()` / `Close()`.

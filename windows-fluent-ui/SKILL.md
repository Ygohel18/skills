---
name: windows-fluent-ui
description: >
  Binding Windows 11 Fluent Design UI skill for native .NET 10 WPF desktop clients (Stream.Windows
  and XStream.Windows). Trigger when creating, editing, polishing, or debugging WPF XAML views,
  themes, StreamStyles.xaml, reusable controls, carousels, adaptive grids, photo lightboxes, or
  fixing WPF layout/namescope errors like MC3093 and StackPanel MaxWidth shrinking.
metadata:
  author: yash
  version: "1.0"
  scope: "windows, wpf, fluent-ui, xaml, win11, dotnet-10, desktop-ui"
---

# Windows 11 Fluent UI Skill (.NET 10 WPF)

Use native **Windows 11 Fluent Design** via .NET 10's built-in `PresentationFramework.Fluent` theme. Do **not** hardcode custom dark-only palettes or build WebView-style CSS clones.

> **Sibling Standard:** For .NET 10 WPF architecture, DPAPI auth, HTTP pipeline, LibVLC playback, and packaging/testing, pair with [`windows-app-architecture`](../windows-app-architecture/SKILL.md).

---

## 1. Shell & Theme Foundation

- **Theme mode:** `ThemeMode="System"` in `App.xaml` with runtime `Dark` / `Light` / `System` switching in Settings.
- **Window chrome:** Use native `WindowStyle="SingleBorderWindow"` with DWM Mica backdrop and immersive dark/light title bar (`NativeWindowHelper`). Keep the left `NavigationView`-style rail clean and collapsible:
  - Row 0: inline icon-only **Back** (`&#xE72B;`, visible when back stack is non-empty & expanded) + **Menu** toggle (`&#xE700;`).
  - Row 1: primary nav items (`Home`, section views).
  - Row 2: divider + pinned **Account / Sign in**, **Update available**, and **Settings**.
- **Toolbar & Search Bar UI (per-view, not crammed into title bar):**
  - Place a clean Fluent toolbar directly inside the rounded `CardBackgroundFillColorDefaultBrush` content surface (`CornerRadius="8"`, `1px` `CardStrokeColorDefaultBrush`).
  - Search bar: Fluent rounded input (`CornerRadius="4"`, `ControlFillColorDefaultBrush`, `ControlStrokeColorDefaultBrush`, `MinHeight="32"`) with a leading search glyph (`&#xE721;`, `SymbolFont`, reserved left padding so text never overlaps), subtle clear button (`&#xE711;`) when non-empty, and `Enter` / debounced binding to the ViewModel query.
  - Pair the search bar with compact filter chips / segmented tabs and `InfoBar`-style banners (`ControlFillColorSecondaryBrush` + semantic border) for session/global notices.
- **System brushes (mandatory for canvas, surfaces, borders, text, primary buttons):**
  - `ApplicationBackgroundBrush`
  - `CardBackgroundFillColorDefaultBrush`
  - `CardStrokeColorDefaultBrush`
  - `AccentFillColorDefaultBrush` / `TextOnAccentFillColorPrimaryBrush`
  - `TextFillColorPrimaryBrush` / `TextFillColorSecondaryBrush`
- **Minimal semantic accents only** (defined in `Resources/StreamStyles.xaml`):
  - Live badge: `#C42B1C`
  - Error: `#D13438`
  - Warning: `#9D5D00`
  - Success: `#4ADE80` (badge bg `#1F2E22`)
  - Rating gold: `#FFC83D`
  - Video hero/scrim gradients over imagery only (`#14000000` → `#99000000` → `#E8000000`)

---

## 2. Typography & Iconography

Define in `Resources/StreamStyles.xaml`:
- `SymbolFont`: `Segoe Fluent Icons, Segoe MDL2 Assets`
- `AppFont`: `Segoe UI Variable Text, Segoe UI`
- `DisplayFont`: `Segoe UI Variable Display, Segoe UI Variable Text, Segoe UI`

Type styles:
- `FluentPageTitleStyle`: `28`, `SemiBold`, `DisplayFont`
- `FluentSectionTitleStyle`: `18`, `SemiBold`, `DisplayFont`, bottom margin `10`
- `FluentSubtitleStyle`: `14`, `SemiBold`, `AppFont`
- `FluentBodyStyle`: `13`, `AppFont`
- `FluentCaptionStyle`: `12`, `TextFillColorSecondaryBrush`

---

## 3. Containers, Buttons & Settings Rows

- **Cards (`FluentCardStyle`):** `CardBackgroundFillColorDefaultBrush`, `1px` `CardStrokeColorDefaultBrush`, `CornerRadius="8"`. Flat, crisp hairline border — no heavy drop shadows.
- **Settings rows (`FluentSettingCardStyle`):** Based on `FluentCardStyle`, `Padding="16,14"`, `Margin="0,0,0,4"`.
- **Primary accent button (`FluentAccentButtonStyle`):** `AccentFillColorDefaultBrush`, `TextOnAccentFillColorPrimaryBrush`, `CornerRadius="4"`, `MinHeight="32"`, `Padding="14,7"`.
- **Auth screen:** Omit `"Continue browsing as guest"` when backend endpoints require `auth:sanctum` (as in `xstream-laravel` `AuthView.xaml`).

---

## 4. Reusable Controls & Interaction Patterns

Reuse controls in `Views/Controls/`:
- `HorizontalCarousel` — horizontal media strip with scroll chevrons.
- `AdaptivePosterGrid` — responsive grid adapting column count to window width.
- `AsyncImage` — backed by `ImageCacheService` (supports relative API paths + S3 redirects).
- `StateOverlay` — unified Loading / Empty / Error / Retry overlay.
- `InputHelper` — consistent keyboard/focus helpers.

### Media Galleries & Lightbox (`PhotosView`)
- Keep code-behind strictly for keyboard & pointer gestures when a modal/lightbox is open:
  - `Left` / `Right` → `PreviousLightboxImageCommand` / `NextLightboxImageCommand`
  - `Escape` → `CloseLightboxCommand`
  - `+`/`Add` → `ZoomInCommand`, `-`/`Subtract` → `ZoomOutCommand`, `0`/`NumPad0` → `ResetZoomCommand`
  - Mouse wheel (`OnLightboxMouseWheel`) → `ZoomInCommand` / `ZoomOutCommand`
  - Double-click (`OnLightboxImageMouseDown`) → `ToggleLightboxZoomCommand`
- Mark `e.Handled = true` so key/wheel events do not leak to underlying navigation or scroll controls.

### Domain Naming (`xstream-laravel`)
- Always label independent talent/performer profiles as **Models** / **Model** (never `Creators` or `Performers`) across tabs, headers, search placeholders, and detail views (`ModelsView.xaml`, `ChannelsView.xaml`).

---

## 5. Verified WPF XAML Pitfalls (Must Avoid)

1. **`MC3093` Namescope Error with `ContentProperty`:**
   - A `UserControl` with `ContentProperty` **cannot** contain child elements with `x:Name` if the `UserControl` XAML defines its own namescope.
   - **Fix:** Use `{Binding ..., RelativeSource={RelativeSource AncestorType=UserControl}}` instead of `x:Name="Root"`, and avoid `x:Name` on templated children passed into `ContentProperty`.

2. **`StackPanel` with `HorizontalAlignment="Left"` and `MaxWidth` Shrinks:**
   - A `StackPanel` with `HorizontalAlignment="Left"` and `MaxWidth="720"` collapses to its widest child's intrinsic width instead of stretching to `720px`.
   - **Fix:** Wrap the form in a `Grid`:
     ```xml
     <Grid>
       <Grid.ColumnDefinitions>
         <ColumnDefinition Width="*" MaxWidth="720" />
         <ColumnDefinition Width="Auto" />
       </Grid.ColumnDefinitions>
       <StackPanel Grid.Column="0"> ... </StackPanel>
     </Grid>
     ```

3. **Always Test Both Themes:**
   - Never hardcode `#FFFFFF` or `#000000` for body text or page backgrounds; use `DynamicResource` system brushes so `Light`, `Dark`, and `System` modes all pass `SmokeHarness`.

# Application Branding

How the application presents itself: the brand logo and title in the top navigation bar,
the login page header, and the rules the *Application logo* upload accepts.

## Topbar brand

`src-ui/src/app/components/app-frame/app-frame.component.html` renders the brand as
`pngx-brand-logo` followed by the application title. `pngx-brand-logo`
(`src-ui/src/app/components/common/logo/brand-logo/`) has two modes:

| Condition | Rendered |
|-----------|----------|
| An **SVG** logo is configured (UI → Configuration → General, or `PAPERLESS_APP_LOGO`) | that SVG repainted in the brand palette, `2rem` square (see *Uploaded SVG logos are repainted*) |
| An `jpg`/`png`/`gif` logo is configured, or an SVG that cannot be re-rendered | `<img>` of that logo, `2rem` high, `object-fit: contain`, capped at `12rem` wide |
| No logo configured | The built-in CasaDesk mark |

Because the uploaded logo wins, the CasaDesk mark is the default brand and every instance
can replace it from the UI without a rebuild — and an uploaded SVG keeps following the
configured theme colour.

### Brand palette

Both logo variants (built-in mark and uploaded SVG) are painted from one palette, declared
once on the component host in `brand-logo.component.scss`:

| Palette | Value | Role |
|---------|-------|------|
| `--brand-backdrop` | `var(--pngx-primary-text-contrast)` | the topbar's own contrast text colour — white on dark theme colours, near-black on light ones |
| `--brand-ink` | `hsl(var(--pngx-primary), var(--pngx-primary-lightness))` | exactly the configured theme colour |

The backdrop carries the large shape so it separates from the theme-coloured topbar, while
the ink — the part that reads as the logo — is the theme colour itself. Both derive from the
theme tokens, so switching the theme colour repaints the mark immediately with no reload.

### Built-in CasaDesk mark

A full-bleed disc with a cut-out glyph (`viewBox="0 0 1024 1024"`), drawn inline in
`brand-logo.component.html`; the disc uses `--brand-backdrop`, the glyph `--brand-ink`.

Sizes: the mark is `2rem` high (the previous Paperless leaf was 16 × 24 px); the brand's
vertical padding is `py-2`, so the brand box stays inside the 56 px navbar
(`main { padding-top: 56px }`). In slim-sidebar mode the brand keeps its 50 px column:
padding drops to `0.3rem` and the logo is capped at `2rem`.

## Application title in the topbar

The title is a **single line** that fills the brand height:

- rendered as `.custom-title` — `1.25rem` (`1.1rem` on phones), `line-height: 1`, vertically
  centred next to the logo, ellipsised with a `title` tooltip for very long titles
- the `by Paperless-ngx` byline is not part of the brand
- the fallback text when no title is configured is `Paperless-ngx`
- in slim-sidebar mode the title is hidden and only the logo remains

The title is configured in Configuration → General (**Application Title**, max 48 chars) or
via `PAPERLESS_APP_TITLE`; a value saved in the UI always wins over the environment.

## Login page

`src/documents/templates/paperless-ngx/base.html` shows the configured logo (or the
Paperless wordmark when nothing is configured, or the title next to the leaf when only a
title is set) **without** the `by Paperless-ngx` byline. The Django templates cannot use the
theme-coloured CasaDesk mark — the login page renders whatever logo is configured.

## SVG logo uploads

The logo field accepts `jpg`, `png`, `gif` and `svg`
(`src/paperless/models.py`, `ApplicationConfiguration.app_logo`). Uploaded SVGs are
validated by `reject_dangerous_svg` (`src/paperless/validators.py`):

- the file must be well-formed XML
- only whitelisted elements (`svg`, `g`, `path`, `rect`, `circle`, `ellipse`, `line`,
  `polyline`, `polygon`, `text`, `tspan`, `defs`, `linearGradient`, `radialGradient`,
  `stop`, `clipPath`, `use`, `title`, `desc`) and attributes are allowed
- whitelist matching is **case-insensitive**, so camelCase names produced by design tools —
  `viewBox`, `preserveAspectRatio`, `gradientTransform`, `gradientUnits`, `linearGradient`,
  `clipPath` — are accepted
- namespaced `xlink:href` attributes are normalised to the `xlink:href` whitelist entry, so
  `<use xlink:href="#symbol"/>` works; the `javascript:` scheme is still rejected
- anything else is rejected with `Disallowed SVG tag` / `Disallowed SVG attribute`

Logos are served via `/logo/<filename>` (`src/documents/views.py::serve_logo`) with
`Content-Disposition: attachment`, which prevents inline execution of uploaded SVGs.
Because the file is publicly reachable from the login page, strip EXIF metadata before
uploading.

## Uploaded SVG logos are repainted

An uploaded **SVG** is not rendered as an `<img>`; `pngx-brand-logo` fetches the file and
`themedSvgMarkup()` (`src-ui/src/app/utils/svg-theme.ts`) rebuilds it in the brand palette:

- the source is **never trusted as markup** — it is parsed and re-created node by node from a
  whitelist of shapes (`path`, `circle`, `rect`, `ellipse`, `line`, `polyline`, `polygon`,
  `text`, `tspan`), `g` groups and geometry attributes. Scripts, event handlers, `href`,
  `foreignObject`, `defs`/gradients, `clipPath` and `use` are dropped, so a stale file in the
  media volume cannot inject anything into the page
- the source colours are discarded; shapes are painted **in document order**: the first shape
  becomes `--brand-backdrop` (the disc of a badge), every shape after it becomes `--brand-ink`
  (the theme colour). A single-shape logo is painted entirely in ink
- `fill="none"` shapes stay unfilled and are stroked in their role colour (`.brand-stroke`)
- the viewBox is kept, or derived from `width`/`height` when absent

Fallbacks: a non-SVG upload (`jpg`, `png`, `gif`) is shown as uploaded; an SVG that cannot be
fetched or re-rendered is also shown as uploaded, so a logo never disappears. While the SVG is
being fetched the built-in mark is shown, which keeps the brand box from collapsing.

Known limits of the repaint: gradients, clip paths and `<use>` references are flattened away,
and only the palette — not per-shape artwork — survives.

## Favicon

The browser tab icon is the CasaDesk mark. `CASADESK_GLYPH_PATH`
(`src-ui/src/app/utils/casadesk-mark.ts`) is the single source of the geometry — the topbar
mark binds it and the favicon is generated from it.

Because a tab bar has no theme-coloured background, the favicon inverts the topbar palette so
it stays legible on light **and** dark browser chrome:

| Element | Colour | Served by |
|---------|--------|-----------|
| Disc | the configured **theme colour** (default `#17541f`) | `applyBrandFavicon()` at runtime, static icons as fallback |
| Glyph | the topbar **contrast colour** (`#abb2bf` / `#212529`, `#f8f9fa` fallback) | same |

`settings.service.ts` calls `applyBrandFavicon()` whenever it applies the theme colour, which
points the document's `<link rel="icon">` at an inline SVG data URL built from those two
colours — so switching the theme colour repaints the tab icon immediately, and a data URL
cannot come back stale from the browser's favicon cache.

`src-ui/src/favicon.ico` (16/32/48/64/128/256) and `src-ui/src/apple-touch-icon.png` (180×180,
full-bleed theme colour with the glyph inset) are the static fallbacks used before Angular
boots, by the login page, and by browsers that ignore an SVG favicon. They are generated from
the same geometry in the default theme colour. Both index pages request them with a `?v=`
suffix, because browsers cache favicons far longer than other assets.

`manifest.webmanifest` lists `favicon.ico` and `apple-touch-icon.png` as the install icons.

## Files

| File | Role |
|------|------|
| `src-ui/src/app/utils/casadesk-mark.ts` | mark geometry, favicon data URL, `applyBrandFavicon()` |
| `src-ui/src/favicon.ico`, `src-ui/src/apple-touch-icon.png` | static CasaDesk icons (ICO multi-size, 180×180 PNG) |
| `src-ui/src/index.html`, `src/documents/templates/index.html` | icon links (cache-busted), manifest link |
| `src-ui/src/manifest.webmanifest` | PWA install icons |
| `src-ui/src/app/components/common/logo/brand-logo/` | `pngx-brand-logo`: uploaded logo or CasaDesk mark, theme-coloured |
| `src-ui/src/app/utils/svg-theme.ts` | whitelist rebuild + palette painting of uploaded SVGs |
| `src-ui/src/app/utils/app-logo.ts` | shared `appLogoUrl()` resolution used by both logo components |
| `src-ui/src/app/components/common/logo/logo.component.ts` | Paperless wordmark / uploaded logo on the dashboard and 404 page |
| `src-ui/src/app/components/app-frame/app-frame.component.*` | topbar brand markup, title styling, slim-mode padding |
| `src/documents/templates/paperless-ngx/base.html`, `src/documents/static/base.css` | login page header |
| `src/paperless/validators.py` | SVG whitelist validation |
| `src/paperless/tests/test_validators.py`, `src/documents/tests/test_api_app_config.py` | validator and upload tests |

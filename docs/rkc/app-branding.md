# Application Branding

How the application presents itself: the brand logo and title in the top navigation bar,
the login page header, and the rules the *Application logo* upload accepts.

## Topbar brand

`src-ui/src/app/components/app-frame/app-frame.component.html` renders the brand as
`pngx-brand-logo` followed by the application title. `pngx-brand-logo`
(`src-ui/src/app/components/common/logo/brand-logo/`) has two modes:

| Condition | Rendered |
|-----------|----------|
| An application logo is configured (UI → Configuration → General, or `PAPERLESS_APP_LOGO`) | `<img>` of that logo, `2rem` high, `object-fit: contain`, capped at `12rem` wide |
| No logo configured | The built-in CasaDesk mark |

Because the uploaded logo wins, the CasaDesk mark is the default brand and every instance
can replace it from the UI without a rebuild.

### Built-in CasaDesk mark

The mark is a full-bleed disc with a cut-out glyph (`viewBox="0 0 1024 1024"`), drawn
inline in `brand-logo.component.html` so both shapes can be coloured from the theme:

| Shape | Fill | Result on the topbar |
|-------|------|----------------------|
| Disc (`.disc`) | `var(--pngx-primary-lighten-30)` | the theme hue, 30 % lighter |
| Glyph (`.glyph`) | `hsl(var(--pngx-primary), var(--pngx-primary-lightness))` | exactly the configured theme colour |

Both tones therefore follow the *theme colour* preference (or `PAPERLESS_UI_THEME_COLOR`);
no JavaScript is involved, because `theme.scss` derives `--pngx-primary-lighten-30` from the
same two variables the topbar background (`bg-primary`) uses. The fixed 30 % lightness
delta keeps disc vs. background and glyph vs. disc separated for any configured colour —
dark (default `#17541f`), mid-tone or light.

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

## Files

| File | Role |
|------|------|
| `src-ui/src/app/components/common/logo/brand-logo/` | `pngx-brand-logo`: uploaded logo or CasaDesk mark, theme-coloured |
| `src-ui/src/app/utils/app-logo.ts` | shared `appLogoUrl()` resolution used by both logo components |
| `src-ui/src/app/components/common/logo/logo.component.ts` | Paperless wordmark / uploaded logo on the dashboard and 404 page |
| `src-ui/src/app/components/app-frame/app-frame.component.*` | topbar brand markup, title styling, slim-mode padding |
| `src/documents/templates/paperless-ngx/base.html`, `src/documents/static/base.css` | login page header |
| `src/paperless/validators.py` | SVG whitelist validation |
| `src/paperless/tests/test_validators.py`, `src/documents/tests/test_api_app_config.py` | validator and upload tests |

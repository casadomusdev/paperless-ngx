import { environment } from 'src/environments/environment'

/**
 * Absolute URL of the configured application logo (e.g. `/logo/x.svg`), or null
 * when no logo is configured. Shared by every component that renders the logo.
 */
export function appLogoUrl(logoPath: string | null): string | null {
  return logoPath?.length
    ? environment.apiBaseUrl.replace(/\/api\/$/, logoPath)
    : null
}

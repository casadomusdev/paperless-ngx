// RKC: Topbar brand logo — the uploaded application logo re-rendered in the theme palette,
// otherwise the built-in CasaDesk mark painted in the same two tones
import { HttpClient } from '@angular/common/http'
import { Component, Input, OnInit, inject } from '@angular/core'
import { SETTINGS_KEYS } from 'src/app/data/ui-settings'
import { SafeHtmlPipe } from 'src/app/pipes/safehtml.pipe'
import { SettingsService } from 'src/app/services/settings.service'
import { appLogoUrl } from 'src/app/utils/app-logo'
import { CASADESK_GLYPH_PATH } from 'src/app/utils/casadesk-mark'
import { themedSvgMarkup } from 'src/app/utils/svg-theme'

@Component({
  selector: 'pngx-brand-logo',
  templateUrl: './brand-logo.component.html',
  styleUrls: ['./brand-logo.component.scss'],
  imports: [SafeHtmlPipe],
})
export class BrandLogoComponent implements OnInit {
  private settingsService = inject(SettingsService)
  private httpClient = inject(HttpClient)

  @Input()
  height = '2rem'

  /** Shared with the favicon so the mark geometry exists once (see utils/casadesk-mark). */
  readonly glyphPath = CASADESK_GLYPH_PATH

  /** The uploaded SVG re-rendered in the theme palette; null while loading or on failure. */
  themedSvg: string | null = null

  svgFailed = false

  ngOnInit(): void {
    const logo = this.customLogo
    if (!logo || !this.isSvg) {
      return
    }
    this.httpClient.get(logo, { responseType: 'text' }).subscribe({
      next: (source: string) => {
        this.themedSvg = themedSvgMarkup(source)
        this.svgFailed = !this.themedSvg
      },
      error: () => {
        this.svgFailed = true
      },
    })
  }

  get customLogo(): string | null {
    return appLogoUrl(this.settingsService.get(SETTINGS_KEYS.APP_LOGO))
  }

  get isSvg(): boolean {
    return !!this.customLogo?.toLowerCase().endsWith('.svg')
  }

  /** Non-SVG uploads, and SVGs that could not be re-rendered, are shown as uploaded. */
  get showRawUpload(): boolean {
    return !!this.customLogo && (!this.isSvg || this.svgFailed)
  }

  get appTitle(): string {
    return this.settingsService.get(SETTINGS_KEYS.APP_TITLE) || 'Paperless-ngx'
  }
}

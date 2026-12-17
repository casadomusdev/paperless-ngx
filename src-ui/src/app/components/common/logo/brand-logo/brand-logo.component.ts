// RKC: Topbar brand logo — the uploaded application logo when one is configured,
// otherwise the built-in CasaDesk mark coloured from the theme tokens
import { Component, Input, inject } from '@angular/core'
import { SETTINGS_KEYS } from 'src/app/data/ui-settings'
import { SettingsService } from 'src/app/services/settings.service'
import { appLogoUrl } from 'src/app/utils/app-logo'

@Component({
  selector: 'pngx-brand-logo',
  templateUrl: './brand-logo.component.html',
  styleUrls: ['./brand-logo.component.scss'],
})
export class BrandLogoComponent {
  private settingsService = inject(SettingsService)

  @Input()
  height = '2rem'

  get customLogo(): string | null {
    return appLogoUrl(this.settingsService.get(SETTINGS_KEYS.APP_LOGO))
  }

  get appTitle(): string {
    return (
      this.settingsService.get(SETTINGS_KEYS.APP_TITLE) || 'Paperless-ngx'
    )
  }
}

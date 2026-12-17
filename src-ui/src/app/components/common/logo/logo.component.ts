import { Component, Input, inject } from '@angular/core'
import { SETTINGS_KEYS } from 'src/app/data/ui-settings'
import { SettingsService } from 'src/app/services/settings.service'
import { appLogoUrl } from 'src/app/utils/app-logo'

@Component({
  selector: 'pngx-logo',
  templateUrl: './logo.component.html',
  styleUrls: ['./logo.component.scss'],
})
export class LogoComponent {
  private settingsService = inject(SettingsService)

  @Input()
  extra_classes: string

  @Input()
  height = '6em'

  get customLogo(): string | null {
    // RKC: Resolve the uploaded logo URL through the shared helper
    return appLogoUrl(this.settingsService.get(SETTINGS_KEYS.APP_LOGO))
    // /end RKC edit
  }

  getClasses() {
    return ['logo'].concat(this.extra_classes).join(' ')
  }
}

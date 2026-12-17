import { ComponentFixture, TestBed } from '@angular/core/testing'

import { provideHttpClient, withInterceptorsFromDi } from '@angular/common/http'
import { provideHttpClientTesting } from '@angular/common/http/testing'
import { By } from '@angular/platform-browser'
import { SETTINGS_KEYS } from 'src/app/data/ui-settings'
import { SettingsService } from 'src/app/services/settings.service'
import { BrandLogoComponent } from './brand-logo.component'

describe('BrandLogoComponent', () => {
  let component: BrandLogoComponent
  let fixture: ComponentFixture<BrandLogoComponent>
  let settingsService: SettingsService

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [BrandLogoComponent],
      providers: [
        provideHttpClient(withInterceptorsFromDi()),
        provideHttpClientTesting(),
      ],
    })
    settingsService = TestBed.inject(SettingsService)
    fixture = TestBed.createComponent(BrandLogoComponent)
    component = fixture.componentInstance
    fixture.detectChanges()
  })

  it('should render the built-in mark when no logo is uploaded', () => {
    expect(fixture.debugElement.queryAll(By.css('svg.brand-logo'))).toHaveLength(
      1
    )
    expect(fixture.debugElement.queryAll(By.css('circle.disc'))).toHaveLength(1)
    expect(fixture.debugElement.queryAll(By.css('path.glyph'))).toHaveLength(1)
    expect(fixture.debugElement.queryAll(By.css('img'))).toHaveLength(0)
  })

  it('should prefer the uploaded logo', () => {
    settingsService.set(SETTINGS_KEYS.APP_LOGO, '/logo/test.png')
    fixture.detectChanges()
    const img = fixture.debugElement.query(By.css('img.brand-logo'))
    expect(img).not.toBeNull()
    expect((img.nativeElement as HTMLImageElement).getAttribute('src')).toEqual(
      'http://localhost:8000/logo/test.png'
    )
    expect(fixture.debugElement.queryAll(By.css('svg'))).toHaveLength(0)
  })

  it('should support setting height', () => {
    expect(fixture.debugElement.query(By.css('svg')).attributes.style).toEqual(
      'height:2rem;width:2rem'
    )
    component.height = '3rem'
    fixture.detectChanges()
    expect(fixture.debugElement.query(By.css('svg')).attributes.style).toEqual(
      'height:3rem;width:3rem'
    )
  })
})

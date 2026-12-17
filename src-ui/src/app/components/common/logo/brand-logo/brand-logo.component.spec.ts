import { ComponentFixture, TestBed } from '@angular/core/testing'

import { provideHttpClient, withInterceptorsFromDi } from '@angular/common/http'
import {
  HttpTestingController,
  provideHttpClientTesting,
} from '@angular/common/http/testing'
import { By } from '@angular/platform-browser'
import { SETTINGS_KEYS } from 'src/app/data/ui-settings'
import { SettingsService } from 'src/app/services/settings.service'
import { BrandLogoComponent } from './brand-logo.component'

const LOGO_URL = 'http://localhost:8000/logo/test.svg'

const SVG_SOURCE =
  '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">' +
  '<circle cx="5" cy="5" r="5" fill="#4D2EAD"/>' +
  '<path fill="#FBFDFC" d="M1 1h2v2H1z"/>' +
  '</svg>'

describe('BrandLogoComponent', () => {
  let component: BrandLogoComponent
  let fixture: ComponentFixture<BrandLogoComponent>
  let settingsService: SettingsService
  let httpTesting: HttpTestingController

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [BrandLogoComponent],
      providers: [
        provideHttpClient(withInterceptorsFromDi()),
        provideHttpClientTesting(),
      ],
    })
    settingsService = TestBed.inject(SettingsService)
    httpTesting = TestBed.inject(HttpTestingController)
    fixture = TestBed.createComponent(BrandLogoComponent)
    component = fixture.componentInstance
  })

  afterEach(() => httpTesting.verify())

  it('should render the built-in mark when no logo is uploaded', () => {
    fixture.detectChanges()

    expect(fixture.debugElement.queryAll(By.css('svg.brand-logo'))).toHaveLength(
      1
    )
    expect(fixture.debugElement.queryAll(By.css('circle.disc'))).toHaveLength(1)
    expect(fixture.debugElement.queryAll(By.css('path.glyph'))).toHaveLength(1)
    expect(fixture.debugElement.queryAll(By.css('img'))).toHaveLength(0)
  })

  it('should show a non-SVG upload as uploaded', () => {
    settingsService.set(SETTINGS_KEYS.APP_LOGO, '/logo/test.png')
    fixture.detectChanges()

    const img = fixture.debugElement.query(By.css('img.brand-logo'))
    expect((img.nativeElement as HTMLImageElement).getAttribute('src')).toEqual(
      'http://localhost:8000/logo/test.png'
    )
  })

  it('should repaint an uploaded SVG in the theme palette', () => {
    settingsService.set(SETTINGS_KEYS.APP_LOGO, '/logo/test.svg')
    fixture.detectChanges()

    httpTesting.expectOne(LOGO_URL).flush(SVG_SOURCE)
    fixture.detectChanges()

    const span = fixture.debugElement.query(By.css('span.brand-logo'))
    expect(span).not.toBeNull()
    const markup = (span.nativeElement as HTMLElement).innerHTML
    expect(markup).toContain('brand-backdrop')
    expect(markup).toContain('brand-ink')
    expect(markup).not.toContain('#4D2EAD')
    expect(fixture.debugElement.queryAll(By.css('img'))).toHaveLength(0)
  })

  it('should fall back to the uploaded file when the SVG cannot be re-rendered', () => {
    settingsService.set(SETTINGS_KEYS.APP_LOGO, '/logo/test.svg')
    fixture.detectChanges()

    httpTesting.expectOne(LOGO_URL).flush('not an svg')
    fixture.detectChanges()

    const img = fixture.debugElement.query(By.css('img.brand-logo'))
    expect((img.nativeElement as HTMLImageElement).getAttribute('src')).toEqual(
      LOGO_URL
    )
  })

  it('should support setting height', () => {
    fixture.detectChanges()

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

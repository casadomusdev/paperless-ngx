import { environment } from 'src/environments/environment'
import { appLogoUrl } from './app-logo'

describe('appLogoUrl', () => {
  it('should resolve a stored logo path to an absolute url', () => {
    expect(environment.apiBaseUrl).toEqual('http://localhost:8000/api/')
    expect(appLogoUrl('/logo/test.png')).toEqual(
      'http://localhost:8000/logo/test.png'
    )
  })

  it('should return null when no logo is configured', () => {
    expect(appLogoUrl(null)).toBeNull()
    expect(appLogoUrl('')).toBeNull()
  })
})

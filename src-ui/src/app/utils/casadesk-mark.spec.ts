import {
  applyBrandFavicon,
  casadeskFaviconUrl,
  CASADESK_GLYPH_PATH,
} from './casadesk-mark'

const decode = (url: string): string =>
  decodeURIComponent(url.split(',')[1])

describe('casadesk mark', () => {
  it('should build a favicon data url in the given colours', () => {
    const url = casadeskFaviconUrl('#17541f', '#f8f9fa')
    expect(url.startsWith('data:image/svg+xml,')).toBe(true)

    const svg = decode(url)
    expect(svg).toContain('viewBox="0 0 1024 1024"')
    expect(svg).toContain('fill="#17541f"')
    expect(svg).toContain('fill="#f8f9fa"')
    expect(svg).toContain(CASADESK_GLYPH_PATH)
  })

  it('should fall back to the default palette for invalid colours', () => {
    const svg = decode(casadeskFaviconUrl('"><script>', 'not-a-colour'))
    expect(svg).toContain('fill="#17541f"')
    expect(svg).toContain('fill="#f8f9fa"')
    expect(svg).not.toContain('script')
  })

  it('should point an existing icon link at the mark', () => {
    const doc = document.implementation.createHTMLDocument('brand')
    const link = doc.createElement('link')
    link.rel = 'icon'
    link.setAttribute('href', 'favicon.ico?v=2')
    doc.head.appendChild(link)

    applyBrandFavicon(doc, '#800000', '#ffffff')

    expect(link.type).toBe('image/svg+xml')
    const href = link.getAttribute('href') as string
    expect(href.startsWith('data:image/svg+xml,')).toBe(true)
    expect(decode(href)).toContain('#800000')
  })

  it('should create an icon link when the document has none', () => {
    const doc = document.implementation.createHTMLDocument('brand')

    applyBrandFavicon(doc, '#17541f', '#f8f9fa')

    const link = doc.querySelector('link[rel~="icon"]') as HTMLLinkElement
    expect(link).not.toBeNull()
    expect(
      (link.getAttribute('href') as string).startsWith('data:image/svg+xml,')
    ).toBe(true)
  })
})

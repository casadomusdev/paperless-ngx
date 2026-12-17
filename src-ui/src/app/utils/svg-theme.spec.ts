import {
  BRAND_BACKDROP_CLASS,
  BRAND_INK_CLASS,
  BRAND_STROKE_CLASS,
  themedSvgMarkup,
} from './svg-theme'

const NS = 'xmlns="http://www.w3.org/2000/svg"'

const TWO_SHAPES =
  `<svg ${NS} viewBox="0 0 10 10">` +
  '<circle cx="5" cy="5" r="5" fill="#4D2EAD"/>' +
  '<path fill="#FBFDFC" fill-rule="evenodd" d="M1 1h2v2H1z"/>' +
  '</svg>'

const ONE_SHAPE = `<svg ${NS} viewBox="0 0 10 10"><path d="M0 0h1v1H0z"/></svg>`

const parse = (markup: string): SVGSVGElement => {
  const host = document.createElement('div')
  host.innerHTML = markup
  return host.querySelector('svg') as SVGSVGElement
}

const themed = (source: string): SVGSVGElement =>
  parse(themedSvgMarkup(source) as string)

describe('themedSvgMarkup', () => {
  it('should paint the first shape as the backdrop and the rest as ink', () => {
    const svg = themed(TWO_SHAPES)
    expect(
      (svg.querySelector(`.${BRAND_BACKDROP_CLASS}`) as Element).tagName.toLowerCase()
    ).toEqual('circle')
    expect(
      (svg.querySelector(`.${BRAND_INK_CLASS}`) as Element).tagName.toLowerCase()
    ).toEqual('path')
  })

  it('should paint a single-shape logo entirely in ink', () => {
    const svg = themed(ONE_SHAPE)
    expect(svg.querySelector(`.${BRAND_INK_CLASS}`)).not.toBeNull()
    expect(svg.querySelector(`.${BRAND_BACKDROP_CLASS}`)).toBeNull()
  })

  it('should drop the colours of the source file', () => {
    const markup = themedSvgMarkup(TWO_SHAPES)
    expect(markup).not.toContain('#4D2EAD')
    expect(markup).not.toContain('#FBFDFC')
  })

  it('should strip unsafe elements and attributes', () => {
    const markup = themedSvgMarkup(
      `<svg ${NS} viewBox="0 0 10 10">` +
        '<script>alert(1)</script>' +
        '<foreignObject><body>x</body></foreignObject>' +
        '<a href="javascript:alert(1)">' +
        '<path d="M0 0h1v1H0z" onclick="alert(1)"/>' +
        '</a>' +
        '</svg>'
    )
    expect(markup).not.toContain('script')
    expect(markup).not.toContain('onclick')
    expect(markup).not.toContain('javascript')
    expect(markup).not.toContain('foreignObject')
  })

  it('should derive a viewBox from width and height', () => {
    expect(
      themedSvgMarkup(
        `<svg ${NS} width="24" height="12"><path d="M0 0h1v1H0z"/></svg>`
      )
    ).toContain('viewBox="0 0 24 12"')
  })

  it('should keep unfilled shapes unfilled and flag stroked shapes', () => {
    const svg = themed(
      `<svg ${NS} viewBox="0 0 10 10">` +
        '<path d="M0 0h1v1H0z" fill="none" stroke="#000" stroke-width="2"/>' +
        '<path d="M2 2h1v1H2z"/>' +
        '</svg>'
    )
    const first = svg.querySelector(
      `.${BRAND_BACKDROP_CLASS}`
    ) as SVGElement
    expect(first.getAttribute('style')).toEqual('fill:none')
    expect(first.getAttribute('stroke-width')).toEqual('2')
    expect(first.classList.contains(BRAND_STROKE_CLASS)).toBe(true)
  })

  it('should refuse input it cannot re-render', () => {
    expect(themedSvgMarkup('<div>nope</div>')).toBeNull()
    expect(themedSvgMarkup('<svg><path d="M0 0"></svg>')).toBeNull()
    expect(themedSvgMarkup(`<svg ${NS} viewBox="0 0 10 10"></svg>`)).toBeNull()
  })
})

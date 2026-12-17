// RKC: Re-render an uploaded SVG logo in the theme palette. The source is never trusted as
// markup — it is rebuilt from a whitelist of safe SVG elements and attributes — and the
// shapes are painted in document order: the first shape is the backdrop, everything after
// it is ink. Gradients, clip paths and <use> references are flattened away.
const SVG_NS = 'http://www.w3.org/2000/svg'

export const BRAND_BACKDROP_CLASS = 'brand-backdrop'
export const BRAND_INK_CLASS = 'brand-ink'
export const BRAND_STROKE_CLASS = 'brand-stroke'

const SHAPE_TAGS = new Set([
  'path',
  'circle',
  'rect',
  'ellipse',
  'line',
  'polyline',
  'polygon',
  'text',
  'tspan',
])

const SHAPE_ATTRS = [
  'd',
  'cx',
  'cy',
  'r',
  'rx',
  'ry',
  'x',
  'y',
  'width',
  'height',
  'x1',
  'y1',
  'x2',
  'y2',
  'points',
  'transform',
  'fill-rule',
  'clip-rule',
  'opacity',
  'stroke-width',
  'stroke-linecap',
  'stroke-linejoin',
  'stroke-miterlimit',
  'stroke-dasharray',
  'stroke-dashoffset',
  'font-family',
  'font-size',
  'font-weight',
  'letter-spacing',
  'text-anchor',
]

const GROUP_ATTRS = ['transform', 'opacity']

export function themedSvgMarkup(source: string): string | null {
  let root: Element
  try {
    const parsed = new DOMParser().parseFromString(source, 'image/svg+xml')
    if (parsed.getElementsByTagName('parsererror').length) {
      return null
    }
    root = parsed.documentElement
  } catch {
    return null
  }
  if (!root || localName(root) !== 'svg') {
    return null
  }

  const viewBox = root.getAttribute('viewBox') || boxFromSize(root)
  if (!viewBox) {
    return null
  }

  const shapes: Element[] = []
  collectShapes(root, shapes)
  if (!shapes.length) {
    return null
  }

  const roles = new Map<Element, string>()
  shapes.forEach((shape, index) => {
    roles.set(
      shape,
      index === 0 && shapes.length > 1 ? BRAND_BACKDROP_CLASS : BRAND_INK_CLASS
    )
  })

  const svg = document.createElementNS(SVG_NS, 'svg')
  svg.setAttribute('class', 'brand-logo')
  svg.setAttribute('viewBox', viewBox)
  svg.setAttribute(
    'preserveAspectRatio',
    root.getAttribute('preserveAspectRatio') || 'xMidYMid meet'
  )
  svg.setAttribute('style', 'display:block;width:100%;height:100%')
  svg.setAttribute('aria-hidden', 'true')
  svg.setAttribute('focusable', 'false')
  copyShapes(root, svg, roles)

  return new XMLSerializer().serializeToString(svg)
}

function localName(element: Element): string {
  return (element.localName || element.nodeName).toLowerCase()
}

function boxFromSize(root: Element): string | null {
  const size = (name: string): number => {
    const value = parseFloat(root.getAttribute(name) || '')
    return isFinite(value) && value > 0 ? value : NaN
  }
  const width = size('width')
  const height = size('height')
  return isFinite(width) && isFinite(height) ? `0 0 ${width} ${height}` : null
}

function collectShapes(element: Element, shapes: Element[]): void {
  for (const child of Array.from(element.children)) {
    const tag = localName(child)
    if (SHAPE_TAGS.has(tag)) {
      shapes.push(child)
    } else if (tag === 'g') {
      collectShapes(child, shapes)
    }
  }
}

function copyAttributes(from: Element, to: Element, names: string[]): void {
  for (const name of names) {
    const value = from.getAttribute(name)
    if (value !== null) {
      to.setAttribute(name, value)
    }
  }
}

function copyShapes(
  from: Element,
  to: Element,
  roles: Map<Element, string>
): void {
  for (const child of Array.from(from.children)) {
    const tag = localName(child)
    const role = roles.get(child)
    if (role) {
      const shape = document.createElementNS(SVG_NS, tag)
      copyAttributes(child, shape, SHAPE_ATTRS)
      shape.setAttribute('class', role)
      if ((child.getAttribute('fill') || '').toLowerCase() === 'none') {
        shape.setAttribute('style', 'fill:none')
      }
      const stroke = (child.getAttribute('stroke') || '').toLowerCase()
      if (stroke && stroke !== 'none') {
        shape.classList.add(BRAND_STROKE_CLASS)
      }
      if (tag === 'text' || tag === 'tspan') {
        shape.textContent = child.textContent
      }
      to.appendChild(shape)
    } else if (tag === 'g') {
      const group = document.createElementNS(SVG_NS, 'g')
      copyAttributes(child, group, GROUP_ATTRS)
      to.appendChild(group)
      copyShapes(child, group, roles)
    }
  }
}

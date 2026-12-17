// RKC: Single source of the CasaDesk mark geometry — the topbar brand logo and the browser
// favicon are both drawn from it, so the path data lives here exactly once.

export const CASADESK_VIEWBOX = '0 0 1024 1024'

export const CASADESK_GLYPH_PATH =
  'M511.66 143.54A53.26 53.26 0 0 1 541.45 152.58L615.4 195.06L762.2 281.77L810.86 310.49A50.75 50.75 0 0 1 828.95 331.61A69.81 69.81 0 0 1 833.79 365.48L834 637.5A215.45 215.45 0 0 1 833.02 675.5A51.38 51.38 0 0 1 820.44 701.93A71.18 71.18 0 0 1 798.24 718.13L627.96 819.94L603.6 834.41L601.48 832.72L601.51 720.4L603.64 716.91L706.56 654.67A60.33 60.33 0 0 0 728.12 622.12L729.82 612.47L729.94 406.03A74.3 74.3 0 0 0 721.33 380.25A39.49 39.49 0 0 0 705.31 364.71L568.5 283.6L568.5 371.5A1322.69 1322.69 0 0 1 567.95 457.83L566.73 459.51L464.16 520.75L463.43 166.94L465.88 164.32L486.88 151.99A47.51 47.51 0 0 1 511.34 143.83L511.66 143.66ZM431.35 183.25A129.34 129.34 0 0 1 431.56 211.46L432 298.35A194.66 194.66 0 0 1 404.85 314.7L322.77 364.32A57.44 57.44 0 0 0 302.16 387.07A71.17 71.17 0 0 0 296.82 422.96L296.5 596L296.62 609.04A57.37 57.37 0 0 0 322.89 656.1A3900.2 3900.2 0 0 1 431.33 719.46L432.02 827.68L432.8 830.62L431.65 836.18L230.6 719.45A79.06 79.06 0 0 1 209.06 705.53L203.19 697.78A27.65 27.65 0 0 1 195.58 683.87A22.4 22.4 0 0 1 193.27 669.05L193 386L192.21 369.49A79.22 79.22 0 0 1 195.57 337.63A55.1 55.1 0 0 1 209.6 316.1A80.27 80.27 0 0 1 230.96 302.11L253.5 288.99L431.35 183.25ZM567.73 493.06L568.77 493.54L567.9 672.6L568.23 852.89L567.79 853.48L544.73 867.78A46.13 46.13 0 0 1 488.56 869.87L464.39 855.55L463.98 854.72L463.7 557.41A712.21 712.21 0 0 1 515.56 525.2L567.73 493.06Z'

const HEX_COLOR = /^#[0-9a-fA-F]{3,8}$/

function safeColor(color: string, fallback: string): string {
  return HEX_COLOR.test(color ?? '') ? color : fallback
}

/**
 * Favicon data URL of the mark: a disc in `disc` colour carrying the glyph in `glyph`
 * colour. Colours come from the theme, so the tab icon follows the configured theme colour.
 */
export function casadeskFaviconUrl(disc: string, glyph: string): string {
  const svg =
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${CASADESK_VIEWBOX}">` +
    `<circle cx="512" cy="512" r="512" fill="${safeColor(disc, '#17541f')}"/>` +
    `<path fill="${safeColor(glyph, '#f8f9fa')}" fill-rule="evenodd" d="${CASADESK_GLYPH_PATH}"/>` +
    `</svg>`
  return `data:image/svg+xml,${encodeURIComponent(svg)}`
}

/** Points the document's favicon at the theme-coloured mark, creating the link if needed. */
export function applyBrandFavicon(
  doc: Document,
  disc: string,
  glyph: string
): void {
  let link = doc.querySelector<HTMLLinkElement>('link[rel~="icon"]')
  if (!link) {
    link = doc.createElement('link')
    link.rel = 'icon'
    doc.head.appendChild(link)
  }
  link.type = 'image/svg+xml'
  link.href = casadeskFaviconUrl(disc, glyph)
}

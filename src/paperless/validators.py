from django.core.exceptions import ValidationError
from lxml import etree

ALLOWED_SVG_TAGS: set[str] = {
    "svg",
    "g",
    "path",
    "rect",
    "circle",
    "ellipse",
    "line",
    "polyline",
    "polygon",
    "text",
    "tspan",
    "defs",
    "linearGradient",
    "radialGradient",
    "stop",
    "clipPath",
    "use",
    "title",
    "desc",
}

ALLOWED_SVG_ATTRIBUTES: set[str] = {
    "id",
    "class",
    "style",
    "d",
    "fill",
    "fill-rule",
    "stroke",
    "stroke-width",
    "stroke-linecap",
    "stroke-linejoin",
    "stroke-miterlimit",
    "stroke-dasharray",
    "stroke-dashoffset",
    "stroke-opacity",
    "transform",
    "x",
    "y",
    "cx",
    "cy",
    "r",
    "rx",
    "ry",
    "width",
    "height",
    "x1",
    "y1",
    "x2",
    "y2",
    "gradientTransform",
    "gradientUnits",
    "offset",
    "stop-color",
    "stop-opacity",
    "clip-path",
    "viewBox",
    "preserveAspectRatio",
    "href",
    "xlink:href",
    "font-family",
    "font-size",
    "font-weight",
    "text-anchor",
    "xmlns",
    "xmlns:xlink",
}

# RKC: The whitelists above carry camelCase names (viewBox, preserveAspectRatio,
# gradientTransform, linearGradient, clipPath, ...) while real SVG files are matched
# case-insensitively, so pre-compute lowercase lookups. xlink attributes are reported
# by lxml in their namespaced form, so normalise them back to the xlink:name shape.
XLINK_NAMESPACE = "{http://www.w3.org/1999/xlink}"
ALLOWED_SVG_TAGS_LOWER: set[str] = {tag.lower() for tag in ALLOWED_SVG_TAGS}
ALLOWED_SVG_ATTRIBUTES_LOWER: set[str] = {
    attr.lower() for attr in ALLOWED_SVG_ATTRIBUTES
}
# /end RKC edit


def reject_dangerous_svg(file):
    """
    Rejects SVG files that contain dangerous tags or attributes.
    Raises ValidationError if unsafe content is found.
    See GHSA-6p53-hqqw-8j62
    """
    try:
        parser = etree.XMLParser(resolve_entities=False)
        file.seek(0)
        tree = etree.parse(file, parser)
        root = tree.getroot()
    except etree.XMLSyntaxError:
        raise ValidationError("Invalid SVG file.")

    for element in root.iter():
        tag = etree.QName(element.tag).localname
        # RKC: Match the tag whitelist case-insensitively (linearGradient, clipPath, ...)
        if tag.lower() not in ALLOWED_SVG_TAGS_LOWER:
            raise ValidationError(f"Disallowed SVG tag: <{tag}>")
        # /end RKC edit

        for attr_name, attr_value in element.attrib.items():
            attr_name_lower = attr_name.lower()
            # RKC: Match the attribute whitelist case-insensitively (viewBox,
            # preserveAspectRatio, gradientTransform, ...) and normalise namespaced
            # xlink attributes back to the xlink:name shape of the whitelist
            if attr_name_lower.startswith(XLINK_NAMESPACE):
                attr_name_lower = f"xlink:{attr_name_lower[len(XLINK_NAMESPACE) :]}"
            if attr_name_lower not in ALLOWED_SVG_ATTRIBUTES_LOWER:
                raise ValidationError(f"Disallowed SVG attribute: {attr_name}")
            # /end RKC edit

            if attr_name_lower in {
                "href",
                "xlink:href",
            } and attr_value.strip().lower().startswith("javascript:"):
                raise ValidationError(f"Disallowed javascript: URI in {attr_name}")

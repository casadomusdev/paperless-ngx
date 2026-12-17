from io import BytesIO

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from paperless.validators import reject_dangerous_svg

SVG_NS = 'xmlns="http://www.w3.org/2000/svg"'


def _svg(body: str) -> BytesIO:
    return BytesIO(f"<svg {SVG_NS}>{body}</svg>".encode())


class TestRejectDangerousSvg(SimpleTestCase):
    def test_accepts_camelcase_attributes(self):
        """
        GIVEN:
            - An SVG using camelCase attributes (viewBox, preserveAspectRatio)
        WHEN:
            - Validated
        THEN:
            - Accepted, no ValidationError
        """
        reject_dangerous_svg(
            BytesIO(
                f'<svg {SVG_NS} viewBox="0 0 10 10" '
                'preserveAspectRatio="xMidYMid meet" width="10" height="10">'
                '<circle cx="5" cy="5" r="5" fill="#4D2EAD"/>'
                "</svg>".encode(),
            ),
        )

    def test_accepts_camelcase_tags(self):
        """
        GIVEN:
            - An SVG using camelCase tags (linearGradient, clipPath)
        WHEN:
            - Validated
        THEN:
            - Accepted, no ValidationError
        """
        reject_dangerous_svg(
            _svg(
                "<defs>"
                '<linearGradient id="g" gradientUnits="userSpaceOnUse">'
                '<stop offset="0" stop-color="#fff"/>'
                "</linearGradient>"
                '<clipPath id="c"><rect x="0" y="0" width="1" height="1"/></clipPath>'
                "</defs>"
                '<path d="M0 0" fill="url(#g)" clip-path="url(#c)"/>',
            ),
        )

    def test_accepts_namespaced_xlink_href(self):
        """
        GIVEN:
            - An SVG referencing a symbol via the xlink namespace
        WHEN:
            - Validated
        THEN:
            - Accepted, no ValidationError
        """
        reject_dangerous_svg(
            BytesIO(
                f'<svg {SVG_NS} xmlns:xlink="http://www.w3.org/1999/xlink" '
                'viewBox="0 0 10 10">'
                '<use xlink:href="#symbol"/>'
                '<path d="M0 0"/>'
                "</svg>".encode(),
            ),
        )

    def test_rejects_script_tag(self):
        """
        GIVEN:
            - An SVG containing a <script> tag
        WHEN:
            - Validated
        THEN:
            - ValidationError
        """
        with self.assertRaises(ValidationError):
            reject_dangerous_svg(_svg("<script>alert(1)</script>"))

    def test_rejects_event_attribute(self):
        """
        GIVEN:
            - An SVG carrying an inline event handler
        WHEN:
            - Validated
        THEN:
            - ValidationError
        """
        with self.assertRaises(ValidationError):
            reject_dangerous_svg(_svg('<circle cx="1" cy="1" r="1" onload="x()"/>'))

    def test_rejects_javascript_href(self):
        """
        GIVEN:
            - An SVG whose href uses the javascript: scheme
        WHEN:
            - Validated
        THEN:
            - ValidationError
        """
        with self.assertRaises(ValidationError):
            reject_dangerous_svg(
                BytesIO(
                    f'<svg {SVG_NS} xmlns:xlink="http://www.w3.org/1999/xlink">'
                    '<use xlink:href="javascript:alert(1)"/>'
                    "</svg>".encode(),
                ),
            )

    def test_rejects_invalid_xml(self):
        """
        GIVEN:
            - A file that is not well-formed XML
        WHEN:
            - Validated
        THEN:
            - ValidationError
        """
        with self.assertRaises(ValidationError):
            reject_dangerous_svg(BytesIO(b"<svg><path></svg>"))

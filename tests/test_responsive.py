import pytest


VIEWPORTS = [
    ("desktop_1920x1080", 1920, 1080),
    ("laptop_1366x768", 1366, 768),
    ("tablet_768x1024", 768, 1024),
    ("mobile_390x844", 390, 844),
    ("small_mobile_360x800", 360, 800),
]


@pytest.mark.responsive
class TestResponsiveDesign:
    @pytest.mark.parametrize("label,width,height", VIEWPORTS)
    def test_no_horizontal_overflow_across_viewports(self, tracked_page, base_url, label, width, height):
        """Verify Home and Products pages have no horizontal scrollbar overflow at each viewport."""
        tracked_page.set_viewport_size({"width": width, "height": height})

        for path in ["/", "/products"]:
            tracked_page.goto(f"{base_url}{path}", wait_until="domcontentloaded")
            tracked_page.wait_for_timeout(1200)

            overflow = tracked_page.evaluate(
                """() => ({
                    scrollWidth: document.documentElement.scrollWidth,
                    clientWidth: document.documentElement.clientWidth
                })"""
            )
            assert overflow["scrollWidth"] <= overflow["clientWidth"] + 2, (
                f"Horizontal overflow at {label} ({width}x{height}) on {path}: "
                f"scrollWidth={overflow['scrollWidth']} > clientWidth={overflow['clientWidth']}"
            )

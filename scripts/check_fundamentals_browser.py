"""Exercise the published fundamentals controls in a real Chromium browser."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def check_page(page, url, language, kind):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url, wait_until="domcontentloaded")
    expect(page.locator("html")).to_have_attribute("lang", language)
    if kind == "qubit":
        theta = page.locator("#qe-theta")
        phi = page.locator("#qe-phi")
        expect(theta).to_be_visible()
        theta.press("Home")
        expect(page.locator("#qe-state")).to_contain_text("r = (0.0000, 0.0000, 1.0000)")
        phi.press("End")
        expect(page.locator("#qe-state")).to_contain_text("r = (0.0000, 0.0000, 1.0000)")
        theta.press("End")
        expect(page.locator("#qe-state")).to_contain_text("r = (0.0000, 0.0000, -1.0000)")
        expect(page.locator("#qe-prob tbody tr")).to_have_count(3)
        page.locator("#qe-reset").click()
        expect(theta).to_have_value("60")
        expect(phi).to_have_value("45")
    elif kind == "interference":
        phase = page.locator("#ie-phi")
        eta = page.locator("#ie-eta")
        expect(phase).to_be_visible()
        phase.press("Home")
        eta.press("End")
        expect(page.locator("#ie-state")).to_contain_text("P(0) = 1.0000")
        eta.press("Home")
        expect(page.locator("#ie-state")).to_contain_text("P(0) = 0.5000")
        phase.press("End")
        expect(page.locator("#ie-state")).to_contain_text("P(0) = 0.5000")
        page.locator("#ie-reset").click()
        expect(phase).to_have_value("60")
        expect(eta).to_have_value("100")
        expect(page.locator("#ie-state")).to_contain_text("P(0) = 0.7500")
    elif kind == "gate":
        gate = page.locator("#ge-gate")
        state = page.locator("#ge-input")
        angle = page.locator("#ge-angle")
        expect(gate).to_be_visible()
        expect(angle).to_be_disabled()
        expect(page.locator("#ge-state")).to_contain_text("P(0) = 0.5000")
        gate.select_option("Z")
        state.select_option("+")
        expect(page.locator("#ge-state")).to_contain_text("r = (-1.0000, 0.0000, 0.0000)")
        state.select_option("0")
        gate.select_option("RY")
        expect(angle).to_be_enabled()
        expect(page.locator("#ge-state")).to_contain_text("P(0) = 0.7500")
        angle.press("Home")
        expect(page.locator("#ge-state")).to_contain_text("P(0) = 1.0000")
    else:
        theta = page.locator("#se-theta")
        phi = page.locator("#se-phi")
        expect(theta).to_be_visible()
        expect(page.locator("#se-state")).to_contain_text("S = 1.0000 bits")
        expect(page.locator("#se-state")).to_contain_text("⟨XX⟩ = 1.0000")
        theta.press("Home")
        expect(page.locator("#se-state")).to_contain_text("S = 0.0000 bits")
        expect(page.locator("#se-state")).to_contain_text("P(00) = 1.0000")
        theta.press("End")
        expect(page.locator("#se-state")).to_contain_text("P(11) = 1.0000")
        page.locator("#se-reset").click()
        expect(theta).to_have_value("45")
        expect(phi).to_have_value("0")
        expect(page.locator("#se-state")).to_contain_text("S = 1.0000 bits")
        phi.press("Home")
        phi.press("ArrowRight")
        expect(page.locator("#se-state")).to_contain_text("S = 1.0000 bits")
    assert not errors, errors


def check_fundamentals_navigation(page, base, prefix, language, width, target):
    """The legacy quick review and chapter pages must share the course sidebar."""
    sidebar = page.locator(".md-sidebar--primary")
    curriculum = "مسیر جامع و فهرست ۲۰ فصل" if language == "fa" else "Curriculum and 20-chapter map"
    chapters = sorted((ROOT / "learning" / language / "fundamentals").glob("[0-9][0-9].md"))

    def open_drawer():
        if width < 1000:
            page.locator('header label[for="__drawer"]').click()

    def check_chapters():
        for chapter in chapters:
            suffix = chapter.stem + "/"
            link = sidebar.locator(f'a[href$="/{suffix}"], a[href="{suffix}"]')
            expect(link.first).to_be_visible()

    page.goto(f"{base}{prefix}/start/fundamentals/", wait_until="domcontentloaded")
    open_drawer()
    course = sidebar.get_by_role("link", name=curriculum, exact=True)
    expect(course).to_be_visible()
    check_chapters()
    page.screenshot(path=str(target / f"{language}-fundamentals-navigation-{width}.png"))
    course.click()
    expect(page).to_have_url(f"{base}{prefix}/fundamentals/")
    open_drawer()
    check_chapters()
    sidebar.locator('a[href$="/01/"], a[href="01/"]').first.click()
    expect(page).to_have_url(f"{base}{prefix}/fundamentals/01/")
    open_drawer()
    expect(sidebar.get_by_role("link", name=curriculum, exact=True)).to_be_visible()


def check_homepage(page, base, prefix, language, width, target):
    """Ensure the homepage only exposes category-level entry points."""
    page.goto(f"{base}{prefix}/", wait_until="domcontentloaded")
    expect(page.locator("html")).to_have_attribute("lang", language)
    cards = page.locator(".lab-home-categories .lab-home-category")
    expect(cards).to_have_count(6)
    expect(page.locator(".lab-home-hero .lab-home-art img")).to_be_visible()
    columns = page.locator(".lab-home-categories").evaluate(
        "(node) => getComputedStyle(node).gridTemplateColumns.split(' ').length"
    )
    assert columns == (1 if width == 390 else 3), columns
    slugs = ("fundamentals", "audio", "image", "processing", "workshops", "research")
    for index, slug in enumerate(slugs):
        card = cards.nth(index)
        link = card.locator("a.lab-link")
        icon = card.locator(".lab-category-art img")
        expect(icon).to_be_visible()
        expect(icon).to_have_js_property("complete", True)
        assert icon.evaluate("(image) => image.naturalWidth > 0")
        assert icon.get_attribute("src").endswith(f"category-{slug}.svg")
        expect(link).to_be_visible()
        assert link.evaluate("(a) => new URL(a.href).pathname") == f"{prefix}/{slug}/"
    assert page.locator(".lab-home-categories .lab-card").count() == 0
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2")
    original_scheme = page.locator("body").get_attribute("data-md-color-scheme")
    for scheme in ("default", "slate"):
        page.locator("body").evaluate(
            "(body, scheme) => body.setAttribute('data-md-color-scheme', scheme)", scheme
        )
        expect(page.locator(".md-main")).to_have_css("background-color", "rgb(11, 30, 52)")
        expect(page.locator(".lab-home-hero")).to_have_css("background-color", "rgb(11, 30, 52)")
        expect(cards.first).to_have_css("background-color", "rgb(19, 44, 70)")
        expect(cards.first.locator("h3")).to_have_css("color", "rgb(238, 247, 255)")
        expect(cards.first.locator("a.lab-link")).to_have_css("color", "rgb(7, 22, 41)")
        filename = f"{language}-homepage-{width}-{scheme}.png"
        page.screenshot(path=str(target / filename), full_page=True)
    if original_scheme:
        page.locator("body").evaluate(
            "(body, scheme) => body.setAttribute('data-md-color-scheme', scheme)", original_scheme
        )
    for index, slug in enumerate(slugs):
        cards.nth(index).locator("a.lab-link").click()
        expect(page).to_have_url(f"{base}{prefix}/{slug}/")
        expect(page.locator("article h1").first).to_be_visible()
        page.goto(f"{base}{prefix}/", wait_until="domcontentloaded")


def main():
    handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT / "site"))
    target = ROOT / "artifacts" / "fundamentals-browser"
    target.mkdir(parents=True, exist_ok=True)
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch()
                for language, prefix in (("en", ""), ("fa", "/fa")):
                    for width in (390, 1280):
                        page = browser.new_page(viewport={"width": width, "height": 900})
                        check_homepage(page, base, prefix, language, width, target)
                        check_fundamentals_navigation(page, base, prefix, language, width, target)
                        page.close()
                        print(f"Navigation passed: {language} {width}px")
                        for kind, slug in (
                            ("qubit", "qubit-explorer"),
                            ("interference", "interference-explorer"),
                            ("schmidt", "schmidt-explorer"),
                            ("gate", "gate-explorer"),
                        ):
                            page = browser.new_page(viewport={"width": width, "height": 900})
                            url = f"{base}{prefix}/fundamentals/{slug}/"
                            check_page(page, url, language, kind)
                            page.screenshot(path=str(target / f"{language}-{kind}-{width}.png"))
                            page.close()
                            print(f"Browser passed: {language} {kind} {width}px")
                browser.close()
        finally:
            server.shutdown()
            worker.join()


if __name__ == "__main__":
    main()

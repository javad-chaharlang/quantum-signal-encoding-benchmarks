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
                        for kind, slug in (
                            ("qubit", "qubit-explorer"),
                            ("interference", "interference-explorer"),
                            ("schmidt", "schmidt-explorer"),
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

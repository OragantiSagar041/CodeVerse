import os
from pathlib import Path
import pytest
from playwright.sync_api import sync_playwright, expect


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as p:
        options = {"headless": True}
        if os.getenv("CHROME_PATH"):
            options["executable_path"] = os.environ["CHROME_PATH"]
        elif (
            os.name == "nt"
            and Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe").exists()
        ):
            options["channel"] = "chrome"
        b = p.chromium.launch(**options)
        yield b
        b.close()


def test_play_submit_resume(browser, service):
    page = browser.new_page(viewport={"width": 1440, "height": 960})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    try:
        page.goto(service[0])
        expect(page.get_by_role("heading", name="World Atlas.")).to_be_visible()
        assert page.locator(".worldcard").count() == 6
        page.get_by_role("button", name="Launch expedition").click()
        editor = page.get_by_role("textbox", name="Mission source code")
        editor.fill('print("EAST")')
        page.get_by_role("button", name="Submit", exact=True).click()
        expect(page.get_by_text("Mission cleared", exact=True)).to_be_visible(
            timeout=22000
        )
        expect(page.locator(".topbar .xp")).to_have_text("50 XP")
        page.reload()
        expect(editor).to_contain_text('print("EAST")')
        page.get_by_role("button", name="Tutor", exact=True).click()
        page.get_by_role("button", name="Give me a hint").click()
        expect(page.locator(".console pre")).to_contain_text("Quotation")
        page.get_by_role("link", name="World Atlas", exact=True).click()
        page.get_by_role("button", name="Search",exact=True).click()
        page.get_by_placeholder("Search worlds, missions or concepts").fill("dock")
        expect(page.locator(".results")).to_contain_text("Dock witnesses")
        assert not errors, errors
    finally:
        page.close()


@pytest.mark.parametrize("width", [360, 768, 1440])
def test_layout_and_atlas_navigation(browser, service, width):
    page = browser.new_page(
        viewport={"width": width, "height": 900}, reduced_motion="reduce"
    )
    try:
        page.goto(service[0])
        expect(page.locator(".worldcard").last).to_be_visible()
        assert page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        )
        page.locator(".worldcard").last.click()
        expect(page.get_by_role("heading", name="Database Detective")).to_be_visible()
        page.get_by_text("Open the ledger", exact=True).click()
        expect(page.get_by_role("textbox", name="Mission source code")).to_be_visible()
        assert page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        )
    finally:
        page.close()


@pytest.mark.parametrize("route", ["atlas", "mission/python-1", "settings", "practice"])
def test_accessible_screens(browser, service, route):
    page = browser.new_page(viewport={"width": 1440, "height": 960})
    try:
        page.goto(service[0] + "/#" + route)
        expect(page.locator("main h1")).to_be_visible()
        if route.startswith("mission"):
            expect(
                page.get_by_role("textbox", name="Mission source code")
            ).to_be_visible()
        page.add_script_tag(
            path=str(
                Path(__file__).resolve().parents[1] / "node_modules/axe-core/axe.min.js"
            )
        )
        failures = page.evaluate("""async () => (await axe.run(document, {runOnly: {
          type:'tag', values:['wcag2a','wcag2aa','wcag21a','wcag21aa']
        }})).violations.map(v=>({id:v.id, nodes:v.nodes.slice(0,5).map(n=>[n.target,n.failureSummary])}))""")
        assert not failures, failures
        if route == "atlas" and os.getenv("CODEVERSE_CAPTURE"):
            page.screenshot(path=os.environ["CODEVERSE_CAPTURE"])
    finally:
        page.close()

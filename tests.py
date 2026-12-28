# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright"]
# ///
from playwright.sync_api import sync_playwright
from pathlib import Path
import shutil, json, os

root = Path(__file__).resolve().parent / "dist"
projects = json.loads((root / "projects.json").read_text())
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=shutil.which("chromium") or shutil.which("google-chrome")
    )
    page = browser.new_page(reduced_motion="reduce")
    errors = []
    requests = []
    page.set_default_timeout(3000)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on(
        "request",
        lambda req: requests.append(req.url) if req.url.startswith("http") else None,
    )
    page.goto((root / "index.html").as_uri())
    page.evaluate("document.fonts.ready")
    assert page.locator(".tile").count() == len(projects)
    assert page.evaluate("Array.from(document.images).every(i=>i.naturalWidth>0)")
    assert page.evaluate('document.fonts.check("16px Instrument")')
    for w in (320, 375, 390, 480, 620, 660, 770, 831, 970, 1080, 1370, 1720):
        page.set_viewport_size(dict(width=w, height=780))
        for mode in ("list", "grid"):
            page.click("[data-mode=" + mode + "]")
            assert page.locator("#catalog").get_attribute("class") == mode
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), w
            assert page.evaluate(
                'Array.from(document.querySelectorAll(".tile h3")).every(e=>e.scrollWidth<=e.clientWidth+1)'
            ), w
        if w in (320, 390, 770, 1370):
            if os.getenv("SCREENSHOTS"):
                page.screenshot(
                    path=f"{os.environ['SCREENSHOTS']}/final{w}.png", full_page=True
                )
            page.click("[data-open=about]")
            page.click("#about [data-open=source]")
            assert page.locator("#source").is_visible()
            for i, p in enumerate(projects):
                assert page.locator(".tile a").nth(i).get_attribute("href") == p["site"]
                assert (
                    page.locator(".repo")
                    .nth(i)
                    .locator("a")
                    .first.get_attribute("href")
                    == p["repository"]
                )
            page.click("#source [data-open=design]")
            page.click(".ec-network summary")
            assert page.locator(".ec-network a").count() == len(projects) + 1
            assert page.evaluate(
                'document.querySelector("#design").scrollWidth <= document.querySelector("#design").clientWidth'
            )
            with page.expect_download() as download:
                page.click("[download]")
            assert (
                download.value.path().read_bytes()
                == (root / "enclaro.css").read_bytes()
            )
            page.keyboard.press("Escape")
            assert not page.locator("dialog[open]").count()
    assert not requests, requests
    page.emulate_media(reduced_motion="no-preference")
    page.click(".dawn")
    assert page.locator(".sailing").count() == 1
    assert not errors, errors
    print(
        "PASS: 12 widths, both views, dialogs, network menu, font, CSS download, landscape, no external requests"
    )
    for p in projects:
        url = p["site"]
        page.route(url, lambda route: route.abort())
        with page.expect_request(url):
            page.goto((root / p["slug"] / "index.html").as_uri(), wait_until="commit")
        print("PASS: /" + p["slug"] + "/ → " + url)
    browser.close()

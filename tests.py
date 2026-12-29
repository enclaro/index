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
    crawler = browser.new_page(java_script_enabled=False)
    for suffix, title, lang in [("", "Argentina, en claro", "es-AR"), ("en", "Argentina, transparent", "en")]:
        crawler.goto((root / suffix / "index.html").as_uri())
        url = "https://estadoenclaro.com/" + suffix
        assert crawler.locator("html").get_attribute("lang") == lang
        assert crawler.locator("h1").inner_text().strip() == title
        assert crawler.title() == "En Claro · " + title
        assert crawler.locator('link[rel=canonical]').get_attribute('href') == url
        for key, value in [('og:title', crawler.title()), ('og:url', url), ('og:image', 'https://estadoenclaro.com/en-claro.jpg'), ('twitter:card', 'summary_large_image')]:
            assert crawler.locator(f'meta[property="{key}"],meta[name="{key}"]').get_attribute('content') == value
        for project in projects:
            assert crawler.locator('#' + project['slug'] + ' .visit').get_attribute('href') == project['site'] + ('?lang=en' if suffix else '')
    crawler.close()
    page.goto((root / "index.html").as_uri())
    page.evaluate("document.fonts.ready")
    assert page.locator(".visit").count() == len(projects)
    assert page.locator(".painting img").evaluate_all(
        "els=>els.map(i=>i.className)"
    ) == ["sky", "sun", "mountains", "water"]
    assert not page.locator(".dawn").is_visible()
    assert page.evaluate("document.documentElement.lang") == "es-AR"
    assert page.evaluate("Array.from(document.images).every(i=>i.naturalWidth>0)")
    assert page.evaluate('document.fonts.check("16px Instrument")')
    # The original scan has beige paper. Check the actual alpha, not a CSS fade.
    assert page.locator(".art-empadronate").evaluate("""img => {
        const canvas = document.createElement('canvas');
        canvas.width = 200; canvas.height = 160;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(img, 0, 0, 200, 160);
        const data = ctx.getImageData(0, 0, 200, 160).data;
        const alpha = (x,y) => data[(y*200+x)*4+3];
        for (let y=0; y<160; y++) {
            for (let x=0; x<200; x++) {
                if (Math.hypot((x-99.5)/92, (y-90.5)/90)>1 && alpha(x,y)) return false;
            }
        }
        return alpha(90,130)>150;
    }""")
    assert page.locator(".views,#about,#design,[data-mode],.sectionbar").count() == 0
    assert page.locator("footer a,footer button").count() == 0
    assert page.locator(".org").get_attribute("href") == "https://github.com/enclaro"
    widths = [
        320,
        360,
        375,
        390,
        435,
        480,
        620,
        621,
        664,
        770,
        831,
        970,
        1080,
        1370,
        1720,
    ]
    for w in widths:
        page.set_viewport_size(dict(width=w, height=780))
        for code, lang in [("en", "en"), ("es", "es-AR")]:
            page.get_by_role("switch").click()
            page.wait_for_selector(f"html[lang={lang}]")
            assert page.locator("html").get_attribute("lang") == lang
            assert page.locator("h1").inner_text().strip() == (
                "Argentina, en claro" if code == "es" else "Argentina, transparent"
            )
            assert (
                page.locator("footer")
                .inner_text()
                .strip()
                .startswith(
                    "Iniciativa independiente"
                    if code == "es"
                    else "Independent initiative"
                )
            )
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), (
                w,
                lang,
            )
            assert page.evaluate(
                'Array.from(document.querySelectorAll("h1,h2,main p")).every(e=>!e.innerText.trim().endsWith("."))'
            )
            assert page.evaluate(
                'getComputedStyle(document.querySelector(".painting")).maskImage.includes("gradient")'
            )
            assert page.evaluate(
                'Array.from(document.querySelectorAll("header a,header button,.visit")).every(e=>e.getBoundingClientRect().height>=44)'
            )
            assert page.evaluate(
                'document.querySelector(".intro p").getBoundingClientRect().bottom < document.querySelector(".landscape").getBoundingClientRect().top'
            )
            if os.getenv("SCREENSHOTS") and w in [320, 390, 664, 1370]:
                page.screenshot(
                    path=f"{os.environ['SCREENSHOTS']}/hub-{w}-{code}.png",
                    full_page=True,
                )
            assert page.get_by_role("switch").get_attribute("aria-checked") == (
                "true" if code == "en" else "false"
            )
            assert page.locator("nav .org").inner_text().strip() == (
                "Código abierto" if code == "es" else "Open source"
            )
            assert (
                page.locator("nav .org").get_attribute("href")
                == "https://github.com/enclaro"
            )
            for i, p in enumerate(projects):
                assert page.locator(".visit").nth(i).get_attribute("href") == p[
                    "site"
                ] + ("?lang=en" if code == "en" else "")
                assert (
                    page.locator(".visit p").nth(i).inner_text()
                    == p["description" if code == "es" else "description_en"]
                )
    page.get_by_role("switch").press("Space")
    page.wait_for_selector("html[lang=en]")
    page.get_by_role("switch").press("Enter")
    page.wait_for_selector("html[lang=es-AR]")
    assert not requests, requests
    page.emulate_media(reduced_motion="no-preference")
    page.click(".dawn")
    assert page.locator(".raised").count() == 1
    assert page.locator(".dawn").get_attribute("aria-pressed") == "true"
    page.click(".dawn")
    assert page.locator(".raised").count() == 0
    assert not errors, errors
    print(
        f"PASS: {len(widths)} widths, Spanish default and English, direct GitHub link, keyboard switch, landscape, no external requests"
    )
    for p in projects:
        for suffix, expected in [("", ""), ("?lang=en&draft=private", "?lang=en"), ("#en", "?lang=en"), ("?lang=en#es", "")]:
            url = p["site"] + expected
            redirect = browser.new_page()
            redirect.route("https://**", lambda route: route.abort())
            with redirect.expect_request(lambda req: req.url.startswith("https://"), timeout=4000) as request:
                redirect.goto(
                    (root / p["slug"] / "index.html").as_uri() + suffix, wait_until="commit"
                )
            assert request.value.url == url, (suffix, request.value.url, url)
            redirect.close()
        assert p["repository"].startswith("https://github.com/enclaro/")
        assert p["contributing"].startswith(p["repository"] + "/")
        print("PASS: /" + p["slug"] + "/ → " + p["site"] + " (ES/EN)")
    browser.close()

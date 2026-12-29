# /// script
# dependencies = ["playwright"]
# ///
"""Rebuild the approved Andes JPEG after running python3 build.py."""
from pathlib import Path
from shutil import which
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=which('chromium'))
    page = browser.new_page(viewport={'width': 1200, 'height': 630}, reduced_motion='reduce')
    page.goto((root / 'dist/index.html').as_uri() + '#en')
    page.evaluate('document.fonts.ready')
    page.add_style_tag(content='''
        header,.skip,.places,.dawn,footer,.intro p {display:none!important}
        .hero {width:1200px;height:630px;margin:0;position:relative;overflow:hidden}
        .intro {padding-top:54px}
        .intro h1 {font-size:137px;letter-spacing:-.066em}
        .landscape {width:1660px;position:absolute;top:178px;left:-230px}
        .painting {mask-image:linear-gradient(transparent,#000 9% 84%,transparent 100%);mask-composite:add}
    ''')
    page.locator('h1').evaluate('e=>e.textContent="En Claro"')
    page.screenshot(path=root / 'assets/en-claro.jpg', quality=89)
    browser.close()

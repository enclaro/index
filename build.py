"""Generate an offline index, stable project paths and downloadable assets; no JS build tools."""

import argparse, base64, html, json, re, shutil, subprocess, sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "dist"
OUT.mkdir(exist_ok=True)
read = lambda name: (ROOT / name).read_text(encoding="utf-8")
esc = html.escape


def uri(name, kind):
    return (
        "data:"
        + kind
        + ";base64,"
        + base64.b64encode((ROOT / name).read_bytes()).decode()
    )


def icon(name, size=17):
    return f'<svg aria-hidden="true" width="{size}" height="{size}"><use href="#{name}"/></svg>'


def build():
    projects = json.loads(read("projects.json"))
    slugs = set()
    cards = []

    for p in projects:
        slug = p["slug"]
        art = p["art"]
        if slug == "en" or slug in slugs or not re.fullmatch("[a-z0-9-]+", slug):
            raise ValueError(slug)
        slugs.add(slug)
        if not re.fullmatch("[a-z0-9-]+[.]webp", art):
            raise ValueError(art)
        for k in ("site", "repository", "contributing"):
            url = urlparse(p[k])
            if (
                url.scheme != "https"
                or not url.hostname
                or (k != "site" and url.hostname != "github.com")
            ):
                raise ValueError(k)
        if not p["license"]:
            raise ValueError("missing license")
        name, task, description, site, repo, contribution, license = [
            esc(p[k])
            for k in (
                "name",
                "task",
                "description",
                "site",
                "repository",
                "contributing",
                "license",
            )
        ]
        image = uri("assets/" + art, "image/webp")
        desc_en, task_en = esc(p["description_en"]), esc(p["task_en"])
        if any(t.endswith(".") for t in (name, description, desc_en, task, task_en)):
            raise ValueError("No periods on titles or subtitles")
        cards.append(f'''<article id="{slug}"><a class="visit" href="{site}{{{{query}}}}" hreflang="{{{{lang}}}}">
          <img class="ec-cutout art-{slug}" src="{image}" alt="">
          <div><h2>{name} {icon("arrow", 19)}</h2>
          <p><span lang="es-AR">{description}</span><span lang="en">{desc_en}</span></p></div></a></article>''')
        path = OUT / slug
        path.mkdir(exist_ok=True)
        (path / "index.html").write_text(
            f'''<!doctype html><html lang="es-AR"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{name}</title><link rel="canonical" href="{site}"><noscript><meta http-equiv="refresh" content="0;url={site}"></noscript><script>
const target = new URL(document.querySelector("link[rel=canonical]").href);
const english = location.hash === "#en" || (location.hash !== "#es" && new URLSearchParams(location.search).get("lang") === "en");
if (english) target.searchParams.set("lang", "en");
location.replace(target.href);
</script><p><a href="{site}">{task} · {name}</a></p></html>'''
        )
    css = read("vendor/enclaro.css")
    if "En Claro " + json.loads(read("vendor/design.json"))["version"] not in css:
        raise ValueError("Design metadata mismatch")
    rays = (
        "".join(
            f'<path fill="#efa915" d="M-3 -19 0 -{48 if i % 2 == 0 else 37} 3 -19Z" transform="rotate({i * 11.25})"/>'
            for i in range(32)
        )
        + '<circle r="20" fill="#f6bc32"/>'
    )
    # Reuse the sun from the masthead in the browser tab.
    favicon = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-50 -50 100 100">{rays}</svg>'
    fields = dict(
        system=css,
        style=read("src/site.css"),
        cielo=uri("assets/cielo.webp", "image/webp"),
        solprint=uri("assets/sol.webp", "image/webp"),
        montanas=uri("assets/montanas.webp", "image/webp"),
        agua=uri("assets/agua.webp", "image/webp"),
        script=read("src/site.js"),
        counts=read("src/counts.js"),
        favicon="data:image/svg+xml;base64," + base64.b64encode(favicon.encode()).decode(),
        rays=rays,
        sol=icon("sol", 38),
        github=icon("github", 19),
    )
    template = read("src/index.html")
    editions = [
        ("", "es-AR", "es_AR", "En Claro · Argentina, en claro",
         "Herramientas independientes y de código abierto para entender la Argentina y participar.",
         "En Claro sobre un sol dorado que sale entre los Andes y se refleja en el agua."),
        ("en", "en", "en_US", "En Claro · Argentina, transparent",
         "Independent, open-source tools to understand Argentina and participate in public life.",
         "En Claro above a golden sunrise over the Andes reflected in the water."),
    ]
    share = {lang: dict(lang=lang, locale=locale, title=title, description=description,
                        alt=alt, url="https://estadoenclaro.com/" + suffix)
             for suffix, lang, locale, title, description, alt in editions}
    fields["share"] = json.dumps(share, ensure_ascii=False)
    for lang, meta in share.items():
        suffix = "en" if lang == "en" else ""
        fields.update(meta)
        fields["cards"] = "".join(cards).replace("{{query}}", "?lang=en" if suffix else "").replace("{{lang}}", lang)
        page = re.sub(r"{{(\w+)}}", lambda m: fields[m[1]], template)
        path = OUT / suffix
        path.mkdir(exist_ok=True)
        (path / "index.html").write_text(page, encoding="utf-8")
        print(f"{len(projects)} projects · {len(page.encode()):,} bytes · {path}/index.html")
    shutil.copyfile(ROOT / "assets/en-claro.jpg", OUT / "en-claro.jpg")
    shutil.copyfile(ROOT / "assets/en-claro.mp4", OUT / "en-claro.mp4")
    for f in ("projects.json", "LICENSE", "NOTICE.md"):
        shutil.copyfile(ROOT / f, OUT / f)
    (OUT / "favicon.svg").write_text(favicon, encoding="utf-8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument(
        "--design",
        type=Path,
        help="Import a reviewed, clean checkout of the design repo",
    )
    cli.add_argument("--web", action="store_true", help="Serve artwork separately for rich preview HTML limits")
    args = cli.parse_args()
    if args.design:

        def git(*cmd):
            return subprocess.check_output(
                ["git", "-C", str(args.design), *cmd], text=True
            ).strip()

        if git("status", "--porcelain"):
            raise SystemExit("Please commit design changes first")
        version = (args.design / "VERSION").read_text().strip()
        meta = dict(version=version, commit=git("rev-parse", "HEAD"))
        subprocess.run(
            [
                sys.executable,
                str(args.design / "build.py"),
                "--out",
                str(ROOT / "vendor/enclaro.css"),
            ],
            check=True,
        )
        (ROOT / "vendor/design.json").write_text(json.dumps(meta, indent=2) + "\n")
    build()
    if args.web:
        for suffix in ("", "en"):
            target = OUT / suffix / "index.html"
            page = target.read_text(encoding="utf-8")
            for source in (ROOT / "assets").glob("*.webp"):
                encoded = uri("assets/" + source.name, "image/webp")
                if encoded not in page:
                    continue
                shutil.copyfile(source, OUT / source.name)
                page = page.replace(encoded, "/" + source.name)
            assert len(page.encode()) < 1_000_000
            target.write_text(page, encoding="utf-8")

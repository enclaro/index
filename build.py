"""Generate an offline index, stable project paths and downloadable assets; no JS build tools."""

import base64, html, json, re, shutil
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
    repos = []
    links = []
    for p in projects:
        slug = p["slug"]
        art = p["art"]
        if slug in slugs or not re.fullmatch("[a-z0-9-]+", slug):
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
        cards.append(
            f'<article id="{slug}" class="tile"><div class="copy"><h3>{name}</h3><p>{description}</p><a class="ec-link" href="{site}" aria-label="Abrir guía: {task}">Abrir guía {icon("arrow", 15)}</a></div><img class="art-{slug}" src="{image}" alt=""></article>'
        )
        repos.append(
            f'<section class="repo"><h3>{name} <small>Licencia {license}</small></h3><a class="ec-link" href="{repo}" aria-label="GitHub de {name}">{icon("github")} GitHub {icon("arrow", 14)}</a><a class="ec-link" href="{contribution}" aria-label="Cómo colaborar en {name}">Cómo colaborar {icon("arrow", 14)}</a></section>'
        )
        links.append(f'<a href="{site}">{name} ↗</a>')
        path = OUT / slug
        path.mkdir(exist_ok=True)
        (path / "index.html").write_text(
            f'<!doctype html><html lang="es-AR"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{name}</title><link rel="canonical" href="{site}"><meta http-equiv="refresh" content="0;url={site}"><p><a href="{site}">{task} · {name}</a></p></html>'
        )
    font = uri("assets/instrument-sans-latin.woff2", "font/woff2")
    css = (
        read("design/enclaro.css").replace(
            "../assets/instrument-sans-latin.woff2", font
        )
        + "\n/*\n"
        + read("assets/OFL.txt")
        + "\n*/"
    )
    (OUT / "enclaro.css").write_text(css)
    system_uri = uri("dist/enclaro.css", "text/css")
    rays = (
        "".join(
            f'<path fill="#efa915" d="M-3 -19 0 -{48 if i % 2 == 0 else 37} 3 -19Z" transform="rotate({i * 11.25})"/>'
            for i in range(32)
        )
        + '<circle r="20" fill="#f6bc32"/>'
    )
    swatches = "".join(
        f'<span><i style="background:var(--ec-{token})"></i>{name}</span>'
        for token, name in [
            ("ink", "Tinta"),
            ("blue", "Azul"),
            ("gold", "Sol"),
            ("mist", "Bruma"),
            ("paper", "Papel"),
        ]
    )
    network = (
        '<details class="ec ec-network"><summary>Una guía de En Claro</summary><a href="#inicio">Todos los proyectos</a>'
        + "".join(links)
        + "</details>"
    )
    (OUT / "network.html").write_text(network)
    fields = dict(
        network=network,
        system=css,
        style=read("src/site.css").replace(
            "{{andes}}", uri("assets/andes.webp", "image/webp")
        ),
        script=read("src/site.js"),
        cards="".join(cards),
        repos="".join(repos),
        cssfile=system_uri,
        swatches=swatches,
        rays=rays,
        sol=icon("sol", 38),
        github=icon("github", 19),
        arrow=icon("arrow", 14),
        close='<button class="close" aria-label="Cerrar">'
        + icon("close", 22)
        + "</button>",
    )
    page = re.sub(r"{{(\w+)}}", lambda m: fields[m[1]], read("src/index.html"))
    (OUT / "index.html").write_text(page, encoding="utf-8")
    for f in ("projects.json", "LICENSE", "NOTICE.md"):
        shutil.copyfile(ROOT / f, OUT / f)
    print(f"{len(projects)} projects · {len(page.encode()):,} bytes · {OUT}/index.html")


if __name__ == "__main__":
    build()

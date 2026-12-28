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
    repos = []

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
        desc_en, task_en = esc(p["description_en"]), esc(p["task_en"])
        if any(t.endswith(".") for t in (name, description, desc_en, task, task_en)):
            raise ValueError("No periods on titles or subtitles")
        cards.append(f'''<article id="{slug}"><a class="visit" href="{site}" hreflang="es-AR">
          <img class="ec-cutout art-{slug}" src="{image}" alt="">
          <div><h2>{name} {icon("arrow", 19)}</h2>
          <p><span lang="es-AR">{description}</span><span lang="en">{desc_en}</span></p></div></a></article>''')
        repos.append(f'''<section class="repo"><h3>{name}<small>{license}</small></h3>
          <a class="ec-link" href="{repo}" aria-label="GitHub de {name}" data-label="{name} on GitHub">{icon("github")} GitHub {icon("arrow", 14)}</a>
          <a class="ec-link" href="{contribution}"><span lang="es-AR">Cómo colaborar</span><span lang="en">Contribute</span> {icon("arrow", 14)}</a></section>''')
        path = OUT / slug
        path.mkdir(exist_ok=True)
        (path / "index.html").write_text(
            f'<!doctype html><html lang="es-AR"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{name}</title><link rel="canonical" href="{site}"><meta http-equiv="refresh" content="0;url={site}"><p><a href="{site}">{task} · {name}</a></p></html>'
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
    fields = dict(
        system=css,
        style=read("src/site.css"),
        cielo=uri("assets/cielo.webp", "image/webp"),
        solprint=uri("assets/sol.webp", "image/webp"),
        montanas=uri("assets/montanas.webp", "image/webp"),
        agua=uri("assets/agua.webp", "image/webp"),
        script=read("src/site.js"),
        cards="".join(cards),
        repos="".join(repos),
        rays=rays,
        sol=icon("sol", 38),
        github=icon("github", 19),
        close=icon("close", 22),
    )
    page = re.sub(r"{{(\w+)}}", lambda m: fields[m[1]], read("src/index.html"))
    (OUT / "index.html").write_text(page, encoding="utf-8")
    for f in ("projects.json", "LICENSE", "NOTICE.md"):
        shutil.copyfile(ROOT / f, OUT / f)
    print(f"{len(projects)} projects · {len(page.encode()):,} bytes · {OUT}/index.html")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument(
        "--design",
        type=Path,
        help="Import a reviewed, clean checkout of the design repo",
    )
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

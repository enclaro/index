# /// script
# dependencies = ["playwright"]
# ///
"""Render the optional six-second Open Graph video using Chromium and FFmpeg."""

import base64, shutil, subprocess, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

site = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
    a = Path(folder)
    for asset in [
        "en-claro.jpg",
        "sol.webp",
        "agua.webp",
        "montanas.webp",
        "cielo.webp",
    ]:
        shutil.copyfile(site / "assets" / asset, a / asset)
    (a / "blank.html").write_text(
        '<!DOCTYPE html><meta charset="utf-8"><canvas width="1200" height="630"></canvas>'
    )
    browser = pw.chromium.launch(
        executable_path=shutil.which("chromium"),
        args=["--allow-file-access-from-files"],
    )
    page = browser.new_page()
    page.goto((a / "blank.html").as_uri())
    page.add_script_tag(path=site / "scripts/share_motion.js")
    page.evaluate("start")
    out = a / "preview.mp4"
    with subprocess.Popen(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-framerate",
            "24",
            "-f",
            "image2pipe",
            "-vcodec",
            "mjpeg",
            "-i",
            "-",
            "-vf",
            "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-preset",
            "medium",
            "-crf",
            "23",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-movflags",
            "+faststart",
            str(out),
        ],
        stdin=subprocess.PIPE,
    ) as proc:
        for i in range(144):
            proc.stdin.write(
                base64.b64decode(page.evaluate("frame", i / 144).split(",")[1])
            )
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("FFmpeg failed")
    browser.close()
    shutil.copyfile(out, site / "assets/en-claro.mp4")

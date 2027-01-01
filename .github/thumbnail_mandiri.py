"""Thumbnail mandiri.html (1200x630) dari tampilan portal asli: logo, papan judul, status (tanpa jam)."""
import os, pathlib
from io import BytesIO
from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright

PAGE = pathlib.Path(__file__).resolve().parent.parent / "mandiri.html"
OUT = os.environ.get("OUT", "/tmp/mandiri-og.jpg")
BOLEH = ("file:", "data:", "https://fonts.googleapis.com/", "https://fonts.gstatic.com/")

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None)
    pg = b.new_page(viewport={"width": 360, "height": 780}, device_scale_factor=3,
                    timezone_id="Asia/Jakarta", locale="id-ID")
    # selain font diblokir, jadi robot tidak tercatat sebagai pengunjung
    pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(BOLEH) else r.abort())
    pg.goto(PAGE.as_uri(), wait_until="load")
    pg.evaluate("()=>document.fonts.ready")
    pg.wait_for_timeout(2000)
    status = pg.locator("#jdw").bounding_box()
    shot = Image.open(BytesIO(pg.screenshot())).convert("RGB")
    b.close()

# logo sampai papan status memenuhi tinggi bingkai; celah tipis di tepi diisi cerminan latar
bawah = round((status["y"] + status["height"]) * 3) + 12
utama = shot.crop((0, bawah - 630, 1080, bawah))
utama = utama.resize((round(1080 * 630 / utama.height), 630), Image.LANCZOS)
sisi = (1200 - utama.width) // 2
im = Image.new("RGB", (1200, 630))
im.paste(utama, (sisi, 0))
im.paste(ImageOps.mirror(utama.crop((0, 0, sisi, 630))), (0, 0))
kanan = 1200 - sisi - utama.width
im.paste(ImageOps.mirror(utama.crop((utama.width - kanan, 0, utama.width, 630))), (sisi + utama.width, 0))
im.save(OUT, quality=86, optimize=True)
print("OK", OUT, os.path.getsize(OUT))

import base64, calendar, glob, io, os, re
from datetime import datetime, timedelta, timezone
from PIL import Image, ImageDraw, ImageFont

B = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split()
d = datetime.now(timezone(timedelta(hours=7)))  # WIB
akhir = calendar.monthrange(d.year, d.month)[1]
periode = f"23–{akhir} {B[d.month-1]} {d.year}"
nama = f"og-{d:%Y-%m}.jpg"

html = open("mandiri.html", encoding="utf-8").read()
logo64 = re.search(r'class="lgo"[^>]*src="data:image/\w+;base64,([^"]+)"', html).group(1)
logo = Image.open(io.BytesIO(base64.b64decode(logo64))).convert("RGBA")
logo = logo.resize((round(logo.width * 250 / logo.height), 250), Image.LANCZOS)

F = "/usr/share/fonts/truetype/dejavu/"
def teks(g, y, s, font, size, warna):
    f = ImageFont.truetype(F + font, size)
    while g.textlength(s, font=f) > 1040:
        size -= 2
        f = ImageFont.truetype(F + font, size)
    g.text((600, y), s, font=f, fill=warna, anchor="mm")

im = Image.new("RGB", (1200, 630), "#0a2a66")
g = ImageDraw.Draw(im)
g.rounded_rectangle((30, 30, 1170, 600), 36, fill="white")
im.paste(logo, (600 - logo.width // 2, 48), logo)
teks(g, 342, "Tirto Utomo Junrejo 04", "DejaVuSerif-Bold.ttf", 60, "#0a2a66")
teks(g, 408, "Catat meter mandiri", "DejaVuSans.ttf", 34, "#0b1f3a")
g.rounded_rectangle((70, 450, 1130, 570), 22, outline="#15803d", width=5)
teks(g, 486, "Pencatatan mandiri DIBUKA", "DejaVuSans-Bold.ttf", 38, "#15803d")
teks(g, 536, periode, "DejaVuSans-Bold.ttf", 46, "#15803d")

for lama in glob.glob("og-????-??.jpg"):
    os.remove(lama)
im.save(nama, quality=85, optimize=True)

url = "https://guruhwijaya.github.io/Tirto-04/" + nama
desk = f"Pencatatan mandiri dibuka {periode}."
html = re.sub(r"og-\d{4}-\d{2}\.jpg", nama, html)
html = re.sub(r'(property="og:description" content=")[^"]*', lambda m: m[1] + desk, html)
open("mandiri.html", "w", encoding="utf-8").write(html)

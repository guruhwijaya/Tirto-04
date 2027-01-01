"""Perbarui teks pratinjau (og:description) mandiri.html. Gambarnya dibuat thumbnail_mandiri.py."""
import calendar, re
from datetime import datetime, timedelta, timezone

B = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split()
d = datetime.now(timezone(timedelta(hours=7)))  # WIB
periode = f"23–{calendar.monthrange(d.year, d.month)[1]} {B[d.month-1]} {d.year}"
desk = f"Pencatatan mandiri dibuka {periode}." if d.day >= 23 else f"Pencatatan mandiri DITUTUP. Dibuka {periode}."
html = open("mandiri.html", encoding="utf-8").read()
html = re.sub(r'(property="og:description" content=")[^"]*', lambda m: m[1] + desk, html)
open("mandiri.html", "w", encoding="utf-8").write(html)

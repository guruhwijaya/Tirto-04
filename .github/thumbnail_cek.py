"""Buat thumbnail share link halaman Cek Tagihan (cek.html) dengan cuaca LIVE.

Dijalankan tiap 10 menit oleh .github/workflows/thumbnail-cek.yml.
Halaman dibuka di Chrome headless (1200x630), menunggu cuaca asli Junrejo dari
BMKG / Open-Meteo, lalu langit, gunung, air, dan cuaca difoto bersama logo + judul.
Hasil: sebuah JPEG (default /tmp/cek-og.jpg). Kalau cuaca gagal dimuat, TIDAK ada
gambar baru (gambar lama tetap dipakai).
"""
import os, pathlib, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / "cek.html"
OUT = pathlib.Path(os.environ.get("OUT", "/tmp/cek-og.jpg"))

# Susunan khusus thumbnail: latar penuh + info cuaca di atas, logo + judul di tengah
CSS = """
.clk,.lc,.cp,.spr{display:none!important}
.wrap{min-height:630px!important}
.hero{position:absolute!important;left:0;right:0;top:0;height:230px!important;overflow:visible!important}
.hud{padding:26px 38px!important}
.wl b{font-size:88px!important}
.wl span{font-size:30px!important;margin-top:4px!important}
.wl small{font-size:20px!important;margin-top:4px!important}
.wr{font-size:24px!important;gap:10px!important}
.wr span{padding:6px 18px!important}
main{justify-content:center!important;padding:0!important}
.mid{max-width:none!important}
.hd{margin:0!important}
.lgo{width:210px!important;margin:0 auto 6px!important;filter:drop-shadow(0 10px 18px rgba(3,15,50,.45))}
.ttl{font-size:64px!important;white-space:nowrap!important}
.rkt{font-size:46px!important;margin-top:6px!important}
.hd{text-shadow:0 3px 14px rgba(0,0,0,.65)!important}
"""

BOLEH = ("file:", "data:", "https://fonts.googleapis.com/", "https://fonts.gstatic.com/",
         "https://api.open-meteo.com/", "https://api.bmkg.go.id/")


def izinkan(route):
    """Hanya font + API cuaca yang boleh online. Apps Script (data & catatan kunjungan) diblokir,
    jadi robot ini tidak tercatat sebagai pengunjung."""
    route.continue_() if route.request.url.startswith(BOLEH) else route.abort()


def potret(handler=izinkan):
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None)
        page = browser.new_page(viewport={"width": 1200, "height": 630}, reduced_motion="reduce",
                                timezone_id="Asia/Jakarta")
        page.route("**/*", handler)
        page.goto(PAGE.as_uri(), wait_until="load")
        try:  # tunggu cuaca asli (bukan nilai bawaan)
            page.wait_for_function("WX.ok===true&&!!WX.src", timeout=25000)
        except Exception:
            browser.close()
            print("::warning::Cuaca live gagal dimuat, thumbnail tidak diperbarui")
            return False
        page.add_style_tag(content=CSS)
        page.evaluate("""async()=>{
          const t=document.querySelector('.ttl');
          await document.fonts.load('64px '+getComputedStyle(t).fontFamily.split(',')[0],t.textContent);
          await document.fonts.ready;
          const r=document.createRange();r.selectNodeContents(t);let f=64;
          while(r.getBoundingClientRect().width>600&&f>30)t.style.setProperty('font-size',(--f)+'px','important');
          dispatchEvent(new Event('resize'))}""")
        page.wait_for_timeout(900)  # medan gunung dibangun ulang setelah resize
        # langit/awan/hujan biasanya berubah pelan-pelan: percepat sampai sesuai cuaca sekarang
        page.evaluate("()=>{for(let i=0;i<220;i++)Scene.step();for(let i=0;i<24;i++)Scene.draw(3+i*.05)}")
        page.wait_for_timeout(200)
        info = page.evaluate("()=>document.querySelector('#wc').textContent+' | '+document.querySelector('#wp').textContent")
        page.screenshot(path=str(OUT), type="jpeg", quality=84)
        browser.close()
    print("OK:", info, "->", OUT, OUT.stat().st_size, "byte")
    return True


if __name__ == "__main__":
    sys.exit(0 if potret() else 0)

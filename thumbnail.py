"""Buat og-image.jpg (thumbnail share link) dari tampilan asli index.html.

Latar, logo, judul, warna, dan font diambil langsung dari portal.
Skrip ini hanya menambah efek cahaya + air, lalu menulis meta Open Graph.
"""
import hashlib, html, os, pathlib, re
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
IMAGE = ROOT / "og-image.jpg"
DESKRIPSI = "Portal pencatatan meteran air"
BASE = os.environ.get("SITE_URL", "").rstrip("/") + "/"

# Angka acak dibuat tetap supaya gambar tidak berubah kalau portal tidak berubah
SEED = """(()=>{let s=4;Math.random=()=>(s=(s*16807)%2147483647)/2147483647})()"""

# Susunan khusus thumbnail: hanya kartu berisi logo + judul
CSS = """
#ck,.lw .rk,.lw .lc:first-child>:not(.lgo):not(.ttl){display:none!important}
#app,#toast{display:none!important}
#login{padding:0!important;overflow:hidden!important;flex-direction:row!important}
.lw{max-width:670px!important}
.lw .lc:first-child{padding:24px 30px 22px!important;border-radius:36px!important;
 box-shadow:0 0 70px 14px rgba(255,255,255,.45),0 30px 70px rgba(3,15,50,.55),0 0 0 9px rgba(255,255,255,.2)!important}
.lw .lg{width:345px!important;max-height:345px;margin:0 auto 8px!important;
 filter:drop-shadow(0 12px 18px rgba(3,15,50,.35))}
.lw .ttl{font-size:60px!important;white-space:nowrap;margin:0!important;line-height:1.35!important}
.lw{transform:translateY(-14px)}
#bg3{filter:blur(2.5px) saturate(1.2);transform:scale(1.02)}
.fx{position:absolute;inset:0;pointer-events:none}
"""

EFEK = r"""()=>{
const W=1200,H=630,box=document.querySelector('#login');
let s=9;const R=()=>(s=(s*16807)%2147483647)/2147483647;
const layer=z=>{const c=document.createElement('canvas');c.width=W;c.height=H;c.className='fx';
 c.style.zIndex=z;box.appendChild(c);return c.getContext('2d')};
const back=layer(0),front=layer(2);

// Sinar cahaya dari atas
back.globalCompositeOperation='screen';
for(let i=0;i<22;i++){const a=i/22*Math.PI*2+R()*.15,w=.025+R()*.055;
 const g=back.createRadialGradient(600,190,40,600,190,820);
 g.addColorStop(0,'rgba(255,248,215,.55)');g.addColorStop(1,'rgba(160,230,255,0)');
 back.fillStyle=g;back.beginPath();back.moveTo(600,190);back.arc(600,190,900,a-w,a+w);back.fill()}
let g=back.createRadialGradient(600,170,0,600,170,520);
g.addColorStop(0,'rgba(255,250,225,.85)');g.addColorStop(1,'rgba(255,230,160,0)');
back.fillStyle=g;back.fillRect(0,0,W,H);

// Pantulan cahaya di permukaan air (caustic)
back.lineCap='round';
for(let i=0;i<170;i++){const y=230+R()*390,x=R()*W,l=14+R()*60*(y/H);
 back.strokeStyle=`rgba(190,245,255,${.15+R()*.4})`;back.lineWidth=1+R()*2.5;
 back.beginPath();back.moveTo(x,y);back.quadraticCurveTo(x+l/2,y-4-R()*6,x+l,y);back.stroke()}

// Gelombang air di depan
[[590,13,'rgba(80,200,255,.50)',.4],[604,11,'rgba(20,130,225,.65)',2.3],[619,8,'rgba(4,60,140,.85)',4.1]]
.forEach(([base,amp,col,p])=>{const Y=x=>base+Math.sin(x/105+p)*amp+Math.sin(x/47+p*2)*amp*.3;
 front.beginPath();front.moveTo(0,H);for(let x=0;x<=W;x+=6)front.lineTo(x,Y(x));front.lineTo(W,H);
 front.fillStyle=col;front.fill();
 front.beginPath();for(let x=0;x<=W;x+=6)front.lineTo(x,Y(x));
 front.strokeStyle='rgba(235,253,255,.85)';front.lineWidth=2.5;front.stroke()});

// Tetes air mengilap
function drop(x,y,r,a){front.save();front.translate(x,y);front.rotate(a);
 const g=front.createRadialGradient(-r*.3,-r*.2,r*.1,0,0,r*1.5);
 g.addColorStop(0,'rgba(255,255,255,.98)');g.addColorStop(.45,'rgba(130,220,255,.88)');g.addColorStop(1,'rgba(10,100,200,.8)');
 front.fillStyle=g;front.beginPath();front.moveTo(0,-r*2);
 front.bezierCurveTo(r*.5,-r*1.1,r,-r*.6,r,0);front.arc(0,0,r,0,Math.PI);
 front.bezierCurveTo(-r,-r*.6,-r*.5,-r*1.1,0,-r*2);front.fill();
 front.fillStyle='#fff';front.beginPath();front.ellipse(-r*.38,-r*.1,r*.2,r*.34,.5,0,7);front.fill();front.restore()}

// Cipratan air kiri dan kanan: pancuran melengkung
[[150,1],[1050,-1]].forEach(([cx,dir])=>{
 for(let i=0;i<9;i++){const t=(i-4)/4+(R()-.5)*.18,h=75+(1-Math.abs(t))*150*(.7+R()*.4),ex=cx+t*165,ey=600-h*(.35+Math.abs(t)*.25);
  const mx=cx+t*85,my=600-h*1.45,w=9+R()*7;
  const g=front.createLinearGradient(0,600,0,600-h);
  g.addColorStop(0,'rgba(220,250,255,.95)');g.addColorStop(1,'rgba(130,215,255,.45)');
  front.fillStyle=g;front.beginPath();front.moveTo(cx+t*30-w,615);
  front.quadraticCurveTo(mx-w*.35,my,ex,ey);front.quadraticCurveTo(mx+w*.35,my+w*1.6,cx+t*30+w,615);front.fill();
  drop(ex+t*9,ey+14,4+R()*5,-t*.5);drop(mx+(R()-.5)*30,600-h-R()*35,2+R()*4,t)}
 let g=front.createRadialGradient(cx,600,0,cx,600,150);
 g.addColorStop(0,'rgba(255,255,255,.9)');g.addColorStop(1,'rgba(200,245,255,0)');
 front.fillStyle=g;front.beginPath();front.ellipse(cx,600,150,42,0,0,7);front.fill();
 for(let i=0;i<14;i++)drop(cx+(R()-.5)*300,330+R()*230,1.5+R()*3.5,(R()-.5))});
[[95,150,20],[205,255,12],[1105,130,23],[985,250,11],[1140,330,9],[60,330,8]].forEach(d=>drop(...d,0));

// Kilau
function star(x,y,r){const g=front.createRadialGradient(x,y,0,x,y,r);
 g.addColorStop(0,'rgba(255,255,255,.95)');g.addColorStop(.3,'rgba(255,240,190,.35)');g.addColorStop(1,'rgba(255,240,190,0)');
 front.fillStyle=g;front.beginPath();front.arc(x,y,r,0,7);front.fill();
 front.fillStyle='#fff';front.beginPath();front.moveTo(x,y-r*1.8);
 [[r*1.8,0],[0,r*1.8],[-r*1.8,0],[0,-r*1.8]].forEach(([a,b])=>front.quadraticCurveTo(x,y,x+a,y+b));front.fill()}
[[262,92,17],[938,72,21],[915,430,11],[285,455,13],[60,70,9],[1160,505,12],[600,590,10]].forEach(p=>star(...p));

// Judul selalu muat, juga saat preview dipotong kotak
const t=document.querySelector('.lw .ttl');let f=60;
const r=document.createRange();r.selectNodeContents(t);
while(r.getBoundingClientRect().width>590&&f>28)t.style.setProperty('font-size',(--f)+'px','important');
}"""


def izinkan(route):
    """Hanya font Google yang boleh online; API/database portal diblokir."""
    url = route.request.url
    ok = url.startswith(("file:", "data:", "https://fonts.googleapis.com/", "https://fonts.gstatic.com/"))
    route.continue_() if ok else route.abort()


def potret():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None)
        page = browser.new_page(viewport={"width": 1200, "height": 630}, reduced_motion="reduce")
        page.add_init_script(SEED)
        page.route("**/*", izinkan)
        page.goto(INDEX.as_uri(), wait_until="load")
        page.add_style_tag(content=CSS)
        judul = page.inner_text("#login .ttl").strip()
        page.evaluate("""async()=>{const t=document.querySelector('#login .ttl');
          await document.fonts.load('60px '+getComputedStyle(t).fontFamily.split(',')[0],t.textContent);
          await document.fonts.ready;await document.querySelector('.lw .lg').decode();
          dispatchEvent(new Event('resize'))}""")
        page.wait_for_timeout(500)
        page.evaluate(EFEK)
        page.screenshot(path=str(IMAGE), type="jpeg", quality=82)
        browser.close()
    return judul


def tulis_meta(judul):
    versi = hashlib.sha256(IMAGE.read_bytes()).hexdigest()[:10]
    isi = INDEX.read_text(encoding="utf-8")
    j, d = html.escape(judul), html.escape(DESKRIPSI)
    img = f"{BASE}og-image.jpg?v={versi}"
    tags = [("property", "og:type", "website"), ("property", "og:url", BASE),
            ("property", "og:title", j), ("property", "og:description", d),
            ("property", "og:image", img), ("property", "og:image:type", "image/jpeg"),
            ("property", "og:image:width", "1200"), ("property", "og:image:height", "630"),
            ("name", "twitter:card", "summary_large_image"), ("name", "twitter:image", img)]
    blok = "<!--og:start-->" + "".join(f'<meta {a}="{k}" content="{v}">' for a, k, v in tags) + "<!--og:end-->"
    pola = re.compile(r"<!--og:start-->.*?<!--og:end-->", re.S)
    if pola.search(isi):
        baru = pola.sub(lambda m: blok, isi, count=1)
    else:  # taruh paling atas <head> agar terbaca WhatsApp
        baru, n = re.subn(r'<meta charset="?utf-8"?\s*/?>', lambda m: m.group(0) + "\n" + blok, isi, count=1, flags=re.I)
        if not n:
            raise SystemExit('Tag <meta charset="utf-8"> tidak ditemukan di index.html')
    INDEX.write_text(baru, encoding="utf-8", newline="")


if __name__ == "__main__":
    if BASE == "/":
        raise SystemExit("SITE_URL belum diisi")
    tulis_meta(potret())

# Sade proje sayfası kabukları: python projeler/_uret.py  (site-1 klasöründen)
# İçerik artık data/site.json (ya da canlı modda Supabase) üzerinden assets/proje-sayfa.js ile çizilir.
# Bu betik yalnızca paylaşım önizlemesi (OG) için klasörlü kabuk sayfa yazar:
#   projeler/<slug>/index.html   (ozel=false ve sayfa alanı dolu projeler)
#   projeler/proje.html          (panelde yeni eklenen, henüz klasörü olmayan projeler: ?p=<slug>)
import os, json, html
base = os.path.dirname(os.path.abspath(__file__))
db = json.load(open(os.path.join(base, '..', 'data', 'site.json'), encoding='utf-8'))
SITE = "https://suhedadgrr.github.io/atlas-yapi-ornek-site/"
FONTS = '''<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,400;9..144,500&family=Inter+Tight:wght@400;500;600;700&display=swap" rel="stylesheet">'''
ICON = '''<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%231d2a24'/%3E%3Cpath d='M18 46 32 16l14 30M24 36h16' stroke='%23c9a46a' stroke-width='5' fill='none' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E">'''

def shell(title, desc, url, og, b, slug_attr):
    e = html.escape
    return f'''<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="noindex,nofollow">
<meta property="og:type" content="website">
<meta property="og:locale" content="tr_TR">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1d2a24">
{ICON}
{FONTS}
<link rel="stylesheet" href="{b}assets/atlas.css">
<link rel="stylesheet" href="{b}assets/proje.css">
</head>
<body data-base="{b}" data-page="proje" data-solid="auto">
<div id="atlas-header"></div>
<main id="proje"{slug_attr}><noscript><p style="padding:120px 24px">Bu sayfa JavaScript ile çalışır.</p></noscript></main>
<div id="atlas-footer"></div>
<script src="{b}assets/veri.js"></script>
<script src="{b}assets/atlas.js"></script>
<script src="{b}assets/proje-sayfa.js"></script>
</body>
</html>
'''

for p in db['projeler']:
    if p.get('ozel') or not p.get('sayfa'): continue
    slug = p['slug']
    og = f"{SITE}og/{slug}.jpg" if os.path.exists(os.path.join(base, '..', 'og', slug + '.jpg')) else f"{SITE}og/home.jpg"
    os.makedirs(os.path.join(base, slug), exist_ok=True)
    with open(os.path.join(base, slug, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(shell(f"{p['ad']} · Atlas Yapı", p.get('kisa', ''), f"{SITE}projeler/{slug}/", og, '../../', f' data-slug="{slug}"'))
    print('ok', slug)
with open(os.path.join(base, 'proje.html'), 'w', encoding='utf-8') as f:
    f.write(shell('Proje · Atlas Yapı', "Atlas Yapı'nın Kocaeli'deki konut projeleri.", f"{SITE}projeler/proje.html", f"{SITE}og/home.jpg", '../', ''))
print('ok proje.html')

# Sade proje sayfalarını üretir: python projeler/_uret.py  (site-1 klasöründen)
# Çıktı: projeler/<slug>/index.html. Görseller: img/<slug>/*.webp
import os, html

P = {
 "sahil-park": dict(
  name="Sahil Park Evleri", loc="İzmit · Kocaeli", status="Teslim edildi · 2020", soon=False,
  desc="Atlas Yapı'nın İzmit'te 2020'de teslim ettiği, ortak parkın çevresinde altı bloktan oluşan 212 konutluk proje.",
  lead="Altı blok, ortasında bir park. 212 aile beş yıldır aynı bahçede çocuk büyütüyor.",
  facts=[("Konum","İzmit, Kocaeli"),("Blok","6 blok · 8 kat"),("Konut","212"),("Daire tipleri","1+1 · 2+1 · 3+1"),("Teslim","Eylül 2020")],
  about_h="Bloklar kenarda,<br>park ortada.",
  about_p="Sahil Park'ta araçları yerin altına aldık; zemin kat tamamen yayalara ve çocuklara kaldı. 14.500 m² arsanın yarısından fazlası yeşil alan.",
  about_li=["Kapalı otopark, daire başına 1 araç","8.000 m² ortak bahçe ve yürüyüş halkası","Çocuk oyun alanı ve spor sahası","Deprem yönetmeliğine göre zemin etüdü ve radye temel"],
  gal=[("dis","hero","Dış cephe","Ortak parka bakan bloklar",True),("dis","aerial","Dış cephe","Altı blok ve park, kuşbakışı",False),
       ("ic","salon","İç mekân","3+1 salon",False),("ic","mutfak","İç mekân","Açık mutfak",False),("sosyal","park","Sosyal alan","Yürüyüş halkası ve oyun alanı",False)],
  types=[("1+1","62 m² brüt",36,"Teslim edildi"),("2+1","98 m² brüt",112,"Teslim edildi"),("3+1","132 m² brüt",64,"Teslim edildi")],
  dist=[("İzmit merkez","10 dk"),("D-100 bağlantısı","4 dk"),("Sahil yürüyüş yolu","6 dk"),("Okullar ve sağlık ocağı","yürüme mesafesi")],
  cta_h="Sahil Park'tan<br>satılık daire mi arıyorsunuz?",
  cta_p="Proje teslim edildi. Ev sahiplerinin satışa çıkardığı daireleri ve benzer yeni projelerimizi danışmanımız sizinle paylaşsın.",
  btn="Bilgi isteyin"),
 "korfez-konaklari": dict(
  name="Körfez Konakları", loc="Gölcük · Kocaeli", status="Teslim edildi · 2023", soon=False,
  desc="Atlas Yapı'nın Gölcük'te 2023'te teslim ettiği, körfeze bakan iki bloklu 126 konutluk proje.",
  lead="Körfeze bakan iki blok, 126 daire. Her salonda deniz, her katta geniş balkon.",
  facts=[("Konum","Gölcük, Kocaeli"),("Blok","2 blok · 9 kat"),("Konut","126"),("Daire tipleri","2+1 · 3+1 · 4+1 dubleks"),("Teslim","Mart 2023")],
  about_h="Her daire<br>denize döndü.",
  about_p="Blokları arsaya çapraz yerleştirdik; böylece arka cephedeki daireler de körfezi görüyor. Cam korkuluklu balkonlar salonun devamı gibi.",
  about_li=["Açık yüzme havuzu ve güneşlenme terası","Fitness salonu ve çocuk kulübü","Sahil yürüyüş yoluna 300 m","Isı yalıtımı ve yerden ısıtma tüm dairelerde"],
  gal=[("dis","hero","Dış cephe","Körfeze bakan cephe",True),("dis","aksam","Dış cephe","Akşam ışığında bloklar",False),
       ("ic","salon","İç mekân","Deniz manzaralı salon",False),("ic","yatak","İç mekân","Ebeveyn yatak odası",False),("sosyal","havuz","Sosyal alan","Açık havuz ve teras",False)],
  types=[("2+1","105 m² brüt",54,"Teslim edildi"),("3+1","145 m² brüt",54,"Teslim edildi"),("4+1","210 m² dubleks",18,"Teslim edildi")],
  dist=[("Gölcük sahil","4 dk"),("Kuzey Marmara Otoyolu","12 dk"),("İzmit merkez","25 dk"),("Market ve okullar","yürüme mesafesi")],
  cta_h="Körfez Konakları<br>gibi bir ev mi?",
  cta_p="Proje teslim edildi. Bölgedeki ikinci el fırsatları ve yeni projelerimizin ön satış bilgisini danışmanımız sizinle paylaşsın.",
  btn="Bilgi isteyin"),
 "kartepe-vadi": dict(
  name="Kartepe Vadi", loc="Kartepe · Kocaeli", status="Yakında · Ön talep açık", soon=True,
  desc="Atlas Yapı'nın Kartepe'de ormanın içinde planladığı yaklaşık 60 villalık yeni proje. Lansman Bahar 2027, ön talep listesi açık.",
  lead="Çam ormanının içinde yaklaşık 60 bahçeli villa. Lansmandan önce listeye girenler daireyi ilk seçer.",
  facts=[("Konum","Kartepe, Kocaeli"),("Yapı","~60 villa · 2 kat"),("Konut","~60"),("Daire tipleri","3+1 · 4+1 villa"),("Lansman","Bahar 2027")],
  about_h="Ağaçları<br>kesmeden planladık.",
  about_p="Vaziyet planını arsadaki ağaç haritasına göre çizdik; villalar ormanın boşluklarına yerleşiyor. Her villanın kendi bahçesi, ortak bir kulüp evi var.",
  about_li=["Her villaya özel bahçe ve 2 araçlık otopark","Kulüp evi: kapalı havuz, sauna, kafe","3 km orman yürüyüş parkuru","Isı pompası ve çatı güneş paneli (planlanan)"],
  gal=[("dis","hero","Dış cephe","Orman içindeki villalar",True),("dis","aerial","Dış cephe","Vadi ve villalar, kuşbakışı",False),
       ("ic","salon","İç mekân","Şömineli salon",False),("sosyal","kulup","Sosyal alan","Kulüp evi kapalı havuz",True)],
  types=[("3+1","180 m² villa",36,"Ön talep"),("4+1","240 m² villa",24,"Ön talep")],
  dist=[("Kartepe kayak merkezi","15 dk"),("Maşukiye","8 dk"),("İzmit merkez","25 dk"),("TEM otoyolu","10 dk")],
  cta_h="Lansmandan önce<br>listeye girin.",
  cta_p="Ön talep listesindekiler fiyat listesini ve vaziyet planını herkesten önce alır, villasını ilk seçer. Bağlayıcı değildir.",
  btn="Listeye katılın"),
}
ORDER = ["sahil-park","korfez-konaklari","kartepe-vadi"]
LT = ("ladin-tepe", "Ladin Tepe Evleri", "Satışta · Başiskele", "../../ai/lt-ai-facade-b.webp")

def page(slug, d):
    e = html.escape
    im = lambda k: f"../../img/{slug}/{k}.webp"
    facts = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a,b in d["facts"])
    lis = "".join(f"<li>{e(x)}</li>" for x in d["about_li"])
    gal = "".join(
        f'<figure class="reveal{" wide" if w else ""}" data-g="{g}"><img src="{im(k)}" alt="{e(d["name"])}: {e(c)}" loading="lazy">'
        f'<figcaption><b>{t}</b>{e(c)}</figcaption></figure>' for g,k,t,c,w in d["gal"])
    has = {g for g,*_ in d["gal"]}
    tabs = '<button class="on" data-g="all">Tümü</button>' + "".join(
        f'<button data-g="{g}">{t}</button>' for g,t in [("dis","Dış cephe"),("ic","İç mekân"),("sosyal","Sosyal alan")] if g in has)
    types = "".join(
        f'<div class="type reveal"><h3>{t}</h3><div class="m2">{m}</div><ul><li><span>Konut sayısı</span><b>{"~" if d["soon"] else ""}{n}</b></li>'
        f'<li><span>Toplamdaki payı</span><b>%{round(n*100/sum(x[2] for x in d["types"]))}</b></li></ul><span class="tag">{s}</span></div>' for t,m,n,s in d["types"])
    dist = "".join(f"<li><span>{a}</span><b>{b}</b></li>" for a,b in d["dist"])
    others = []
    for s in ["ladin-tepe"] + ORDER:
        if s == slug: continue
        if s == "ladin-tepe":
            others.append(f'<a class="oc" href="../ladin-tepe/index.html"><img src="{LT[3]}" alt="" loading="lazy"><em>{LT[2]}</em><strong>{LT[1]}</strong></a>')
        else:
            o = P[s]
            others.append(f'<a class="oc" href="../{s}/index.html"><img src="../../img/{s}/hero.webp" alt="" loading="lazy"><em>{o["status"].split(" · ")[0]} · {o["loc"].split(" · ")[0]}</em><strong>{o["name"]}</strong></a>')
    others = "".join(others[:3])
    town = d["loc"].split(" · ")[0]
    note = "Görseller temsilidir; proje henüz inşa edilmedi, sayılar ön tasarım aşamasındadır." if d["soon"] else "Görseller temsilidir."
    return f'''<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{d["name"]} · Atlas Yapı</title>
<meta name="description" content="{e(d["desc"])}">
<meta name="robots" content="noindex,nofollow">
<meta property="og:type" content="website">
<meta property="og:locale" content="tr_TR">
<meta property="og:title" content="{e(d["name"])} · Atlas Yapı">
<meta property="og:description" content="{e(d["desc"])}">
<meta property="og:url" content="https://suhedadgrr.github.io/atlas-yapi-ornek-site/projeler/{slug}/">
<meta property="og:image" content="https://suhedadgrr.github.io/atlas-yapi-ornek-site/og/{slug}.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1d2a24">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%231d2a24'/%3E%3Cpath d='M18 46 32 16l14 30M24 36h16' stroke='%23c9a46a' stroke-width='5' fill='none' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,400;9..144,500&family=Inter+Tight:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../assets/atlas.css">
<link rel="stylesheet" href="../../assets/proje.css">
</head>
<body data-base="../../" data-page="proje" data-solid="auto">
<div id="atlas-header"></div>

<section class="phero">
  <img src="{im("hero")}" alt="{e(d["name"])}: {e(d["gal"][0][3])}" fetchpriority="high">
  <div class="wrap">
    <div class="crumbs"><a href="../../index.html">Atlas Yapı</a><span>/</span><a href="../../index.html#projeler">Projeler</a><span>/</span><span>{d["name"]}</span></div>
    <span class="status{" soon" if d["soon"] else ""}"><i></i>{d["status"]}</span>
    <h1>{d["name"]}</h1>
    <p class="lead">{d["lead"]}</p>
    <div class="acts"><a class="btn brass" href="#iletisim">{d["btn"]} <span class="ar">→</span></a><a class="btn ghost" href="#galeri">Görselleri inceleyin</a></div>
  </div>
  <span class="temsili">Görseller temsilidir</span>
</section>

<section class="facts"><div class="wrap"><dl>{facts}</dl></div></section>

<section class="blk"><div class="wrap about">
  <div class="reveal">
    <div class="eyebrow rule">Proje · {town}</div>
    <h2 class="h-sec">{d["about_h"]}</h2>
    <p class="lead" style="margin-top:18px">{d["about_p"]}</p>
    <ul>{lis}</ul>
  </div>
  <figure class="reveal"><img src="{im(d["gal"][1][1])}" alt="{e(d["name"])}: {e(d["gal"][1][3])}" loading="lazy"><span class="cap">Görseller temsilidir</span></figure>
</div></section>

<section class="blk" id="galeri" style="background:var(--cream)"><div class="wrap">
  <div class="sec-head"><div><div class="eyebrow rule">Galeri</div><h2 class="h-sec">Dışarıdan, içeriden.</h2></div><div class="gtabs" id="gtabs">{tabs}</div></div>
  <div class="ggrid" id="ggrid">{gal}</div>
  <p class="note">{note}</p>
</div></section>

<section class="blk"><div class="wrap">
  <div class="sec-head"><div><div class="eyebrow rule">Daire tipleri</div><h2 class="h-sec">{"Planlanan villa tipleri" if d["soon"] else "Projedeki daireler"}</h2></div><p>{"Metrekareler ön tasarım aşamasındadır; kesin planlar lansmanda paylaşılır." if d["soon"] else "Tüm daireler teslim edildi. Benzer planlar yeni projelerimizde de var."}</p></div>
  <div class="types">{types}</div>
</div></section>

<section class="blk" style="padding-top:0"><div class="wrap loc2">
  <div class="map reveal"><svg viewBox="0 0 400 300" aria-label="{e(town)} konum şeması" role="img">
    <rect width="400" height="300" fill="#e9e4d8"/>
    <path d="M0 210 C90 190 150 230 240 205 S360 180 400 196 V300 H0Z" fill="#c9d6d3"/>
    <path d="M20 60 L380 130" stroke="#fff" stroke-width="9" stroke-linecap="round"/><path d="M20 60 L380 130" stroke="#d7cfbd" stroke-width="1"/>
    <path d="M120 0 C140 80 180 120 200 300" stroke="#fff" stroke-width="5" fill="none"/>
    <g fill="#d3cdbd"><rect x="40" y="110" width="40" height="26" rx="3"/><rect x="260" y="40" width="50" height="30" rx="3"/><rect x="290" y="150" width="34" height="22" rx="3"/><rect x="60" y="20" width="30" height="20" rx="3"/></g>
    <circle cx="205" cy="128" r="34" fill="#a9824a" fill-opacity=".18"/><circle cx="205" cy="128" r="9" fill="#a9824a" stroke="#fff" stroke-width="3"/>
    <text x="205" y="182" text-anchor="middle" font-family="Fraunces,serif" font-size="17" fill="#1d2a23">{e(d["name"])}</text>
    <text x="205" y="200" text-anchor="middle" font-family="Inter Tight,sans-serif" font-size="9.5" letter-spacing="2" fill="#666b64">ŞEMATİK · ÖLÇEKSİZ</text>
  </svg></div>
  <div class="reveal">
    <div class="eyebrow rule">Konum</div>
    <h2 class="h-sec">{town}</h2>
    <ul class="dist">{dist}</ul>
    <p class="note">Süreler araçla, trafiksiz saatlerde yaklaşık değerlerdir.</p>
  </div>
</div></section>

<section class="blk" id="iletisim" style="padding-top:0"><div class="wrap">
  <div class="cta-band reveal">
    <div><div class="eyebrow light">{d["name"]}</div><h2 class="h-sec">{d["cta_h"]}</h2><p>{d["cta_p"]}</p>
      <p style="font-size:15px;line-height:1.9;margin-top:18px"><b>Telefon</b> · 0 (262) 000 00 00<br><b>WhatsApp</b> · 0 (5xx) 000 00 00</p></div>
    <div>
      <form class="mini" id="mini">
        <input name="ad" placeholder="Adınız soyadınız" required autocomplete="name">
        <input name="tel" placeholder="Telefon" required type="tel" autocomplete="tel">
        <label class="k"><input type="checkbox" required> Kişisel verilerimin iletişim amacıyla işlenmesine ilişkin aydınlatma metnini okudum.</label>
        <button class="btn brass" type="submit">{d["btn"]} <span class="ar">→</span></button>
      </form>
      <div id="miniOk" hidden><b style="font:400 26px var(--serif)">Teşekkürler.</b><p>Satış danışmanımız aynı gün içinde sizi arayacak.</p></div>
    </div>
  </div>
</div></section>

<section class="blk" style="padding-top:0"><div class="wrap">
  <div class="sec-head"><div><div class="eyebrow rule">Diğer projeler</div><h2 class="h-sec">Atlas Yapı'dan</h2></div><a class="btn ghost" href="../../index.html#projeler">Tüm projeler <span class="ar">→</span></a></div>
  <div class="others">{others}</div>
</div></section>

<div class="lb" id="lb" hidden role="dialog" aria-modal="true" aria-label="Görsel"><button class="x" id="lbX" aria-label="Kapat">×</button><button class="nv p" id="lbP" aria-label="Önceki">‹</button><img id="lbI" alt=""><p id="lbC"></p><button class="nv n" id="lbN" aria-label="Sonraki">›</button></div>

<div id="atlas-footer"></div>
<script src="../../assets/atlas.js"></script>
<script>
const figs=[...document.querySelectorAll('#ggrid figure')];
document.querySelectorAll('#gtabs button').forEach(b=>b.onclick=()=>{{
  document.querySelectorAll('#gtabs button').forEach(x=>x.classList.toggle('on',x===b));
  figs.forEach(f=>f.classList.toggle('hide', b.dataset.g!=='all' && f.dataset.g!==b.dataset.g));
}});
const lb=document.getElementById('lb'),lbI=document.getElementById('lbI'),lbC=document.getElementById('lbC');let cur=0;
const vis=()=>figs.filter(f=>!f.classList.contains('hide'));
function show(i){{const v=vis();cur=(i+v.length)%v.length;const f=v[cur];lbI.src=f.querySelector('img').src;lbI.alt=f.querySelector('img').alt;lbC.textContent=f.querySelector('figcaption').textContent.replace(/^(Dış cephe|İç mekân|Sosyal alan)/,'$1 · ')+' · Görseller temsilidir';}}
figs.forEach(f=>f.onclick=()=>{{show(vis().indexOf(f));lb.hidden=false;document.body.style.overflow='hidden';}});
const close=()=>{{lb.hidden=true;document.body.style.overflow='';}};
document.getElementById('lbX').onclick=close;lb.onclick=e=>{{if(e.target===lb)close();}};
document.getElementById('lbP').onclick=()=>show(cur-1);document.getElementById('lbN').onclick=()=>show(cur+1);
addEventListener('keydown',e=>{{if(lb.hidden)return;if(e.key==='Escape')close();if(e.key==='ArrowLeft')show(cur-1);if(e.key==='ArrowRight')show(cur+1);}});
document.getElementById('mini').addEventListener('submit',e=>{{e.preventDefault();e.target.hidden=true;document.getElementById('miniOk').hidden=false;}});
</script>
</body>
</html>
'''

base = os.path.dirname(os.path.abspath(__file__))
for s in ORDER:
    os.makedirs(os.path.join(base, s), exist_ok=True)
    with open(os.path.join(base, s, "index.html"), "w", encoding="utf-8") as f:
        f.write(page(s, P[s]))
    print("ok", s)

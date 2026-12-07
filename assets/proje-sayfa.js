/* Atlas Yapı · sade proje sayfası şablonu
   <main id="proje" data-slug="sahil-park"> ya da projeler/proje.html?p=<slug>
   Bütün içerik veri katmanından (assets/veri.js) çizilir; panelde eklenen proje bu şablonla yayınlanır. */
(async function(){
  const V = AtlasVeri, e = V.esc, root = document.getElementById('proje');
  const slug = root.dataset.slug || new URLSearchParams(location.search).get('p');
  let ps;
  try{ ps = await V.siteVerisi(); }catch(err){ ps = []; }
  const d = ps.find(p => p.slug === slug);
  if(!d){
    root.innerHTML = `<section class="blk" style="padding-top:calc(var(--navh) + 80px)"><div class="wrap"><div class="eyebrow rule">Projeler</div>
      <h1 class="h-sec">Bu proje şu an yayında değil.</h1><p class="lead">Bağlantı eski olabilir ya da proje yayından kaldırılmış olabilir.</p>
      <a class="btn brass" href="${V.base()}index.html#projeler">Tüm projeler <span class="ar">→</span></a></div></section>`;
    document.getElementById('nav')?.classList.add('solid');
    return;
  }
  const soon = d.durum === 'yakinda', town = (d.konum || '').split(' · ')[0];
  document.title = d.ad + ' · Atlas Yapı';
  document.querySelector('meta[name="description"]')?.setAttribute('content', d.kisa || '');

  const G = d.gorseller, kap = V.kapak(d), ikinci = G.find(g => g !== kap) || kap;
  const KAT = { dis: 'Dış cephe', ic: 'İç mekân', sosyal: 'Sosyal alan' };
  const img = (g, cls) => g ? `<img src="${e(g.url)}" alt="${e(d.ad)}: ${e(g.aciklama)}" ${cls || 'loading="lazy"'}>` : '';
  const facts = (d.bilgiler || []).map(([a, b]) => `<div><dt>${e(a)}</dt><dd>${e(b)}</dd></div>`).join('');
  const lis = (d.one_cikanlar || []).map(x => `<li>${e(x)}</li>`).join('');
  const gal = G.map(g => `<figure class="reveal${g.genis ? ' wide' : ''}" data-g="${e(g.kat)}">${img(g)}<figcaption><b>${KAT[g.kat] || ''}</b>${e(g.aciklama)}</figcaption></figure>`).join('');
  const has = new Set(G.map(g => g.kat));
  const tabs = '<button class="on" data-g="all">Tümü</button>' + Object.entries(KAT).filter(([k]) => has.has(k)).map(([k, t]) => `<button data-g="${k}">${t}</button>`).join('');
  const top = (d.tipler || []).reduce((s, t) => s + (+t.adet || 0), 0) || 1;
  const types = (d.tipler || []).map(t => `<div class="type reveal"><h3>${e(t.ad)}</h3><div class="m2">${e(t.m2)}</div><ul>
    <li><span>Konut sayısı</span><b>${soon ? '~' : ''}${e(t.adet)}</b></li><li><span>Toplamdaki payı</span><b>%${Math.round((+t.adet || 0) * 100 / top)}</b></li></ul><span class="tag">${e(t.durum)}</span></div>`).join('');
  const dist = (d.mesafeler || []).map(([a, b]) => `<li><span>${e(a)}</span><b>${e(b)}</b></li>`).join('');

  /* Stok: panelde daire girildiyse */
  const DS = { 'Müsait': 'ok', 'Opsiyonlu': 'opt', 'Satıldı': 'sold' };
  const units = d.daireler.slice().sort((a, b) => (a.blok || '').localeCompare(b.blok || '') || a.kat - b.kat || a.no.localeCompare(b.no, 'tr', { numeric: true }));
  const stokHTML = units.length ? `
<section class="blk" id="daireler"><div class="wrap">
  <div class="sec-head"><div><div class="eyebrow rule">Daireler</div><h2 class="h-sec">Müsait daireler</h2></div>
    <p><b>${V.musait(d)}</b> müsait · ${units.filter(u => u.durum === 'Opsiyonlu').length} opsiyonlu · ${units.filter(u => u.durum === 'Satıldı').length} satıldı</p></div>
  <div class="stok-f" id="stokF"><button class="on" data-f="all">Tümü</button>${[...new Set(units.map(u => u.tip))].map(t => `<button data-f="${e(t)}">${e(t)}</button>`).join('')}
    <label><input type="checkbox" id="stokM"> Yalnızca müsait</label></div>
  <div class="stok"><table><thead><tr><th>Daire</th><th>Kat</th><th>Tip</th><th>Net / brüt</th><th>Cephe</th><th>Durum</th><th>Fiyat</th><th></th></tr></thead><tbody>
  ${units.map(u => `<tr data-t="${e(u.tip)}" data-s="${e(u.durum)}"><td class="no">${e(u.no)}</td><td>${e(u.kat)}. kat</td><td>${e(u.tip)}</td><td>${e(u.net)} / ${e(u.brut)} m²</td><td>${e(u.cephe)}</td>
    <td><span class="st ${DS[u.durum] || ''}">${e(u.durum)}</span></td><td class="pr">${u.durum === 'Satıldı' ? '—' : V.tl(u.fiyat)}</td>
    <td>${u.durum === 'Satıldı' ? '' : `<a class="sor" href="#iletisim" data-no="${e(u.no)}">Sor →</a>`}</td></tr>`).join('')}
  </tbody></table></div>
  <p class="note">Fiyatlar peşin satış fiyatıdır; güncel fiyat ve ödeme planı için satış ofisimizle görüşün.</p>
</div></section>` : '';

  /* Şantiye günlüğü */
  const gl = d.gunluk, son = gl[gl.length - 1];
  const ay = t => { try{ return new Date(t + 'T12:00:00').toLocaleDateString('tr-TR', { day: 'numeric', month: 'long', year: 'numeric' }); }catch(x){ return t; } };
  const gunlukHTML = gl.length ? `
<section class="blk" id="santiye" style="background:var(--cream)"><div class="wrap">
  <div class="sec-head"><div><div class="eyebrow rule">Şantiye günlüğü</div><h2 class="h-sec">${e(son.baslik)}</h2></div><p>Son güncelleme ${ay(son.tarih)}</p></div>
  <div class="sg-bar reveal"><div><span>Genel ilerleme</span><b>%${e(son.yuzde)}</b></div><div class="bar"><i style="width:${Math.min(100, +son.yuzde || 0)}%"></i></div></div>
  <ol class="sg">${gl.slice().reverse().map(g => `<li class="reveal">${g.url ? `<img src="${e(g.url)}" alt="${e(d.ad)} şantiye, ${e(ay(g.tarih))}" loading="lazy">` : ''}
    <div><time>${ay(g.tarih)} · %${e(g.yuzde)}</time><b>${e(g.baslik)}</b>${g.metin ? `<p>${e(g.metin)}</p>` : ''}</div></li>`).join('')}</ol>
</div></section>` : '';

  const others = ps.filter(p => p.slug !== d.slug).slice(0, 3).map(o => { const k = V.kapak(o);
    return `<a class="oc" href="${V.link(o)}">${k ? `<img src="${e(k.url)}" alt="" loading="lazy">` : ''}<em>${e((o.durum_metni || '').split(' · ')[0])} · ${e(town === (o.konum || '').split(' · ')[0] ? town : (o.konum || '').split(' · ')[0])}</em><strong>${e(o.ad)}</strong></a>`; }).join('');
  const note = soon ? 'Görseller temsilidir; proje henüz inşa edilmedi, sayılar ön tasarım aşamasındadır.' : 'Görseller temsilidir.';

  root.innerHTML = `
<section class="phero">
  ${kap ? img(kap, 'fetchpriority="high"') : ''}
  <div class="wrap">
    <div class="crumbs"><a href="${V.base()}index.html">Atlas Yapı</a><span>/</span><a href="${V.base()}index.html#projeler">Projeler</a><span>/</span><span>${e(d.ad)}</span></div>
    <span class="status${soon ? ' soon' : ''}"><i></i>${e(d.durum_metni || V.DURUM[d.durum])}</span>
    <h1>${e(d.ad)}</h1>
    <p class="lead">${e(d.giris)}</p>
    <div class="acts"><a class="btn brass" href="#iletisim">${e(d.buton || 'Bilgi isteyin')} <span class="ar">→</span></a>${units.length ? '<a class="btn ghost" href="#daireler">Daireleri görün</a>' : G.length ? '<a class="btn ghost" href="#galeri">Görselleri inceleyin</a>' : ''}</div>
  </div>
  ${G.length ? '<span class="temsili">Görseller temsilidir</span>' : ''}
</section>
${facts ? `<section class="facts"><div class="wrap"><dl>${facts}</dl></div></section>` : ''}
<section class="blk"><div class="wrap about">
  <div class="reveal">
    <div class="eyebrow rule">Proje · ${e(town)}</div>
    <h2 class="h-sec">${V.br(d.hakkinda_baslik || d.ad)}</h2>
    <p class="lead" style="margin-top:18px">${e(d.hakkinda_metin || d.kisa)}</p>
    ${lis ? `<ul>${lis}</ul>` : ''}
  </div>
  ${ikinci ? `<figure class="reveal">${img(ikinci)}<span class="cap">Görseller temsilidir</span></figure>` : ''}
</div></section>
${G.length ? `<section class="blk" id="galeri" style="background:var(--cream)"><div class="wrap">
  <div class="sec-head"><div><div class="eyebrow rule">Galeri</div><h2 class="h-sec">Dışarıdan, içeriden.</h2></div><div class="gtabs" id="gtabs">${tabs}</div></div>
  <div class="ggrid" id="ggrid">${gal}</div>
  <p class="note">${note}</p>
</div></section>` : ''}
${stokHTML}
${gunlukHTML}
${types ? `<section class="blk"><div class="wrap">
  <div class="sec-head"><div><div class="eyebrow rule">Daire tipleri</div><h2 class="h-sec">${soon ? 'Planlanan daire tipleri' : 'Projedeki daireler'}</h2></div><p>${soon ? 'Metrekareler ön tasarım aşamasındadır; kesin planlar lansmanda paylaşılır.' : d.durum === 'teslim' ? 'Tüm daireler teslim edildi. Benzer planlar yeni projelerimizde de var.' : 'Metrekareler ruhsat projesinden alınmıştır.'}</p></div>
  <div class="types">${types}</div>
</div></section>` : ''}
${dist ? `<section class="blk" style="padding-top:0"><div class="wrap loc2">
  <div class="map reveal"><svg viewBox="0 0 400 300" aria-label="${e(town)} konum şeması" role="img">
    <rect width="400" height="300" fill="#e9e4d8"/><path d="M0 210 C90 190 150 230 240 205 S360 180 400 196 V300 H0Z" fill="#c9d6d3"/>
    <path d="M20 60 L380 130" stroke="#fff" stroke-width="9" stroke-linecap="round"/><path d="M20 60 L380 130" stroke="#d7cfbd" stroke-width="1"/>
    <path d="M120 0 C140 80 180 120 200 300" stroke="#fff" stroke-width="5" fill="none"/>
    <g fill="#d3cdbd"><rect x="40" y="110" width="40" height="26" rx="3"/><rect x="260" y="40" width="50" height="30" rx="3"/><rect x="290" y="150" width="34" height="22" rx="3"/><rect x="60" y="20" width="30" height="20" rx="3"/></g>
    <circle cx="205" cy="128" r="34" fill="#a9824a" fill-opacity=".18"/><circle cx="205" cy="128" r="9" fill="#a9824a" stroke="#fff" stroke-width="3"/>
    <text x="205" y="182" text-anchor="middle" font-family="Fraunces,serif" font-size="17" fill="#1d2a23">${e(d.ad)}</text>
    <text x="205" y="200" text-anchor="middle" font-family="Inter Tight,sans-serif" font-size="9.5" letter-spacing="2" fill="#666b64">ŞEMATİK · ÖLÇEKSİZ</text></svg></div>
  <div class="reveal"><div class="eyebrow rule">Konum</div><h2 class="h-sec">${e(town)}</h2><ul class="dist">${dist}</ul>
    <p class="note">Süreler araçla, trafiksiz saatlerde yaklaşık değerlerdir.</p></div>
</div></section>` : ''}
<section class="blk" id="iletisim" style="padding-top:0"><div class="wrap">
  <div class="cta-band reveal">
    <div><div class="eyebrow light">${e(d.ad)}</div><h2 class="h-sec">${V.br(d.cta_baslik || 'Bilgi almak ister misiniz?')}</h2><p>${e(d.cta_metin || 'Satış danışmanımız sizi arasın.')}</p>
      <p style="font-size:15px;line-height:1.9;margin-top:18px"><b>Telefon</b> · 0 (262) 000 00 00<br><b>WhatsApp</b> · 0 (5xx) 000 00 00</p></div>
    <div>
      <form class="mini" id="mini">
        <input name="ad" placeholder="Adınız soyadınız" required autocomplete="name">
        <input name="tel" placeholder="Telefon" required type="tel" autocomplete="tel">
        ${units.length ? `<input name="daire" id="miniDaire" placeholder="İlgilendiğiniz daire (isteğe bağlı)">` : ''}
        <label class="k"><input type="checkbox" required> Kişisel verilerimin iletişim amacıyla işlenmesine ilişkin aydınlatma metnini okudum.</label>
        <button class="btn brass" type="submit">${e(d.buton || 'Bilgi isteyin')} <span class="ar">→</span></button>
      </form>
      <div id="miniOk" hidden><b style="font:400 26px var(--serif)">Teşekkürler.</b><p>Satış danışmanımız aynı gün içinde sizi arayacak.</p></div>
    </div>
  </div>
</div></section>
${others ? `<section class="blk" style="padding-top:0"><div class="wrap">
  <div class="sec-head"><div><div class="eyebrow rule">Diğer projeler</div><h2 class="h-sec">Atlas Yapı'dan</h2></div><a class="btn ghost" href="${V.base()}index.html#projeler">Tüm projeler <span class="ar">→</span></a></div>
  <div class="others">${others}</div></div></section>` : ''}
<div class="lb" id="lb" hidden role="dialog" aria-modal="true" aria-label="Görsel"><button class="x" id="lbX" aria-label="Kapat">×</button><button class="nv p" id="lbP" aria-label="Önceki">‹</button><img id="lbI" alt=""><p id="lbC"></p><button class="nv n" id="lbN" aria-label="Sonraki">›</button></div>`;
  if(!kap) document.getElementById('nav')?.classList.add('solid');
  window.atlasReveal && atlasReveal(root);

  /* galeri + büyütme */
  const figs = [...root.querySelectorAll('#ggrid figure')];
  root.querySelectorAll('#gtabs button').forEach(b => b.onclick = () => {
    root.querySelectorAll('#gtabs button').forEach(x => x.classList.toggle('on', x === b));
    figs.forEach(f => f.classList.toggle('hide', b.dataset.g !== 'all' && f.dataset.g !== b.dataset.g));
  });
  const lb = document.getElementById('lb'), lbI = document.getElementById('lbI'), lbC = document.getElementById('lbC'); let cur = 0;
  const vis = () => figs.filter(f => !f.classList.contains('hide'));
  function show(i){ const v = vis(); cur = (i + v.length) % v.length; const f = v[cur]; lbI.src = f.querySelector('img').src; lbI.alt = f.querySelector('img').alt;
    lbC.textContent = f.querySelector('figcaption').textContent.replace(/^(Dış cephe|İç mekân|Sosyal alan)/, '$1 · ') + ' · Görseller temsilidir'; }
  figs.forEach(f => f.onclick = () => { show(vis().indexOf(f)); lb.hidden = false; document.body.style.overflow = 'hidden'; });
  const close = () => { lb.hidden = true; document.body.style.overflow = ''; };
  document.getElementById('lbX').onclick = close; lb.onclick = ev => { if(ev.target === lb) close(); };
  document.getElementById('lbP').onclick = () => show(cur - 1); document.getElementById('lbN').onclick = () => show(cur + 1);
  addEventListener('keydown', ev => { if(lb.hidden) return; if(ev.key === 'Escape') close(); if(ev.key === 'ArrowLeft') show(cur - 1); if(ev.key === 'ArrowRight') show(cur + 1); });

  /* stok filtresi + "Sor" */
  const sf = document.getElementById('stokF');
  if(sf){
    let ft = 'all'; const rows = [...root.querySelectorAll('.stok tbody tr')], m = document.getElementById('stokM');
    const ap = () => rows.forEach(r => r.hidden = (ft !== 'all' && r.dataset.t !== ft) || (m.checked && r.dataset.s !== 'Müsait'));
    sf.querySelectorAll('button').forEach(b => b.onclick = () => { ft = b.dataset.f; sf.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); ap(); });
    m.onchange = ap;
    root.querySelectorAll('.sor').forEach(a => a.addEventListener('click', () => { const i = document.getElementById('miniDaire'); if(i) i.value = a.dataset.no; track('daire_goruntule', { daire: a.dataset.no, proje: d.slug }); }));
  }
  /* form → talep kaydı */
  document.getElementById('mini').addEventListener('submit', ev => {
    ev.preventDefault(); const f = Object.fromEntries(new FormData(ev.target));
    V.talepEkle({ ad: f.ad, tel: f.tel, proje: d.slug, proje_ad: d.ad, daire: f.daire || '', kanal: 'form', mesaj: '' });
    track('lead', { kanal: 'form', proje: d.slug, daire: f.daire || '' });
    ev.target.hidden = true; document.getElementById('miniOk').hidden = false;
  });
})();

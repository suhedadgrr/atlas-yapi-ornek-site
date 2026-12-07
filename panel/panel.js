/* Atlas Yapı · yönetim paneli (vitrin + satış). Veri: panel/arka-uc.js (Depo). */
(function(){
const V = AtlasVeri, e = V.esc;
const $ = (s, r) => (r || document).querySelector(s), $$ = (s, r) => [...(r || document).querySelectorAll(s)];
const DD = ['Müsait', 'Opsiyonlu', 'Satıldı'], TD = ['Yeni', 'Arandı', 'Randevu', 'Satış', 'Olumsuz'];
const KAT = { dis: 'Dış cephe', ic: 'İç mekân', sosyal: 'Sosyal alan' };
const NITELIK = ['Mesken', 'İşyeri', 'Dükkân', 'Villa'];
/* Roller modül modül: yaz = ekle/düzenle/sil · durum = yalnızca durum değiştir · oku = görür · yok = görmez */
const MODULLER = [['ozet', 'Özet'], ['projeler', 'Projeler ve görseller'], ['stok', 'Daireler / stok'], ['fiyat', 'Fiyat'], ['gunluk', 'Şantiye günlüğü'], ['musteriler', 'Müşteriler / talepler'], ['denetim', 'Denetim kaydı'], ['cop', 'Çöp kutusu'], ['ayarlar', 'Ayarlar ve kullanıcılar']];
const ROLLER = {
  yonetici: { ad: 'Yönetici', y: { ozet: 'oku', projeler: 'yaz', stok: 'yaz', fiyat: 'yaz', gunluk: 'yaz', musteriler: 'yaz', denetim: 'oku', cop: 'yaz', ayarlar: 'yaz' } },
  satis: { ad: 'Satış danışmanı', y: { ozet: 'oku', projeler: 'yok', stok: 'durum', fiyat: 'oku', gunluk: 'yok', musteriler: 'yaz', denetim: 'yok', cop: 'yok', ayarlar: 'yok' } }
};
let db, ben;
const yetki = m => (ROLLER[ben.rol] || ROLLER.satis).y[m] || 'yok';
const gor = m => yetki(m) !== 'yok', yazar = m => yetki(m) === 'yaz';
const canlilar = a => (a || []).filter(x => !x.silindi);
const proje = s => db.projeler.find(p => p.slug === s);
const bugun = () => { const d = new Date(); return new Date(d - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10); };
const tarihS = t => { if(!t) return ''; const d = new Date(t.length === 10 ? t + 'T12:00:00' : t); return d.toLocaleDateString('tr-TR', { day: '2-digit', month: '2-digit', year: 'numeric' }); };
const zamanS = t => { const d = new Date(t); return d.toLocaleDateString('tr-TR', { day: '2-digit', month: 'short' }) + ' ' + d.toLocaleTimeString('tr-TR', { hour: '2-digit', minute: '2-digit' }); };
const ICON = {
  ozet: '<path d="M3 13h8V3H3zM13 21h8V11h-8zM3 21h8v-6H3zM13 3v6h8V3z"/>',
  projeler: '<path d="M3 21h18M5 21V8l7-5 7 5v13M9 21v-6h6v6"/>',
  stok: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M3 15h18M9 3v18"/>',
  musteriler: '<circle cx="9" cy="8" r="4"/><path d="M2 21c1-4 4-6 7-6s6 2 7 6M17 11a3 3 0 1 0 0-6M22 20c-.5-2.5-2-4-4-4.6"/>',
  denetim: '<path d="M12 8v5l3 2"/><circle cx="12" cy="12" r="9"/>',
  cop: '<path d="M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14"/>',
  ayarlar: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
  menu: '<path d="M4 6h16M4 12h16M4 18h16"/>'
};
const svg = k => `<svg viewBox="0 0 24 24">${ICON[k]}</svg>`;
const MARK = `<svg class="mark" viewBox="0 0 40 40" aria-hidden="true"><rect x=".75" y=".75" width="38.5" height="38.5" rx="9" fill="none" stroke="currentColor" stroke-opacity=".45" stroke-width="1.5"/><path d="M9 31 L20 8 L31 31" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linejoin="round"/><path d="M13.6 22.5h12.8M11.4 27h17.2" stroke="#d4b27a" stroke-width="2.2"/></svg>`;

/* ---------- bildirim, modal, kayıt ---------- */
let bT;
function bildir(m, geri){
  $('#bildirim')?.remove(); clearTimeout(bT);
  const b = document.createElement('div'); b.className = 'bildirim'; b.id = 'bildirim'; b.setAttribute('role', 'status');
  b.innerHTML = `<span>${e(m)}</span>${geri ? '<button>Geri al</button>' : ''}`;
  if(geri) b.querySelector('button').onclick = () => { b.remove(); geri(); };
  document.body.appendChild(b); bT = setTimeout(() => b.remove(), geri ? 6000 : 2600);
}
function modal(html, bagla){
  kapatModal();
  const o = document.createElement('div'); o.className = 'ort'; o.id = 'ort';
  o.innerHTML = `<div class="mod" role="dialog" aria-modal="true">${html}</div>`;
  o.addEventListener('mousedown', ev => { if(ev.target === o) kapatModal(); });
  document.body.appendChild(o); bagla && bagla(o.firstChild);
  o.querySelector('input,select,textarea')?.focus();
}
function kapatModal(){ $('#ort')?.remove(); }
addEventListener('keydown', ev => { if(ev.key === 'Escape') kapatModal(); });
function onayla(soru, ok, dugme){
  modal(`<h3>${e(soru)}</h3><div class="yapiskan"><button class="b" data-x>Vazgeç</button><button class="b p" data-ok>${e(dugme || 'Evet')}</button></div>`, m => {
    m.querySelector('[data-x]').onclick = kapatModal; m.querySelector('[data-ok]').onclick = () => { kapatModal(); ok(); };
  });
}
async function kaydet(tur, n, slug, islem, sessiz){
  try{
    await Depo.kaydet(tur, n, slug);
    if(islem){ const k = { id: V.uid('a'), zaman: new Date().toISOString(), kullanici: ben.ad, rol: ben.rol, islem }; db.denetim.unshift(k); await Depo.kaydet('denetim', k); }
    if(!sessiz) bildir('Kaydedildi · sitede güncel');
    sayaclar();
  }catch(err){ bildir('Kaydedilemedi: ' + err.message); }
}
function indir(ad, icerik, tip){ const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([icerik], { type: tip })); a.download = ad; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000); }
function csvYap(basliklar, satirlar){ const q = v => { v = v == null ? '' : String(v); return /[",;\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; };
  return '﻿' + [basliklar].concat(satirlar).map(r => r.map(q).join(',')).join('\r\n'); }
function csvOku(t){
  const rows = []; let r = [], c = '', q = false; t = t.replace(/^﻿/, '');
  for(let i = 0; i < t.length; i++){ const ch = t[i];
    if(q){ if(ch === '"' && t[i + 1] === '"'){ c += '"'; i++; } else if(ch === '"') q = false; else c += ch; }
    else if(ch === '"') q = true; else if(ch === ',' || ch === ';'){ r.push(c); c = ''; } else if(ch === '\n'){ r.push(c); rows.push(r); r = []; c = ''; } else if(ch !== '\r') c += ch; }
  if(c || r.length){ r.push(c); rows.push(r); }
  const h = rows.shift().map(s => s.trim().toLowerCase());
  return rows.filter(x => x.length > 1).map(x => Object.fromEntries(h.map((k, i) => [k, (x[i] || '').trim()])));
}
const sayi = v => parseInt(String(v || '').replace(/\D/g, ''), 10) || 0;
const slugYap = s => s.toLocaleLowerCase('tr').replace(/[çğıöşüâî]/g, c => ({ ç: 'c', ğ: 'g', ı: 'i', ö: 'o', ş: 's', ü: 'u', â: 'a', î: 'i' }[c])).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'proje';
function gorselleriCoz(root){ $$('[data-bg]', root).forEach(el => V.coz(el.dataset.bg).then(u => { if(u) el.style.backgroundImage = `url("${u}")`; })); }

/* ---------- giriş ---------- */
async function basla(){
  try{ ben = await Depo.oturum(); }catch(err){ ben = null; }
  if(!ben) return girisEkrani();
  try{ db = await Depo.yukle(); }catch(err){ $('#giris').innerHTML = `<div class="giris"><div class="giris-k"><h1>Veri okunamadı</h1><p>${e(err.message)}</p></div></div>`; return; }
  ['talepler', 'denetim', 'kullanicilar'].forEach(k => db[k] = db[k] || []);
  $('#giris').innerHTML = ''; $('#app').hidden = false; iskelet(); addEventListener('hashchange', ciz); ciz();
}
function girisEkrani(){
  $('#app').hidden = true;
  const demo = Depo.mod === 'demo';
  $('#giris').innerHTML = `<div class="giris"><div class="giris-k">
    <div class="br">${MARK}<div><b style="letter-spacing:.14em">ATLAS</b><br><small style="color:var(--brass);letter-spacing:.14em;font-size:10.5px">YAPI · YÖNETİM PANELİ</small></div></div>
    <h1>Hoş geldiniz</h1>
    ${demo ? `<p>Hangi rolle girmek istersiniz?</p>
      <button class="rol" data-u="u1"><span class="av">AY</span><span><b>Ayşe Yılmaz · Yönetici</b><span>Projeler, görseller, stok, fiyat, şantiye, müşteriler</span></span></button>
      <button class="rol" data-u="u2"><span class="av">MK</span><span><b>Mert Kaya · Satış danışmanı</b><span>Stok durumu ve müşteriler</span></span></button>
      <div class="demo-not"><b>Demo modu.</b> Veriler yalnızca bu tarayıcıda saklanır; aynı tarayıcıda siteyi açınca değişiklikleri hemen görürsünüz. Canlıda giriş e-posta ve şifreyle yapılır.</div>`
    : `<p>Firma hesabınızla giriş yapın.</p><form class="form" id="gf"><label class="f">E-posta<input class="i" name="e" type="email" required autocomplete="username"></label>
      <label class="f">Şifre<input class="i" name="s" type="password" required autocomplete="current-password"></label><button class="b p" style="justify-content:center">Giriş yap</button><p id="gh" style="color:var(--bad);margin:0"></p></form>`}
  </div></div>`;
  $$('.rol').forEach(b => b.onclick = async () => { ben = await Depo.demoGiris(b.dataset.u); basla(); });
  const f = $('#gf'); if(f) f.onsubmit = async ev => { ev.preventDefault(); try{ ben = await Depo.giris(f.e.value, f.s.value); basla(); }catch(err){ $('#gh').textContent = 'Giriş yapılamadı: ' + err.message; } };
}
async function cikis(){ await Depo.cikis(); location.hash = ''; location.reload(); }

/* ---------- iskelet ---------- */
const MENU = [['ozet', 'Özet', 'ozet'], ['projeler', 'Projeler', 'projeler'], ['stok', 'Daireler', 'stok'], ['musteriler', 'Müşteriler', 'musteriler'], ['denetim', 'Denetim kaydı', 'denetim'], ['cop', 'Çöp kutusu', 'cop'], ['ayarlar', 'Ayarlar', 'ayarlar']];
function iskelet(){
  const bas = ben.ad.split(' ').map(x => x[0]).join('').slice(0, 2);
  const items = MENU.filter(([m]) => gor(m));
  $('#yan').innerHTML = `<a class="br" href="#ozet">${MARK}<span><b>ATLAS</b><small>YÖNETİM PANELİ</small></span></a>
    <div class="mod-rozet">${Depo.mod === 'demo' ? 'Demo modu · veriler bu tarayıcıda' : 'Canlı · Supabase'}</div>
    <nav>${items.map(([m, t, i], k) => (m === 'denetim' ? '<div class="ara"></div>' : '') + `<a href="#${m}" data-m="${m}">${svg(i)}<span>${t}</span>${m === 'musteriler' ? '<span class="say" data-say></span>' : ''}</a>`).join('')}
      <div class="ara"></div><a href="${V.base()}index.html" target="_blank" rel="noopener">${svg('projeler')}<span>Siteyi aç ↗</span></a></nav>
    <div class="ben"><span class="av">${e(bas)}</span><span><b>${e(ben.ad)}</b><span>${e(ROLLER[ben.rol]?.ad || ben.rol)}</span></span><button id="cikis">Çıkış</button></div>`;
  $('#ust').innerHTML = `${MARK}<b>ATLAS</b><span class="kim">${e(ben.ad)} · ${e(ROLLER[ben.rol]?.ad || '')}</span>`;
  const alt = items.filter(([m]) => ['ozet', 'projeler', 'stok', 'musteriler'].includes(m));
  $('#alt').innerHTML = alt.map(([m, t, i]) => `<a href="#${m}" data-m="${m}">${svg(i)}<span>${t}</span>${m === 'musteriler' ? '<span class="say" data-say></span>' : ''}</a>`).join('') + `<button id="altMenu">${svg('menu')}<span>Menü</span></button>`;
  $('#cikis').onclick = cikis;
  $('#altMenu').onclick = () => {
    const s = document.createElement('div'); s.className = 'menu-sayfa';
    s.innerHTML = `<div>${items.filter(([m]) => !alt.some(a => a[0] === m)).map(([m, t]) => `<a href="#${m}">${t}</a>`).join('')}<a href="${V.base()}index.html" target="_blank" rel="noopener">Siteyi aç ↗</a><button data-c>Çıkış yap</button></div>`;
    s.onclick = ev => { if(ev.target === s || ev.target.closest('a')) s.remove(); if(ev.target.closest('[data-c]')) cikis(); };
    document.body.appendChild(s);
  };
  sayaclar();
}
function sayaclar(){ const n = db.talepler.filter(t => t.durum === 'Yeni').length; $$('[data-say]').forEach(s => { s.textContent = n; s.hidden = !n; }); }

/* ---------- yönlendirme ---------- */
function ciz(){
  const [r, a, b] = (location.hash.slice(1) || 'ozet').split('/').map(decodeURIComponent);
  const m = r === 'proje' || r === 'yeni-proje' ? 'projeler' : r;
  $$('[data-m]').forEach(x => x.classList.toggle('on', x.dataset.m === m));
  const s = $('#sayfa'); scrollTo(0, 0);
  if(!gor(m) && m !== 'ozet'){ s.innerHTML = `<div class="bos">Bu bölüme erişiminiz yok.</div>`; return; }
  ({ ozet: ozetS, projeler: projelerS, proje: () => projeS(a, b || 'bilgi'), 'yeni-proje': () => bilgiFormu(null), stok: () => stokS(a), musteriler: musterilerS, denetim: denetimS, cop: copS, ayarlar: ayarlarS }[r] || ozetS)();
}
const git = h => { if(location.hash === '#' + h) ciz(); else location.hash = h; };

/* ================= ÖZET ================= */
function ozetS(){
  const ps = canlilar(db.projeler), ds = ps.flatMap(p => canlilar(p.daireler));
  const say = d => ds.filter(x => x.durum === d).length, top = ds.length || 1;
  const stokD = ds.filter(x => x.durum === 'Müsait').reduce((s, x) => s + (+x.fiyat || 0), 0);
  const yeni = db.talepler.filter(t => t.durum === 'Yeni').length;
  const hafta = db.talepler.filter(t => Date.now() - new Date(t.zaman) < 7 * 864e5).length;
  const satilik = ps.filter(p => canlilar(p.daireler).length);
  $('#sayfa').innerHTML = `
  <div class="bas"><div><h1>${(h => h < 12 ? 'Günaydın' : h < 18 ? 'İyi günler' : 'İyi akşamlar')(new Date().getHours())}, ${e(ben.ad.split(' ')[0])}</h1><div class="alt-b">${new Date().toLocaleDateString('tr-TR', { weekday: 'long', day: 'numeric', month: 'long' })} · ${ps.length} proje</div></div>
    <div class="arac">${yazar('projeler') ? '<a class="b p" href="#yeni-proje">+ Yeni proje</a>' : ''}<a class="b" href="#stok">Daire durumu değiştir</a></div></div>
  <div class="ozet">
    <div class="oz"><span>Toplam daire</span><b>${ds.length}</b><small>satıştaki projelerde</small></div>
    <div class="oz ok"><span>Müsait</span><b>${say('Müsait')}</b><small>%${Math.round(say('Müsait') * 100 / top)}</small></div>
    <div class="oz opt"><span>Opsiyonlu</span><b>${say('Opsiyonlu')}</b><small>kapora bekleyen</small></div>
    <div class="oz sold"><span>Satıldı</span><b>${say('Satıldı')}</b><small>satış oranı %${Math.round(say('Satıldı') * 100 / top)}</small></div>
    <div class="oz"><span>Müsait stok değeri</span><b style="font-size:23px">${V.tl(stokD)}</b><small>peşin liste fiyatı</small></div>
    <div class="oz new"><span>Yeni müşteri talebi</span><b>${yeni}</b><small>son 7 günde ${hafta} talep</small></div>
  </div>
  <div class="iki">
    <div class="kart"><h2>Projeler ${gor('projeler') ? '<a href="#projeler">Tümü →</a>' : ''}</h2>
      ${ps.map(p => { const d = canlilar(p.daireler), n = d.length || 1, s = d.filter(x => x.durum === 'Satıldı').length, o = d.filter(x => x.durum === 'Opsiyonlu').length, il = canlilar(p.gunluk).sort((a, b) => a.tarih.localeCompare(b.tarih)).pop();
        return `<div class="prow"><div><b>${e(p.ad)}</b><small>${e(p.konum)} · <span class="cip c-${p.yayinda ? p.durum : 'taslak'}">${p.yayinda ? V.DURUM[p.durum] : 'Taslak'}</span></small></div>
          <div class="cubuk-k">${d.length ? `<div class="cubuk" title="Satıldı ${s}, opsiyonlu ${o}"><i class="s" style="width:${s * 100 / n}%"></i><i class="o" style="width:${o * 100 / n}%"></i></div><small class="muted">${d.length - s - o} müsait · ${o} ops. · ${s} satıldı</small>` : `<small style="color:var(--muted)">Stok girilmedi</small>`}</div>
          <div style="text-align:right">${il ? `<b>%${il.yuzde}</b><small>inşaat</small>` : `<small style="color:var(--muted)">${e(p.teslim || '')}</small>`}</div></div>`; }).join('')}
    </div>
    <div style="display:grid;gap:16px;align-content:start">
      <div class="kart"><h2>Son talepler <a href="#musteriler">Tümü →</a></h2><ul class="liste">${db.talepler.slice(0, 5).map(t => `<li><span class="cip c-${e(t.durum)}">${e(t.durum)}</span><span><b>${e(t.ad || 'WhatsApp tıklaması')}</b> · ${e(proje(t.proje)?.ad || t.proje_ad || '')}${t.daire ? ' · ' + e(t.daire) : ''}</span><time>${zamanS(t.zaman)}</time></li>`).join('') || '<li>Henüz talep yok.</li>'}</ul></div>
      ${gor('denetim') ? `<div class="kart"><h2>Son işlemler <a href="#denetim">Tümü →</a></h2><ul class="liste">${db.denetim.slice(0, 5).map(a => `<li><span>${e(a.islem)}<br><small class="muted" style="color:var(--muted)">${e(a.kullanici)}</small></span><time>${zamanS(a.zaman)}</time></li>`).join('') || '<li style="color:var(--muted)">Henüz işlem yok.</li>'}</ul></div>` : ''}
    </div>
  </div>`;
}

/* ================= PROJELER ================= */
function projelerS(){
  const ps = canlilar(db.projeler);
  $('#sayfa').innerHTML = `<div class="bas"><div><h1>Projeler</h1><div class="alt-b">Sıra, sitedeki sıradır. Taslak projeler sitede görünmez.</div></div>
    ${yazar('projeler') ? '<div class="arac"><a class="b p" href="#yeni-proje">+ Yeni proje</a></div>' : ''}</div>
  <div class="pgrid">${ps.map((p, i) => { const k = V.kapak({ gorseller: canlilar(p.gorseller) }), d = canlilar(p.daireler);
    return `<div class="pk"><a href="#proje/${e(p.slug)}" style="text-decoration:none;color:inherit"><div class="ph" ${k ? `data-bg="${e(k.src)}"` : ''}><span class="cip c-${p.yayinda ? p.durum : 'taslak'}">${p.yayinda ? e(p.durum_metni || V.DURUM[p.durum]) : 'Taslak · sitede görünmüyor'}</span></div>
      <div class="bd"><b>${e(p.ad)}</b><small>${e(p.konum)}</small><div class="say"><span>${canlilar(p.gorseller).length} görsel</span><span>${d.length ? d.filter(x => x.durum === 'Müsait').length + '/' + d.length + ' müsait' : 'stok yok'}</span><span>${canlilar(p.gunluk).length} günlük</span></div></div></a>
      ${yazar('projeler') ? `<div class="sira-b"><button class="b k t" data-sira="${i}" data-y="-1" ${i ? '' : 'disabled'} aria-label="Öne al">← Öne</button><button class="b k t" data-sira="${i}" data-y="1" ${i < ps.length - 1 ? '' : 'disabled'} aria-label="Geri al">Geri →</button></div>` : ''}</div>`; }).join('')}
    ${yazar('projeler') ? '<a class="pk yeni" href="#yeni-proje">+ Yeni proje ekle</a>' : ''}</div>`;
  gorselleriCoz($('#sayfa'));
  $$('[data-sira]').forEach(b => b.onclick = async () => {
    const ps2 = canlilar(db.projeler), i = +b.dataset.sira, j = i + +b.dataset.y, a = ps2[i], c = ps2[j];
    const ai = db.projeler.indexOf(a), ci = db.projeler.indexOf(c); db.projeler[ai] = c; db.projeler[ci] = a;
    db.projeler.forEach((p, k) => p.sira = k);
    await kaydet('siralama', null, null, `Proje sırası: ${a.ad} ${+b.dataset.y < 0 ? 'öne' : 'geriye'} alındı`); projelerS();
  });
}
const SEKMELER = [['bilgi', 'Bilgiler'], ['gorsel', 'Görseller'], ['tip', 'Daire tipleri'], ['daire', 'Daireler'], ['gunluk', 'Şantiye günlüğü']];
function projeS(slug, sekme){
  const p = proje(slug);
  if(!p || p.silindi){ $('#sayfa').innerHTML = '<div class="bos">Proje bulunamadı. <a href="#projeler">Projelere dön</a></div>'; return; }
  const ust = `<div class="bas"><div><a class="geri" href="#projeler">← Projeler</a><h1>${e(p.ad)}</h1><div class="alt-b">${e(p.konum)} · <span class="cip c-${p.yayinda ? p.durum : 'taslak'}">${p.yayinda ? 'Yayında' : 'Taslak'}</span></div></div>
    <div class="arac"><a class="b" href="${V.link(p)}" target="_blank" rel="noopener">Sitede gör ↗</a>
    ${yazar('projeler') ? `<button class="b" id="yay">${p.yayinda ? 'Yayından kaldır' : 'Yayınla'}</button><button class="b sil" id="pSil">Çöpe at</button>` : ''}</div></div>
    <div class="sekmeler">${SEKMELER.map(([k, t]) => `<a href="#proje/${e(slug)}/${k}" class="${k === sekme ? 'on' : ''}">${t}${k === 'gorsel' ? ' (' + canlilar(p.gorseller).length + ')' : k === 'daire' ? ' (' + canlilar(p.daireler).length + ')' : ''}</a>`).join('')}</div><div id="sekme"></div>`;
  $('#sayfa').innerHTML = ust;
  const yb = $('#yay'); if(yb) yb.onclick = async () => { p.yayinda = !p.yayinda; await kaydet('proje', p, slug, `${p.ad} ${p.yayinda ? 'yayınlandı' : 'yayından kaldırıldı'}`); projeS(slug, sekme); };
  const sb = $('#pSil'); if(sb) sb.onclick = () => onayla(`${p.ad} çöp kutusuna taşınsın mı? Sitede görünmez; çöp kutusundan geri yüklenebilir.`, async () => {
    p.silindi = new Date().toISOString(); await kaydet('proje', p, slug, `${p.ad} çöpe atıldı`, true); git('projeler');
    bildir('Proje çöpe atıldı', async () => { p.silindi = null; await kaydet('proje', p, slug, `${p.ad} geri yüklendi`); git('proje/' + slug); });
  }, 'Çöpe at');
  const hedef = $('#sekme');
  ({ bilgi: () => bilgiFormu(p, hedef), gorsel: () => gorselS(p, hedef), tip: () => tipS(p, hedef), daire: () => stokTablo(p, hedef), gunluk: () => gunlukS(p, hedef) }[sekme] || (() => bilgiFormu(p, hedef)))();
}

/* ----- Bilgiler (yeni proje de burada) ----- */
const satirlar = a => (a || []).map(([x, y]) => `${x}: ${y}`).join('\n');
const satirOku = t => t.split('\n').map(s => s.trim()).filter(Boolean).map(s => { const i = s.indexOf(':'); return i > 0 ? [s.slice(0, i).trim(), s.slice(i + 1).trim()] : [s, '']; });
function bilgiFormu(p, hedef){
  const yeni = !p, d = p || { ad: '', konum: '', durum: 'satista', yayinda: true };
  const kilit = !yazar('projeler');
  const html = `${yeni ? `<div class="bas"><div><a class="geri" href="#projeler">← Projeler</a><h1>Yeni proje</h1><div class="alt-b">Kaydettiğinizde proje sayfası sade şablonla otomatik oluşur.</div></div></div>` : ''}
  ${d.ozel ? '<div class="ipucu" style="margin-bottom:14px">Bu projenin özel sahneleri (drone inişi, 3D plan, odalar) sitede kodla hazırlandı. Buradaki bilgiler ana sayfa kartında, menüde ve aramada kullanılır; stok, fiyat, galeri ve şantiye günlüğü sitede doğrudan bu panelden gelir.</div>' : ''}
  <form class="form" id="bf"><fieldset ${kilit ? 'disabled' : ''} style="border:0;padding:0;margin:0;display:grid;gap:16px">
    <div class="kart form"><div class="bolum">Künye</div>
      <div class="g2"><label class="f">Proje adı *<input class="i" name="ad" required value="${e(d.ad)}" placeholder="Ör. Çınar Evleri"></label>
        <label class="f">Konum *<input class="i" name="konum" required value="${e(d.konum)}" placeholder="İlçe · İl"><small>"Başiskele · Kocaeli" biçiminde</small></label></div>
      <div class="g3"><label class="f">Durum<select class="i" name="durum">${Object.entries(V.DURUM).map(([k, t]) => `<option value="${k}" ${d.durum === k ? 'selected' : ''}>${t}</option>`).join('')}</select></label>
        <label class="f">Teslim / lansman tarihi<input class="i" name="teslim" value="${e(d.teslim || '')}" placeholder="Ör. Haziran 2028"></label>
        <label class="f">Rozet metni<input class="i" name="durum_metni" value="${e(d.durum_metni || '')}" placeholder="Boşsa otomatik"></label></div>
      <div class="g3"><label class="f">Ada / parsel<input class="i" name="ada_parsel" value="${e(d.ada_parsel || '')}" placeholder="Ör. 412 ada 7 parsel"></label>
        <label class="f">İnşaat alanı (m²)<input class="i" name="insaat_alani" inputmode="numeric" value="${e(d.insaat_alani || '')}"></label>
        <label class="f">Arsa alanı (m²)<input class="i" name="arsa_alani" inputmode="numeric" value="${e(d.arsa_alani || '')}"></label></div>
      <label class="f" style="display:flex;gap:8px;align-items:center;font-weight:500"><input type="checkbox" name="yayinda" ${d.yayinda ? 'checked' : ''}> Sitede yayınla</label>
    </div>
    <div class="kart form"><div class="bolum">Sayfa metinleri</div>
      <label class="f">Kısa açıklama<textarea class="i" name="kisa" style="min-height:64px" placeholder="Ana sayfa kartında ve paylaşım önizlemesinde görünür">${e(d.kisa || '')}</textarea></label>
      <label class="f">Giriş cümlesi (sayfa başında)<input class="i" name="giris" value="${e(d.giris || '')}"></label>
      <div class="g2"><label class="f">Tanıtım başlığı<input class="i" name="hakkinda_baslik" value="${e((d.hakkinda_baslik || '').replace(/<br>/g, ' / '))}" placeholder="Alt satır için / kullanın"></label>
        <label class="f">Buton metni<input class="i" name="buton" value="${e(d.buton || '')}" placeholder="Bilgi isteyin"></label></div>
      <label class="f">Tanıtım metni<textarea class="i" name="hakkinda_metin">${e(d.hakkinda_metin || '')}</textarea></label>
      <div class="g2"><label class="f">Öne çıkanlar <small>her satıra bir madde</small><textarea class="i" name="one_cikanlar">${e((d.one_cikanlar || []).join('\n'))}</textarea></label>
        <label class="f">Bilgi şeridi <small>"Etiket: değer", en fazla 5 satır</small><textarea class="i" name="bilgiler">${e(satirlar(d.bilgiler))}</textarea></label></div>
      <div class="g2"><label class="f">Mesafeler <small>"Yer: süre", ör. İzmit merkez: 18 dk</small><textarea class="i" name="mesafeler">${e(satirlar(d.mesafeler))}</textarea></label>
        <div class="form"><label class="f">İletişim başlığı<input class="i" name="cta_baslik" value="${e((d.cta_baslik || '').replace(/<br>/g, ' / '))}"></label>
        <label class="f">İletişim metni<textarea class="i" name="cta_metin" style="min-height:64px">${e(d.cta_metin || '')}</textarea></label></div></div>
    </div></fieldset>
    ${kilit ? '' : `<div class="yapiskan">${yeni ? '<a class="b" href="#projeler">Vazgeç</a>' : ''}<button class="b p">${yeni ? 'Projeyi oluştur →' : 'Kaydet'}</button></div>`}
  </form>`;
  (hedef || $('#sayfa')).innerHTML = html;
  const f = $('#bf');
  f.onsubmit = async ev => {
    ev.preventDefault(); const v = Object.fromEntries(new FormData(f));
    const n = p || { slug: '', gorseller: [], tipler: [], daireler: [], gunluk: [], ozel: false, sayfa: '' };
    const br = s => s.split('/').map(x => x.trim()).filter(Boolean).join('<br>');
    Object.assign(n, { ad: v.ad.trim(), konum: v.konum.trim(), durum: v.durum, teslim: v.teslim.trim(), ada_parsel: v.ada_parsel.trim(), insaat_alani: v.insaat_alani.trim(), arsa_alani: v.arsa_alani.trim(),
      yayinda: !!v.yayinda, kisa: v.kisa.trim(), giris: v.giris.trim(), hakkinda_baslik: br(v.hakkinda_baslik), hakkinda_metin: v.hakkinda_metin.trim(), buton: v.buton.trim(),
      one_cikanlar: v.one_cikanlar.split('\n').map(s => s.trim()).filter(Boolean), bilgiler: satirOku(v.bilgiler).slice(0, 5), mesafeler: satirOku(v.mesafeler), cta_baslik: br(v.cta_baslik), cta_metin: v.cta_metin.trim() });
    const yil = (n.teslim.match(/\d{4}/) || [''])[0];
    n.durum_metni = v.durum_metni.trim() || (n.durum === 'satista' ? 'Satışta' : n.durum === 'teslim' ? 'Teslim edildi' + (yil ? ' · ' + yil : '') : 'Yakında · Ön talep açık');
    if(!n.bilgiler.length) n.bilgiler = [['Konum', n.konum.replace(' · ', ', ')], n.insaat_alani && ['İnşaat alanı', Number(n.insaat_alani).toLocaleString('tr-TR') + ' m²'], n.teslim && [n.durum === 'yakinda' ? 'Lansman' : 'Teslim', n.teslim]].filter(Boolean);
    if(yeni){
      let s = slugYap(n.ad), k = 2; while(proje(s)) s = slugYap(n.ad) + '-' + k++;
      n.slug = s; n.sira = db.projeler.length; db.projeler.push(n);
      await kaydet('proje', n, s, `Yeni proje: ${n.ad}`); git('proje/' + s + '/gorsel');
    } else await kaydet('proje', n, n.slug, `${n.ad} bilgileri güncellendi`);
  };
}

/* ----- Görseller ----- */
function gorselS(p, h){
  const gs = canlilar(p.gorseller), yz = yazar('projeler');
  h.innerHTML = `${yz ? `<label class="yukle" id="yk"><input type="file" accept="image/*" multiple hidden id="yf">
      <b>Görsel yükleyin</b><span>Sürükleyip bırakın ya da tıklayın · JPG, PNG, WebP · otomatik küçültülür</span>
      <span>Yüklenenlerin bölümü: <select class="i" id="yKat" style="width:auto;display:inline-block;padding:4px 8px" onclick="event.preventDefault();event.stopPropagation()">${Object.entries(KAT).map(([k, t]) => `<option value="${k}">${t}</option>`).join('')}</select></span></label>
    <div class="ipucu" style="margin-top:12px">İlk görsel ya da ★ kapak işaretli görsel, sayfanın büyük görseli ve ana sayfa kartı olur. Sırayı sürükleyerek ya da ↑ ↓ ile değiştirin. Yapay zekâ ile üretilen görsellerde sitede "Görseller temsilidir" notu otomatik yazar.</div>` : ''}
  <div class="glist" id="gl">${gs.map((g, i) => `<div class="gs" draggable="${yz}" data-id="${e(g.id)}"><span class="tut" title="Sürükleyin">⋮⋮</span>
    <div class="im" data-bg="${e(g.src)}">${(g.kapak || (!gs.some(x => x.kapak) && !i)) ? '<span class="kp">★ Kapak</span>' : ''}</div>
    <div class="alan"><select class="i" data-a="kat" ${yz ? '' : 'disabled'}>${Object.entries(KAT).map(([k, t]) => `<option value="${k}" ${g.kat === k ? 'selected' : ''}>${t}</option>`).join('')}</select>
      <input class="i" data-a="aciklama" value="${e(g.aciklama)}" placeholder="Açıklama (ör. 3+1 salon)" ${yz ? '' : 'disabled'}>
      <div class="sec"><label><input type="radio" name="kapak" data-a="kapak" ${g.kapak ? 'checked' : ''} ${yz ? '' : 'disabled'}> Kapak</label><label><input type="checkbox" data-a="genis" ${g.genis ? 'checked' : ''} ${yz ? '' : 'disabled'}> Galeride geniş</label></div></div>
    ${yz ? `<div class="islem"><button class="b k t" data-a="yukari" ${i ? '' : 'disabled'} aria-label="Yukarı">↑</button><button class="b k t" data-a="asagi" ${i < gs.length - 1 ? '' : 'disabled'} aria-label="Aşağı">↓</button><button class="b k t sil" data-a="sil">Sil</button></div>` : ''}</div>`).join('') || '<div class="bos">Henüz görsel yok.</div>'}</div>`;
  gorselleriCoz(h);
  if(!yz) return;
  const yeniden = () => gorselS(p, h);
  const tasi = (id, j) => { const a = p.gorseller.filter(x => !x.silindi), g = a.find(x => x.id === id); const kalan = a.filter(x => x !== g); kalan.splice(j, 0, g);
    p.gorseller = kalan.concat(p.gorseller.filter(x => x.silindi)); };
  const yukle = async files => {
    const fs = [...files].filter(f => f.type.startsWith('image/') || /\.(jpe?g|png|webp|gif|avif)$/i.test(f.name)); if(!fs.length){ bildir('Yalnızca görsel dosyası yüklenebilir (JPG, PNG, WebP).'); return; }
    const kat = $('#yKat').value; let i = 0;
    for(const f of fs){ i++; bildir(`Yükleniyor ${i}/${fs.length}…`);
      try{ const src = await Depo.gorselYukle(f, p.slug); p.gorseller.push({ id: V.uid('g'), src, kat, aciklama: f.name.replace(/\.[^.]+$/, '').replace(/[-_]+/g, ' '), genis: false, kapak: false }); }
      catch(err){ bildir('Yüklenemedi: ' + err.message); return; } }
    await kaydet('proje', p, p.slug, `${p.ad}: ${fs.length} görsel yüklendi`); yeniden();
  };
  $('#yf').onchange = ev => yukle(ev.target.files);
  const yk = $('#yk');
  ['dragenter', 'dragover'].forEach(t => yk.addEventListener(t, ev => { if(ev.dataTransfer.types.includes('Files')){ ev.preventDefault(); yk.classList.add('ust'); } }));
  ['dragleave', 'drop'].forEach(t => yk.addEventListener(t, () => yk.classList.remove('ust')));
  yk.addEventListener('drop', ev => { ev.preventDefault(); yukle(ev.dataTransfer.files); });
  $$('.gs', h).forEach(row => {
    const g = p.gorseller.find(x => x.id === row.dataset.id);
    row.addEventListener('change', async ev => {
      const a = ev.target.dataset.a;
      if(a === 'kapak'){ p.gorseller.forEach(x => x.kapak = x === g); await kaydet('proje', p, p.slug, `${p.ad}: kapak görseli değişti`); return yeniden(); }
      if(a === 'genis') g.genis = ev.target.checked; else if(a) g[a] = ev.target.value;
      await kaydet('proje', p, p.slug, a === 'aciklama' ? null : `${p.ad}: görsel bölümü değişti`);
    });
    row.addEventListener('click', async ev => {
      const a = ev.target.closest('button')?.dataset.a; if(!a) return;
      const sira = canlilar(p.gorseller).indexOf(g);
      if(a === 'yukari' || a === 'asagi'){ tasi(g.id, sira + (a === 'yukari' ? -1 : 1)); await kaydet('proje', p, p.slug, `${p.ad}: görsel sırası değişti`, true); return yeniden(); }
      if(a === 'sil'){ g.silindi = new Date().toISOString(); if(g.kapak) g.kapak = false; await kaydet('proje', p, p.slug, `${p.ad}: görsel çöpe atıldı (${g.aciklama})`, true); yeniden();
        bildir('Görsel çöpe atıldı', async () => { g.silindi = null; await kaydet('proje', p, p.slug, `${p.ad}: görsel geri yüklendi`); yeniden(); }); }
    });
    row.addEventListener('dragstart', ev => { if(ev.target !== row) return; row.classList.add('surukle'); ev.dataTransfer.setData('text/plain', g.id); ev.dataTransfer.effectAllowed = 'move'; });
    row.addEventListener('dragend', () => row.classList.remove('surukle'));
    row.addEventListener('dragover', ev => { if(ev.dataTransfer.types.includes('Files')) return; ev.preventDefault(); row.classList.add('hedef'); });
    row.addEventListener('dragleave', () => row.classList.remove('hedef'));
    row.addEventListener('drop', async ev => { const id = ev.dataTransfer.getData('text/plain'); row.classList.remove('hedef'); if(!id || id === g.id) return; ev.preventDefault();
      tasi(id, canlilar(p.gorseller).indexOf(g)); await kaydet('proje', p, p.slug, `${p.ad}: görsel sırası değişti`, true); yeniden(); });
  });
}

/* ----- Daire tipleri ----- */
function tipS(p, h){
  const yz = yazar('projeler');
  const satir = t => `<tr><td><input class="satir" data-k="ad" value="${e(t.ad)}" placeholder="3+1" ${yz ? '' : 'disabled'}></td><td><input class="satir" data-k="m2" value="${e(t.m2)}" placeholder="152 m² brüt" ${yz ? '' : 'disabled'}></td>
    <td><input class="satir" data-k="adet" inputmode="numeric" value="${e(t.adet)}" style="min-width:60px" ${yz ? '' : 'disabled'}></td><td><input class="satir" data-k="durum" value="${e(t.durum)}" placeholder="Satışta" ${yz ? '' : 'disabled'}></td>
    <td class="sag">${yz ? '<button class="b k t sil" data-sil>Kaldır</button>' : ''}</td></tr>`;
  h.innerHTML = `<div class="ipucu" style="margin-bottom:12px">Daire tipleri proje sayfasındaki "Daire tipleri" kartlarını oluşturur. Daire girerken tip listesi buradan önerilir.</div>
    <div class="tablo"><table class="t" id="tt"><thead><tr><th>Tip</th><th>Alan</th><th>Adet</th><th>Etiket</th><th></th></tr></thead><tbody>${(p.tipler || []).map(satir).join('')}</tbody></table></div>
    ${yz ? `<div class="yapiskan" style="justify-content:space-between"><button class="b" id="tEkle">+ Tip ekle</button><button class="b p" id="tKay">Kaydet</button></div>` : ''}`;
  if(!yz) return;
  const tb = $('#tt tbody');
  $('#tEkle').onclick = () => { tb.insertAdjacentHTML('beforeend', satir({ ad: '', m2: '', adet: '', durum: V.DURUM[p.durum] })); tb.lastElementChild.querySelector('input').focus(); };
  tb.addEventListener('click', ev => { if(ev.target.closest('[data-sil]')) ev.target.closest('tr').remove(); });
  $('#tKay').onclick = async () => {
    p.tipler = $$('tr', tb).map(r => { const o = {}; $$('input', r).forEach(i => o[i.dataset.k] = i.dataset.k === 'adet' ? sayi(i.value) : i.value.trim()); return o; }).filter(t => t.ad);
    await kaydet('proje', p, p.slug, `${p.ad}: daire tipleri güncellendi`); tipS(p, h);
  };
}

/* ================= DAİRELER / STOK ================= */
function stokS(slug){
  const ps = canlilar(db.projeler);
  let p = slug && proje(slug); if(!p || p.silindi) p = ps.find(x => canlilar(x.daireler).length) || ps[0];
  $('#sayfa').innerHTML = `<div class="bas"><div><h1>Daireler</h1><div class="alt-b">Durum ve fiyat değişikliği sitede hemen görünür.</div></div>
    <div class="arac"><select class="i" id="pSec" style="width:auto">${ps.map(x => `<option value="${e(x.slug)}" ${x === p ? 'selected' : ''}>${e(x.ad)} (${canlilar(x.daireler).length})</option>`).join('')}</select></div></div><div id="st"></div>`;
  $('#pSec').onchange = ev => git('stok/' + ev.target.value);
  if(p) stokTablo(p, $('#st'));
}
let stokF = { d: '', t: '', q: '' };
function stokTablo(p, h){
  const yz = yazar('stok'), dz = yetki('stok') !== 'oku' && gor('stok'), fy = yazar('fiyat');
  const ds = canlilar(p.daireler);
  const say = d => ds.filter(x => x.durum === d).length;
  const tipler = [...new Set(ds.map(d => d.tip).concat((p.tipler || []).map(t => t.ad)))].filter(Boolean);
  h.innerHTML = `
  <div class="ozet o5">
    <div class="oz"><span>Toplam</span><b>${ds.length}</b></div><div class="oz ok"><span>Müsait</span><b>${say('Müsait')}</b></div>
    <div class="oz opt"><span>Opsiyonlu</span><b>${say('Opsiyonlu')}</b></div><div class="oz sold"><span>Satıldı</span><b>${say('Satıldı')}</b><small>%${Math.round(say('Satıldı') * 100 / (ds.length || 1))}</small></div>
    <div class="oz"><span>Müsait stok değeri</span><b style="font-size:22px">${V.tl(ds.filter(x => x.durum === 'Müsait').reduce((s, x) => s + (+x.fiyat || 0), 0))}</b></div></div>
  <div class="filtre"><button class="cipb ${!stokF.d ? 'on' : ''}" data-fd="">Tümü</button>${DD.map(d => `<button class="cipb ${stokF.d === d ? 'on' : ''}" data-fd="${d}">${d} ${say(d)}</button>`).join('')}
    <select class="i" id="fT"><option value="">Tüm tipler</option>${tipler.map(t => `<option ${stokF.t === t ? 'selected' : ''}>${e(t)}</option>`).join('')}</select>
    <input class="i ara-kutu" id="fQ" placeholder="Daire no, alıcı, cephe ara" value="${e(stokF.q)}">
    <span style="margin-left:auto" class="arac">${yz ? `<button class="b p" id="dEkle">+ Daire ekle</button><label class="b" title="Sütunlar: daire, blok, kat, tip, net_m2, brut_m2, cephe, durum, fiyat_tl">Excel/CSV içe aktar<input type="file" accept=".csv,text/csv" hidden id="dCsv"></label>` : ''}<button class="b" id="dInd">Fiyat listesi indir</button></span></div>
  <div class="tablo"><table class="t kartla" id="dt"><thead><tr><th>Daire</th><th>Blok / kat</th><th>Tip</th><th>Net / brüt</th><th>Cephe</th><th>Durum</th><th>Fiyat</th><th>Alıcı</th><th></th></tr></thead><tbody></tbody></table></div>
  ${!ds.length ? `<div class="bos">Bu projede henüz daire yok.${yz ? ' "Daire ekle" ile ilkini girin; sonrakileri "Kopyala" ile hızla çoğaltın.' : ''}</div>` : ''}`;
  const tb = $('#dt tbody', h);
  const ciz2 = () => {
    const q = stokF.q.toLocaleLowerCase('tr');
    const l = ds.filter(d => (!stokF.d || d.durum === stokF.d) && (!stokF.t || d.tip === stokF.t) && (!q || [d.no, d.alici, d.cephe, d.emlakci].join(' ').toLocaleLowerCase('tr').includes(q)))
      .sort((a, b) => (a.blok || '').localeCompare(b.blok || '') || (+a.kat - +b.kat) || String(a.no).localeCompare(String(b.no), 'tr', { numeric: true }));
    tb.innerHTML = l.map(d => `<tr data-id="${e(d.id)}"><td class="no">${e(d.no)}<br><small class="muted" style="font-weight:400">${e(d.nitelik || 'Mesken')}</small></td><td>${e(d.blok || '')} · ${e(d.kat)}. kat</td><td>${e(d.tip)}</td>
      <td class="m-gizle">${e(d.net)} / ${e(d.brut)} m²</td><td class="m-gizle">${e(d.cephe || '')}</td>
      <td>${dz ? `<select class="durum c-${e(d.durum)}" data-a="durum" aria-label="${e(d.no)} durum">${DD.map(x => `<option ${x === d.durum ? 'selected' : ''}>${x}</option>`).join('')}</select>` : `<span class="cip c-${e(d.durum)}">${e(d.durum)}</span>`}${d.tarih && d.durum !== 'Müsait' ? `<br><small class="muted">${tarihS(d.tarih)}</small>` : ''}</td>
      <td class="sag">${fy ? `<input class="fiyat" data-a="fiyat" inputmode="numeric" value="${V.tl(d.fiyat)}" aria-label="${e(d.no)} fiyat">` : `<b>${V.tl(d.fiyat)}</b>`}</td>
      <td class="m-tam">${d.alici ? e(d.alici) : '<span class="muted">—</span>'}${d.emlakci ? `<br><small class="muted">Emlakçı: ${e(d.emlakci)}</small>` : ''}</td>
      <td class="sag m-tam">${yz ? `<button class="b k t" data-a="kopyala" title="Aynı bilgilerle yeni daire">Kopyala</button><button class="b k t" data-a="duzenle">Düzenle</button><button class="b k t sil" data-a="sil">Sil</button>` : dz ? `<button class="b k t" data-a="alici">Alıcı</button>` : ''}</td></tr>`).join('') || (ds.length ? '<tr><td colspan="9" class="bos">Filtreye uyan daire yok.</td></tr>' : '');
  };
  ciz2();
  $$('[data-fd]', h).forEach(b => b.onclick = () => { stokF.d = b.dataset.fd; stokTablo(p, h); });
  $('#fT', h).onchange = ev => { stokF.t = ev.target.value; ciz2(); };
  $('#fQ', h).oninput = ev => { stokF.q = ev.target.value; ciz2(); };
  $('#dInd', h).onclick = () => indir(`${p.slug}-fiyat-listesi-${bugun()}.csv`, csvYap(['daire', 'blok', 'kat', 'nitelik', 'tip', 'net_m2', 'brut_m2', 'cephe', 'durum', 'fiyat_tl'],
    ds.map(d => [d.no, d.blok, d.kat, d.nitelik || 'Mesken', d.tip, d.net, d.brut, d.cephe, d.durum, d.durum === 'Satıldı' ? '' : d.fiyat])), 'text/csv;charset=utf-8');
  if(yz){
    $('#dEkle', h).onclick = () => daireModal(p, null, h);
    $('#dCsv', h).onchange = async ev => {
      const f = ev.target.files[0]; if(!f) return; const rows = csvOku(await f.text()); let yeni = 0, gun = 0;
      for(const r of rows){ const no = r.daire || r.no || r['bağımsız bölüm']; if(!no) continue;
        let d = canlilar(p.daireler).find(x => x.no.toLowerCase() === no.toLowerCase());
        const v = { no, blok: r.blok || '', kat: sayi(r.kat), tip: r.tip || '', net: sayi(r.net_m2 || r.net), brut: sayi(r.brut_m2 || r.brut), cephe: r.cephe || '', durum: DD.find(x => x.toLocaleLowerCase('tr') === (r.durum || '').toLocaleLowerCase('tr')) || 'Müsait', fiyat: sayi(r.fiyat_tl || r.fiyat), nitelik: r.nitelik || 'Mesken' };
        if(d){ Object.assign(d, v); gun++; } else { d = Object.assign({ id: V.uid('d'), tarih: '' }, v); p.daireler.push(d); yeni++; }
        await Depo.kaydet('daire', d, p.slug); }
      await kaydet('proje', p, p.slug, `${p.ad}: CSV içe aktarıldı (${yeni} yeni, ${gun} güncellendi)`, true); bildir(`${yeni} yeni daire, ${gun} güncelleme`); stokTablo(p, h);
    };
  }
  tb.addEventListener('change', async ev => {
    const tr = ev.target.closest('tr'), d = p.daireler.find(x => x.id === tr.dataset.id), a = ev.target.dataset.a;
    if(a === 'durum'){ const eski = d.durum; d.durum = ev.target.value; d.tarih = d.durum === 'Müsait' ? '' : bugun(); if(d.durum === 'Müsait'){ d.alici = ''; }
      await kaydet('daire', d, p.slug, `${p.ad} · ${d.no}: ${eski} → ${d.durum}`);
      if(d.durum !== 'Müsait' && !d.alici && dz) daireModal(p, d, h, true); else stokTablo(p, h); }
    if(a === 'fiyat'){ const eski = d.fiyat, y = sayi(ev.target.value); if(!y){ ev.target.value = V.tl(eski); return; } d.fiyat = y; ev.target.value = V.tl(y);
      await kaydet('daire', d, p.slug, `${p.ad} · ${d.no}: fiyat ${V.tl(eski)} → ${V.tl(y)}`); }
  });
  tb.addEventListener('focusin', ev => { if(ev.target.dataset.a === 'fiyat') ev.target.select(); });
  tb.addEventListener('click', async ev => {
    const a = ev.target.closest('button')?.dataset.a; if(!a) return;
    const d = p.daireler.find(x => x.id === ev.target.closest('tr').dataset.id);
    if(a === 'duzenle' || a === 'alici') daireModal(p, d, h, a === 'alici');
    if(a === 'kopyala'){
      const m = String(d.no).match(/^(.*?)(\d+)$/); let no = d.no + '-2';
      if(m){ let k = +m[2] + 1; while(canlilar(p.daireler).some(x => x.no === m[1] + k)) k++; no = m[1] + k; }
      daireModal(p, Object.assign({}, d, { id: null, no, durum: 'Müsait', tarih: '', alici: '', emlakci: '' }), h, false, true);
    }
    if(a === 'sil') onayla(`${d.no} çöp kutusuna taşınsın mı?`, async () => { d.silindi = new Date().toISOString(); await kaydet('daire', d, p.slug, `${p.ad} · ${d.no} çöpe atıldı`, true); stokTablo(p, h);
      bildir(`${d.no} çöpe atıldı`, async () => { d.silindi = null; await kaydet('daire', d, p.slug, `${p.ad} · ${d.no} geri yüklendi`); stokTablo(p, h); }); }, 'Çöpe at');
  });
}
function daireModal(p, d, h, sadeceAlici, kopya){
  const yeni = !d || !d.id, v = d || { blok: '', kat: '', tip: '', net: '', brut: '', cephe: '', durum: 'Müsait', fiyat: '', nitelik: 'Mesken' };
  const tl = [...new Set((p.tipler || []).map(t => t.ad).concat(canlilar(p.daireler).map(x => x.tip)))].filter(Boolean);
  const kilit = sadeceAlici || !yazar('stok') ? 'disabled' : '';
  modal(`<h3>${sadeceAlici ? `${e(v.no)} · alıcı bilgisi` : kopya ? `Daire kopyala · aynı bilgilerle` : yeni ? 'Yeni daire' : 'Daire ' + e(v.no)}</h3>
  <form class="form" id="df"><fieldset ${kilit} style="border:0;padding:0;margin:0;display:grid;gap:14px">
    <div class="g3"><label class="f">Daire no *<input class="i" name="no" required value="${e(v.no || '')}" placeholder="B-12"></label><label class="f">Blok<input class="i" name="blok" value="${e(v.blok)}"></label><label class="f">Kat<input class="i" name="kat" inputmode="numeric" value="${e(v.kat)}"></label></div>
    <div class="g3"><label class="f">Tip<input class="i" name="tip" list="tipL" value="${e(v.tip)}"><datalist id="tipL">${tl.map(t => `<option value="${e(t)}">`).join('')}</datalist></label><label class="f">Net m²<input class="i" name="net" inputmode="numeric" value="${e(v.net)}"></label><label class="f">Brüt m²<input class="i" name="brut" inputmode="numeric" value="${e(v.brut)}"></label></div>
    <div class="g3"><label class="f">Nitelik<select class="i" name="nitelik">${NITELIK.map(n => `<option ${n === (v.nitelik || 'Mesken') ? 'selected' : ''}>${n}</option>`).join('')}</select></label><label class="f">Cephe<input class="i" name="cephe" value="${e(v.cephe)}"></label>
      <label class="f">Peşin fiyat (₺)<input class="i" name="fiyat" inputmode="numeric" value="${v.fiyat ? Number(v.fiyat).toLocaleString('tr-TR') : ''}" ${yazar('fiyat') ? '' : 'disabled'}></label></div>
    <label class="f">Durum<select class="i" name="durum">${DD.map(x => `<option ${x === v.durum ? 'selected' : ''}>${x}</option>`).join('')}</select></label></fieldset>
    <div class="bolum">Satış</div>
    <div class="g3"><label class="f">Alıcı<input class="i" name="alici" value="${e(v.alici || '')}" placeholder="Ad soyad"></label><label class="f">Emlakçı<input class="i" name="emlakci" value="${e(v.emlakci || '')}" placeholder="Varsa"></label>
      <label class="f">Opsiyon / satış tarihi<input class="i" type="date" name="tarih" value="${e(v.tarih || '')}"></label></div>
    <small style="color:var(--muted)">Alıcı ve emlakçı bilgisi sitede görünmez; yalnızca panelde ve denetim kaydında tutulur.</small>
    <div class="yapiskan"><button type="button" class="b" data-x>Vazgeç</button>${kopya ? '<button class="b" name="devam" value="1">Kaydet ve bir daha kopyala</button>' : ''}<button class="b p">${yeni ? 'Daireyi ekle' : 'Kaydet'}</button></div></form>`, m => {
    m.querySelector('[data-x]').onclick = () => { kapatModal(); stokTablo(p, h); };
    const f = m.querySelector('#df'); let devam = false;
    f.querySelector('[name=devam]')?.addEventListener('click', () => devam = true);
    f.onsubmit = async ev => {
      ev.preventDefault();
      const x = Object.fromEntries(new FormData(f)); // disabled alanlar gelmez
      const no = (x.no || v.no || '').trim();
      if(yeni && canlilar(p.daireler).some(o => o.no.toLowerCase() === no.toLowerCase())){ bildir(`${no} zaten var; başka bir numara yazın.`); return; }
      const n = yeni ? { id: V.uid('d') } : d;
      if(!kilit) Object.assign(n, { no, blok: x.blok.trim(), kat: sayi(x.kat), tip: x.tip.trim(), net: sayi(x.net), brut: sayi(x.brut), nitelik: x.nitelik, cephe: x.cephe.trim(), durum: x.durum });
      if(yeni && kilit) Object.assign(n, v, { id: n.id });
      if(x.fiyat !== undefined) n.fiyat = sayi(x.fiyat); else if(yeni) n.fiyat = v.fiyat;
      Object.assign(n, { alici: x.alici.trim(), emlakci: x.emlakci.trim(), tarih: x.tarih || (n.durum !== 'Müsait' ? (n.tarih || bugun()) : '') });
      if(yeni) p.daireler.push(n);
      await kaydet('daire', n, p.slug, yeni ? `${p.ad} · ${n.no} eklendi${kopya ? ' (kopya)' : ''}` : `${p.ad} · ${n.no} düzenlendi${n.alici ? ' · alıcı: ' + n.alici : ''}`);
      kapatModal();
      if(devam){ const m2 = n.no.match(/^(.*?)(\d+)$/); let k = m2 ? +m2[2] + 1 : 2; while(m2 && canlilar(p.daireler).some(o => o.no === m2[1] + k)) k++;
        return daireModal(p, Object.assign({}, n, { id: null, no: m2 ? m2[1] + k : n.no + '-2', durum: 'Müsait', tarih: '', alici: '', emlakci: '' }), h, false, true); }
      stokTablo(p, h);
    };
  });
}

/* ----- Şantiye günlüğü ----- */
function gunlukS(p, h, duz){
  const yz = yazar('gunluk'), gl = canlilar(p.gunluk).sort((a, b) => b.tarih.localeCompare(a.tarih)), son = gl[0];
  const v = duz || { tarih: bugun(), yuzde: son ? son.yuzde : 0, baslik: '', metin: '', foto: '' };
  h.innerHTML = `${yz ? `<form class="kart form" id="gf" style="margin-bottom:16px"><div class="bolum">${duz ? 'Girişi düzenle' : 'Yeni giriş'}</div>
    <div class="g3"><label class="f">Tarih<input class="i" type="date" name="tarih" required value="${e(v.tarih)}"></label>
      <label class="f">Genel ilerleme: <output id="yo">%${e(v.yuzde)}</output><input type="range" name="yuzde" min="0" max="100" value="${e(v.yuzde)}" oninput="yo.value='%'+this.value"></label>
      <label class="f">Fotoğraf<input class="i" type="file" name="foto" accept="image/*"><small>${v.foto ? 'Mevcut fotoğraf korunur; yenisini seçerseniz değişir.' : 'İsteğe bağlı'}</small></label></div>
    <label class="f">Başlık *<input class="i" name="baslik" required value="${e(v.baslik)}" placeholder="Ör. B Blok kaba inşaat 6. katta"></label>
    <label class="f">Açıklama<textarea class="i" name="metin" style="min-height:64px">${e(v.metin)}</textarea></label>
    <div style="display:flex;gap:8px;justify-content:flex-end">${duz ? '<button type="button" class="b" id="gVaz">Vazgeç</button>' : ''}<button class="b p">${duz ? 'Kaydet' : 'Günlüğe ekle'}</button></div></form>` : ''}
  <div class="ipucu" style="margin-bottom:12px">En son giriş sitede "Şantiye günlüğü" ve ana sayfadaki ilerleme çubuğu olarak görünür.</div>
  <div class="tablo"><table class="t kartla"><thead><tr><th>Tarih</th><th>İlerleme</th><th>Başlık</th><th>Foto</th><th></th></tr></thead><tbody>
  ${gl.map(g => `<tr data-id="${e(g.id)}"><td>${tarihS(g.tarih)}</td><td><b>%${e(g.yuzde)}</b></td><td class="m-tam"><b>${e(g.baslik)}</b><br><small class="muted">${e(g.metin)}</small></td>
    <td>${g.foto ? `<div data-bg="${e(g.foto)}" style="width:72px;aspect-ratio:4/3;border-radius:8px;background:#ece6d9 center/cover"></div>` : '<span class="muted">—</span>'}</td>
    <td class="sag">${yz ? '<button class="b k t" data-a="duz">Düzenle</button><button class="b k t sil" data-a="sil">Sil</button>' : ''}</td></tr>`).join('') || '<tr><td colspan="5" class="bos">Henüz giriş yok.</td></tr>'}</tbody></table></div>`;
  gorselleriCoz(h);
  if(!yz) return;
  $('#gVaz', h) && ($('#gVaz', h).onclick = () => gunlukS(p, h));
  $('#gf', h).onsubmit = async ev => {
    ev.preventDefault(); const f = ev.target, file = f.foto.files[0];
    const n = duz || { id: V.uid('s') };
    Object.assign(n, { tarih: f.tarih.value, yuzde: +f.yuzde.value, baslik: f.baslik.value.trim(), metin: f.metin.value.trim() });
    if(file){ bildir('Fotoğraf yükleniyor…'); n.foto = await Depo.gorselYukle(file, p.slug); } else n.foto = n.foto || '';
    if(!duz) p.gunluk.push(n);
    await kaydet('gunluk', n, p.slug, `${p.ad} · şantiye günlüğü: ${n.baslik} (%${n.yuzde})`); gunlukS(p, h);
  };
  h.querySelector('tbody').onclick = ev => {
    const a = ev.target.closest('button')?.dataset.a; if(!a) return;
    const g = p.gunluk.find(x => x.id === ev.target.closest('tr').dataset.id);
    if(a === 'duz') gunlukS(p, h, g);
    if(a === 'sil') onayla('Bu giriş çöp kutusuna taşınsın mı?', async () => { g.silindi = new Date().toISOString(); await kaydet('gunluk', g, p.slug, `${p.ad} · şantiye girişi çöpe atıldı (${g.baslik})`); gunlukS(p, h); }, 'Çöpe at');
  };
}

/* ================= MÜŞTERİLER / TALEPLER ================= */
let mF = { d: '', p: '', q: '' };
function musterilerS(){
  const yz = yazar('musteriler'), T = db.talepler, danis = db.kullanicilar.map(u => u.ad);
  const say = d => T.filter(t => t.durum === d).length;
  const sat = T.filter(t => t.durum === 'Satış').length;
  $('#sayfa').innerHTML = `<div class="bas"><div><h1>Müşteriler</h1><div class="alt-b">Siteden gelen her form ve WhatsApp talebi buraya düşer. Dönüşüm: %${Math.round(sat * 100 / (T.length || 1))} talep satışa döndü.</div></div>
    <div class="arac"><button class="b" id="mInd">Excel/CSV indir</button></div></div>
  <div class="filtre"><button class="cipb ${!mF.d ? 'on' : ''}" data-fd="">Tümü ${T.length}</button>${TD.map(d => `<button class="cipb ${mF.d === d ? 'on' : ''}" data-fd="${d}">${d} ${say(d)}</button>`).join('')}
    <select class="i" id="mP"><option value="">Tüm projeler</option>${canlilar(db.projeler).map(p => `<option value="${e(p.slug)}" ${mF.p === p.slug ? 'selected' : ''}>${e(p.ad)}</option>`).join('')}</select>
    <input class="i ara-kutu" id="mQ" placeholder="Ad, telefon, daire ara" value="${e(mF.q)}"></div>
  <div class="tablo"><table class="t kartla" id="mt"><thead><tr><th>Tarih</th><th>Müşteri</th><th>Proje / daire</th><th>Kaynak</th><th>Not</th><th>Durum</th><th>Danışman</th></tr></thead><tbody></tbody></table></div>
  <p style="font-size:12px;color:var(--muted)">Kişisel veriler KVKK kapsamındadır; yalnızca satış ekibi görür, site ziyaretçilerine açık değildir.</p>`;
  const tb = $('#mt tbody');
  const ciz2 = () => { const q = mF.q.toLocaleLowerCase('tr');
    const l = T.filter(t => (!mF.d || t.durum === mF.d) && (!mF.p || t.proje === mF.p) && (!q || [t.ad, t.tel, t.daire].join(' ').toLocaleLowerCase('tr').includes(q)));
    tb.innerHTML = l.map(t => { const tel = (t.tel || '').replace(/\D/g, '').replace(/^0/, '90');
      return `<tr data-id="${e(t.id)}"><td class="muted">${zamanS(t.zaman)}</td>
      <td class="m-tam"><b>${e(t.ad || 'İsimsiz · WhatsApp tıklaması')}</b>${t.ornek ? ' <small class="cip c-taslak" title="Demo verisi">örnek</small>' : ''}<br>${t.tel ? `<a href="tel:${e(t.tel)}">${e(t.tel)}</a> · <a href="https://wa.me/${e(tel)}" target="_blank" rel="noopener">WhatsApp</a>` : `<small class="muted">${e(t.kanal || '')}</small>`}</td>
      <td>${e(proje(t.proje)?.ad || t.proje_ad || t.proje || '—')}${t.daire ? `<br><b>${e(t.daire)}</b>` : ''}</td>
      <td class="m-gizle"><small>${e(t.kanal || '')}<br>${e(t.kaynak || '')}</small></td>
      <td class="m-tam"><small class="muted">${e(t.mesaj || '')}</small>${yz ? `<input class="satir" data-a="notlar" value="${e(t.notlar || '')}" placeholder="Görüşme notu ekle">` : e(t.notlar || '')}</td>
      <td>${yz ? `<select class="durum c-${e(t.durum)}" data-a="durum">${TD.map(x => `<option ${x === t.durum ? 'selected' : ''}>${x}</option>`).join('')}</select>` : `<span class="cip c-${e(t.durum)}">${e(t.durum)}</span>`}</td>
      <td>${yz ? `<select class="i" data-a="danisman" style="padding:6px 8px;min-width:120px"><option value="">Atanmadı</option>${danis.map(x => `<option ${x === t.danisman ? 'selected' : ''}>${e(x)}</option>`).join('')}</select>` : e(t.danisman || '—')}</td></tr>`; }).join('') || '<tr><td colspan="7" class="bos">Talep yok.</td></tr>';
  };
  ciz2();
  $$('[data-fd]').forEach(b => b.onclick = () => { mF.d = b.dataset.fd; musterilerS(); });
  $('#mP').onchange = ev => { mF.p = ev.target.value; ciz2(); };
  $('#mQ').oninput = ev => { mF.q = ev.target.value; ciz2(); };
  $('#mInd').onclick = () => indir(`musteriler-${bugun()}.csv`, csvYap(['tarih', 'ad', 'telefon', 'proje', 'daire', 'kanal', 'kaynak', 'mesaj', 'durum', 'danisman', 'not'],
    T.map(t => [zamanS(t.zaman), t.ad, t.tel, proje(t.proje)?.ad || t.proje, t.daire, t.kanal, t.kaynak, t.mesaj, t.durum, t.danisman, t.notlar])), 'text/csv;charset=utf-8');
  tb.addEventListener('change', async ev => {
    const t = T.find(x => x.id === ev.target.closest('tr').dataset.id), a = ev.target.dataset.a; if(!a) return;
    const eski = t[a]; t[a] = ev.target.value;
    await kaydet('talep', t, t.proje, a === 'durum' ? `Müşteri ${t.ad || '(isimsiz)'}: ${eski} → ${t.durum}` : a === 'danisman' ? `Müşteri ${t.ad || '(isimsiz)'} → ${t.danisman || 'atanmadı'}` : null);
    if(a === 'durum') ev.target.className = 'durum c-' + t.durum;
  });
}

/* ================= DENETİM / ÇÖP / AYARLAR ================= */
function denetimS(){
  $('#sayfa').innerHTML = `<div class="bas"><div><h1>Denetim kaydı</h1><div class="alt-b">Kim, ne zaman, neyi değiştirdi. Kayıtlar silinemez.</div></div></div>
  <div class="filtre"><input class="i ara-kutu" id="aQ" placeholder="İşlem ya da kişi ara"></div>
  <div class="tablo"><table class="t kartla"><thead><tr><th>Zaman</th><th>Kullanıcı</th><th>İşlem</th></tr></thead><tbody id="at"></tbody></table></div>`;
  const ciz2 = q => $('#at').innerHTML = db.denetim.filter(a => !q || (a.islem + ' ' + a.kullanici).toLocaleLowerCase('tr').includes(q)).slice(0, 500)
    .map(a => `<tr><td class="muted">${zamanS(a.zaman)}</td><td>${e(a.kullanici)} <small class="muted">${e(ROLLER[a.rol]?.ad || '')}</small></td><td class="m-tam">${e(a.islem)}</td></tr>`).join('') || '<tr><td colspan="3" class="bos">Henüz kayıt yok.</td></tr>';
  ciz2(''); $('#aQ').oninput = ev => ciz2(ev.target.value.toLocaleLowerCase('tr'));
}
function copS(){
  const L = [];
  db.projeler.forEach(p => {
    if(p.silindi) L.push({ tur: 'proje', ad: p.ad, p, n: p, z: p.silindi });
    else { (p.daireler || []).filter(x => x.silindi).forEach(n => L.push({ tur: 'daire', ad: 'Daire ' + n.no, p, n, z: n.silindi }));
      (p.gorseller || []).filter(x => x.silindi).forEach(n => L.push({ tur: 'gorsel', ad: 'Görsel · ' + (n.aciklama || ''), p, n, z: n.silindi }));
      (p.gunluk || []).filter(x => x.silindi).forEach(n => L.push({ tur: 'gunluk', ad: 'Şantiye · ' + n.baslik, p, n, z: n.silindi })); }
  });
  L.sort((a, b) => b.z.localeCompare(a.z));
  $('#sayfa').innerHTML = `<div class="bas"><div><h1>Çöp kutusu</h1><div class="alt-b">Silinenler sitede görünmez. Geri yükleyebilir ya da kalıcı silebilirsiniz.</div></div></div>
  <div class="tablo"><table class="t kartla"><thead><tr><th>Ne</th><th>Proje</th><th>Silinme</th><th></th></tr></thead><tbody>
  ${L.map((x, i) => `<tr><td class="m-tam"><b>${e(x.ad)}</b></td><td>${e(x.p.ad)}</td><td class="muted">${zamanS(x.z)}</td><td class="sag m-tam"><button class="b k" data-g="${i}">Geri yükle</button> <button class="b k t sil" data-k="${i}">Kalıcı sil</button></td></tr>`).join('') || '<tr><td colspan="4" class="bos">Çöp kutusu boş.</td></tr>'}</tbody></table></div>`;
  const kayitTuru = x => x.tur === 'gorsel' ? 'proje' : x.tur;
  $$('[data-g]').forEach(b => b.onclick = async () => { const x = L[+b.dataset.g]; x.n.silindi = null; await kaydet(kayitTuru(x), x.tur === 'gorsel' ? x.p : x.n, x.p.slug, `${x.p.ad}: ${x.ad} geri yüklendi`); copS(); });
  $$('[data-k]').forEach(b => b.onclick = () => { const x = L[+b.dataset.k];
    onayla(`"${x.ad}" kalıcı olarak silinsin mi? Bu işlem geri alınamaz.`, async () => {
      if(x.tur === 'proje') db.projeler.splice(db.projeler.indexOf(x.p), 1);
      else { const k = { daire: 'daireler', gorsel: 'gorseller', gunluk: 'gunluk' }[x.tur]; x.p[k].splice(x.p[k].indexOf(x.n), 1); }
      try{ await Depo.kaliciSil(x.tur, x.n, x.p.slug); if(x.tur === 'gorsel') await Depo.kaydet('proje', x.p, x.p.slug); }catch(err){ bildir('Silinemedi: ' + err.message); return; }
      await kaydet('denetim-yok', null, null, `${x.p.ad}: ${x.ad} kalıcı silindi`, true); copS(); }, 'Kalıcı sil'); });
}
function ayarlarS(){
  const yz = yazar('ayarlar');
  $('#sayfa').innerHTML = `<div class="bas"><div><h1>Ayarlar</h1></div></div>
  <div style="display:grid;gap:16px;max-width:900px">
    <div class="kart"><h2>Bağlantı</h2>${Depo.mod === 'demo'
      ? `<p style="margin:0 0 10px"><span class="cip c-Opsiyonlu">Demo modu</span> Veriler bu tarayıcıda (IndexedDB) saklanıyor. Aynı tarayıcıda siteyi açınca değişiklikler hemen görünür; başka cihazlarda görünmez.</p>
         <div class="ipucu">Canlıya geçiş tek adım: Supabase projesi açılır, <code>panel/supabase-kurulum.sql</code> çalıştırılır, <code>assets/veri.js</code> içindeki iki satır (adres + anahtar) doldurulur. Ayrıntı: <code>panel/KURULUM-PANEL.md</code>.</div>`
      : `<p style="margin:0"><span class="cip c-Müsait">Canlı</span> ${e(V.BAGLANTI.supabase_url)}</p>${yz ? '<p><button class="b" id="iceAk">data/site.json içeriğini veritabanına aktar (ilk kurulum)</button></p>' : ''}`}
      <p style="font-size:12.5px;color:var(--muted);margin:10px 0 0">Hafif paket: Google E-Tablo ile yalnızca stok yönetimi isteyen firmada <code>STOK_URL</code> doldurulur; o projede stok E-Tablo'dan okunur (panel/KURULUM.md).</p></div>
    <div class="kart"><h2>Kullanıcılar</h2><div class="tablo"><table class="t"><thead><tr><th>Ad</th><th>E-posta</th><th>Rol</th></tr></thead><tbody>
      ${db.kullanicilar.map(u => `<tr data-id="${e(u.id)}"><td><b>${e(u.ad)}</b></td><td class="muted">${e(u.eposta || '')}</td><td>${yz && u.id !== ben.id ? `<select class="i" data-rol style="width:auto;padding:6px 8px">${Object.entries(ROLLER).map(([k, r]) => `<option value="${k}" ${u.rol === k ? 'selected' : ''}>${r.ad}</option>`).join('')}</select>` : e(ROLLER[u.rol]?.ad || u.rol)}</td></tr>`).join('')}</tbody></table></div>
      <p style="font-size:12.5px;color:var(--muted)">${Depo.mod === 'demo' ? 'Canlıda yeni kullanıcı Supabase > Authentication > Add user ile eklenir; rolü buradan seçilir.' : 'Yeni kullanıcı: Supabase > Authentication > Add user. İlk girişten sonra rolünü buradan seçin.'}</p></div>
    <div class="kart"><h2>Roller ve yetkiler</h2><div class="tablo"><table class="t"><thead><tr><th>Modül</th>${Object.values(ROLLER).map(r => `<th>${r.ad}</th>`).join('')}</tr></thead><tbody>
      ${MODULLER.map(([m, t]) => `<tr><td>${t}</td>${Object.values(ROLLER).map(r => `<td>${{ yaz: 'Ekle / düzenle / sil', durum: 'Durum değiştirir', oku: 'Görür', yok: '<span class="muted">—</span>' }[r.y[m]]}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
      <p style="font-size:12.5px;color:var(--muted)">Canlıda bu kurallar sunucuda (satır düzeyi güvenlik) uygulanır; panelde gizlemek tek başına güvenlik sayılmaz.</p></div>
    ${yz ? `<div class="kart"><h2>Veri</h2><div class="arac"><button class="b" id="jInd">Site verisini indir (site.json)</button>${Depo.mod === 'demo' ? '<button class="b sil" id="sifirla">Demo verisini sıfırla</button>' : ''}</div>
      <p style="font-size:12.5px;color:var(--muted)">site.json yedek ve statik yayın içindir; müşteri talepleri ve denetim kaydı bu dosyaya yazılmaz.${Depo.mod === 'demo' ? ' Demo modunda yüklenen görseller tarayıcıda kalır, dosyaya girmez.' : ''}</p></div>` : ''}
  </div>`;
  $$('[data-rol]').forEach(s => s.onchange = async () => { const u = db.kullanicilar.find(x => x.id === s.closest('tr').dataset.id); u.rol = s.value; await Depo.rolDegistir(u);
    await kaydet('denetim-yok', null, null, `${u.ad} rolü: ${ROLLER[u.rol].ad}`); });
  $('#jInd') && ($('#jInd').onclick = () => { const out = { surum: 1, guncellendi: new Date().toISOString(), projeler: canlilar(db.projeler).map(p => Object.assign({}, p, {
    gorseller: canlilar(p.gorseller), daireler: canlilar(p.daireler), gunluk: canlilar(p.gunluk) })) };
    indir('site.json', JSON.stringify(out, null, 1), 'application/json'); });
  $('#sifirla') && ($('#sifirla').onclick = () => onayla('Demo verisi sıfırlansın mı? Paneldeki tüm değişiklikler silinir ve data/site.json yeniden yüklenir.', async () => { await Depo.sifirla(); location.reload(); }, 'Sıfırla'));
  $('#iceAk') && ($('#iceAk').onclick = async () => { try{ await Depo.iceAktar(); bildir('Aktarıldı'); db = await Depo.yukle(); }catch(err){ bildir('Aktarılamadı: ' + err.message); } });
}

/* denetim-yok: yalnızca denetim kaydı yazılır (demo: tüm veri tek kayıtta tutulduğu için yine kaydedilir) */
const _kaydet = Depo.kaydet; Depo.kaydet = (t, n, s) => t === 'denetim-yok' ? (Depo.mod === 'demo' ? _kaydet(t) : Promise.resolve()) : _kaydet(t, n, s);

basla();
})();

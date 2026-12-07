/* Atlas Yapı · veri katmanı (site + yönetim paneli ortak)
   Tek kaynak: projeler, görseller, daire tipleri, daireler (stok), şantiye günlüğü.
   ┌ CANLI MOD: BAGLANTI doluysa veri Supabase'ten okunur (panel/KURULUM-PANEL.md).
   └ DEMO MOD:  boşsa data/site.json okunur; panel bu tarayıcıda açıldıysa onun kaydettiği
                veri (IndexedDB) kullanılır. Böylece panelde yapılan değişiklik aynı tarayıcıda
                sitede hemen görünür. */
(function(){
  const BAGLANTI = {
    supabase_url: '',      // ör. https://abcd1234.supabase.co
    supabase_anahtar: ''   // Project Settings > API > anon public key (gizli değildir; güvenlik RLS ile)
  };
  const canli = !!(BAGLANTI.supabase_url && BAGLANTI.supabase_anahtar);
  const base = () => (document.body && document.body.dataset.base) || './';

  /* ---------- IndexedDB (demo) ---------- */
  let _db;
  function idb(){
    if(_db) return _db;
    _db = new Promise((res, rej)=>{
      if(!('indexedDB' in window)) return rej(new Error('IndexedDB yok'));
      const r = indexedDB.open('atlas-panel', 1);
      r.onupgradeneeded = () => { const d = r.result; d.createObjectStore('kv'); d.createObjectStore('gorsel'); };
      r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error);
    });
    return _db;
  }
  async function al(store, key){
    const d = await idb();
    return new Promise((res, rej)=>{ const q = d.transaction(store).objectStore(store).get(key); q.onsuccess = () => res(q.result); q.onerror = () => rej(q.error); });
  }
  async function yaz(store, key, val){
    const d = await idb();
    return new Promise((res, rej)=>{ const t = d.transaction(store, 'readwrite'); t.objectStore(store).put(val, key); t.oncomplete = () => res(); t.onerror = () => rej(t.error); });
  }
  async function sil(store, key){
    const d = await idb();
    return new Promise((res, rej)=>{ const t = d.transaction(store, 'readwrite'); t.objectStore(store).delete(key); t.oncomplete = () => res(); t.onerror = () => rej(t.error); });
  }

  /* ---------- Görsel adresleri ---------- */
  const blobURL = {};
  async function coz(src){
    if(!src) return '';
    if(src.startsWith('idb:')){
      if(blobURL[src]) return blobURL[src];
      try{ const b = await al('gorsel', src.slice(4)); if(b) return (blobURL[src] = URL.createObjectURL(b)); }catch(e){}
      return '';
    }
    if(/^(https?:|blob:|data:)/.test(src)) return src;
    return base() + src;
  }

  /* ---------- Supabase REST (site tarafı, kütüphanesiz) ---------- */
  function rest(path, opt){
    opt = opt || {};
    return fetch(BAGLANTI.supabase_url + '/rest/v1/' + path, Object.assign({}, opt, {
      headers: Object.assign({ apikey: BAGLANTI.supabase_anahtar, Authorization: 'Bearer ' + BAGLANTI.supabase_anahtar, 'Content-Type': 'application/json' }, opt.headers || {})
    }));
  }
  function satirdanProje(r){
    return Object.assign({}, r.veri || {}, { slug: r.slug, sira: r.sira, yayinda: r.yayinda, silindi: r.silindi || null,
      daireler: (r.daireler || []), gunluk: (r.gunluk || []) });
  }

  /* ---------- Okuma ---------- */
  async function hamVeri(){
    if(canli){
      const r = await rest('projeler?select=*,daireler(id,no,blok,kat,tip,net,brut,cephe,nitelik,durum,fiyat),gunluk(*)&order=sira'); // alıcı/emlakçı ziyaretçiye kapalı (RLS + sütun izni)
      if(!r.ok) throw new Error('Supabase okunamadı: ' + r.status);
      return { projeler: (await r.json()).map(satirdanProje) };
    }
    let db = null;
    try{ db = await al('kv', 'db'); }catch(e){}
    if(db && db.panel) return db;
    const r = await fetch(base() + 'data/site.json', { cache: 'no-cache' });
    return r.json();
  }

  let _site;
  /* Sitede gösterilecek projeler: yayında, silinmemiş; görseller çözülmüş */
  function siteVerisi(){
    if(_site) return _site;
    _site = (async () => {
      const db = await hamVeri();
      const out = [];
      for(const p0 of db.projeler){
        if(!p0.yayinda || p0.silindi) continue;
        const p = Object.assign({}, p0);
        p.gorseller = (p.gorseller || []).filter(g => !g.silindi);
        for(const g of p.gorseller) g.url = await coz(g.src);
        p.daireler = (p.daireler || []).filter(d => !d.silindi);
        p.gunluk = (p.gunluk || []).filter(g => !g.silindi).sort((a, b) => a.tarih.localeCompare(b.tarih));
        for(const g of p.gunluk) g.url = await coz(g.foto);
        out.push(p);
      }
      return out;
    })();
    return _site;
  }

  /* ---------- Yardımcılar ---------- */
  const DURUM = { satista: 'Satışta', teslim: 'Teslim edildi', yakinda: 'Yakında' };
  const SEKME = { satista: 'devam', teslim: 'tamam', yakinda: 'yakin' };
  const kapak = p => (p.gorseller || []).find(g => g.kapak) || (p.gorseller || [])[0] || null;
  const ilerleme = p => { const g = p.gunluk || []; return g.length ? g[g.length - 1].yuzde : null; };
  const link = p => base() + (p.sayfa || ('projeler/proje.html?p=' + encodeURIComponent(p.slug)));
  const musait = p => (p.daireler || []).filter(d => d.durum === 'Müsait').length;
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  /* Başlıklarda yalnızca <br> serbest */
  const br = s => esc(s).replace(/&lt;br\s*\/?&gt;/gi, '<br>').replace(/\n/g, '<br>');
  const tl = n => '₺' + Number(n || 0).toLocaleString('tr-TR');
  const uid = p => (p || '') + Date.now().toString(36) + Math.random().toString(36).slice(2, 7);

  /* ---------- Talep kaydı (site formları) ---------- */
  async function talepEkle(t){
    const kayit = Object.assign({ id: uid('t'), zaman: new Date().toISOString(), durum: 'Yeni', danisman: '', notlar: '',
      kaynak: new URLSearchParams(location.search).get('utm_source') || (document.referrer ? new URL(document.referrer).hostname : 'doğrudan') }, t);
    try{
      if(canli){
        await rest('talepler', { method: 'POST', headers: { Prefer: 'return=minimal' }, body: JSON.stringify(kayit) });
        return;
      }
      const db = await al('kv', 'db');
      if(db && db.panel){ db.talepler = db.talepler || []; db.talepler.unshift(kayit); await yaz('kv', 'db', db); }
      else { const k = (await al('kv', 'bekleyen-talepler')) || []; k.unshift(kayit); await yaz('kv', 'bekleyen-talepler', k); }
    }catch(e){}
  }

  window.AtlasVeri = { BAGLANTI, canli, base, siteVerisi, coz, kapak, ilerleme, link, musait, esc, br, tl, uid, talepEkle,
    DURUM, SEKME, rest, _idb: { al, yaz, sil } };
})();

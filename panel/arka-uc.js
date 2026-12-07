/* Atlas Yapı yönetim paneli · arka uç adaptörü
   Panel yalnızca bu arayüzü kullanır; demo ile canlı arasında geçiş assets/veri.js > BAGLANTI'yı doldurmaktır.
   DEMO : veri bu tarayıcının IndexedDB'sinde (atlas-panel). Roller yalnızca arayüzde uygulanır.
   CANLI: Supabase (Auth + Postgres + Storage). Roller ve yetkiler sunucuda RLS ile uygulanır (panel/supabase-kurulum.sql). */
window.Depo = (function(){
  const V = AtlasVeri, I = V._idb;
  const mod = V.canli ? 'canli' : 'demo';

  /* ---------- ortak: görseli küçült (en uzun kenar 2000 px, webp) ---------- */
  async function kucult(file, max){
    max = max || 2000;
    try{
      const bmp = await createImageBitmap(file);
      const k = Math.min(1, max / Math.max(bmp.width, bmp.height));
      const c = document.createElement('canvas'); c.width = Math.round(bmp.width * k); c.height = Math.round(bmp.height * k);
      c.getContext('2d').drawImage(bmp, 0, 0, c.width, c.height);
      const b = await new Promise(r => c.toBlob(r, 'image/webp', 0.84));
      return b || file;
    }catch(e){ return file; }
  }

  /* ================= DEMO ================= */
  const DEMO_KULLANICILAR = [
    { id: 'u1', ad: 'Ayşe Yılmaz', rol: 'yonetici', eposta: 'yonetici@atlasyapi.example' },
    { id: 'u2', ad: 'Mert Kaya', rol: 'satis', eposta: 'mert@atlasyapi.example' },
    { id: 'u3', ad: 'Elif Demir', rol: 'satis', eposta: 'elif@atlasyapi.example' }
  ];
  function ornekTalepler(){
    const g = (gun, saat) => { const d = new Date(); d.setDate(d.getDate() - gun); d.setHours(saat, 12, 0, 0); return d.toISOString(); };
    const t = (gun, saat, ad, tel, proje, daire, kanal, kaynak, mesaj, durum, danisman) => ({ id: V.uid('t'), zaman: g(gun, saat), ad, tel, proje, daire, kanal, kaynak, mesaj, durum, danisman, notlar: '', ornek: true });
    return [
      t(0, 10, 'Zeynep Arslan', '0532 000 00 01', 'ladin-tepe', 'B-42', 'whatsapp', 'instagram', '3+1 · %30 peşinat, 24 ay', 'Yeni', ''),
      t(0, 9, 'Hakan Çelik', '0533 000 00 02', 'ladin-tepe', '', 'form', 'google', 'Hafta sonu · Üst kat 2+1', 'Yeni', ''),
      t(1, 16, 'Selin Aydın', '0535 000 00 03', 'kartepe-vadi', '', 'form', 'doğrudan', 'Ön talep listesi', 'Arandı', 'Mert Kaya'),
      t(2, 14, 'Murat Öztürk', '0542 000 00 04', 'ladin-tepe', 'B-23', 'form', 'meta-reklam', 'Hafta içi', 'Randevu', 'Elif Demir'),
      t(4, 11, 'Derya Koç', '0544 000 00 05', 'ladin-tepe', 'B-31', 'whatsapp', 'instagram', '2+1 · %50 peşinat, 12 ay', 'Satış', 'Mert Kaya'),
      t(6, 18, 'Emre Şahin', '0555 000 00 06', 'ladin-tepe', '', 'form', 'google', 'Fiyat listesi', 'Olumsuz', 'Elif Demir')
    ];
  }
  async function demoYukle(){
    let db = await I.al('kv', 'db');
    if(!db || !db.panel){
      db = await (await fetch(V.base() + 'data/site.json', { cache: 'no-cache' })).json();
      Object.assign(db, { panel: true, talepler: ornekTalepler(), denetim: [], kullanicilar: DEMO_KULLANICILAR });
      await I.yaz('kv', 'db', db);
    }
    const bek = await I.al('kv', 'bekleyen-talepler');   // panel açılmadan önce siteden gelen talepler
    if(bek && bek.length){ db.talepler = bek.concat(db.talepler || []); await I.yaz('kv', 'db', db); await I.sil('kv', 'bekleyen-talepler'); }
    return db;
  }
  let demoDb = null;
  const demo = {
    async oturum(){ try{ return JSON.parse(sessionStorage.getItem('atlas-oturum')); }catch(e){ return null; } },
    async demoGiris(id){ const db = demoDb || await demoYukle(); const u = db.kullanicilar.find(k => k.id === id); sessionStorage.setItem('atlas-oturum', JSON.stringify(u)); return u; },
    async cikis(){ sessionStorage.removeItem('atlas-oturum'); },
    async yukle(){ demoDb = await demoYukle(); return demoDb; },
    async kaydet(){ demoDb.guncellendi = new Date().toISOString(); await I.yaz('kv', 'db', demoDb); },
    async kaliciSil(tur, nesne){ if(tur === 'gorsel' && nesne.src && nesne.src.startsWith('idb:')) await I.sil('gorsel', nesne.src.slice(4)); await I.yaz('kv', 'db', demoDb); },
    async gorselYukle(file){ const b = await kucult(file); const id = V.uid('img'); await I.yaz('gorsel', id, b); return 'idb:' + id; },
    async sifirla(){ await I.sil('kv', 'db'); demoDb = null; },
    async rolDegistir(){ await I.yaz('kv', 'db', demoDb); }
  };

  /* ================= CANLI (Supabase) ================= */
  let sb = null, canliDb = null;
  async function istemci(){
    if(sb) return sb;
    const m = await import('https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/+esm');
    sb = m.createClient(V.BAGLANTI.supabase_url, V.BAGLANTI.supabase_anahtar);
    return sb;
  }
  const hata = r => { if(r.error) throw new Error(r.error.message); return r.data; };
  const PROJE_SUTUN = ['slug', 'sira', 'yayinda', 'silindi', 'daireler', 'gunluk'];
  const projeSatiri = p => { const veri = {}; Object.keys(p).forEach(k => { if(!PROJE_SUTUN.includes(k)) veri[k] = p[k]; });
    return { slug: p.slug, sira: p.sira || 0, yayinda: !!p.yayinda, silindi: p.silindi || null, veri }; };
  const canli = {
    async oturum(){
      const c = await istemci(); const s = hata(await c.auth.getSession()).session; if(!s) return null;
      const pr = hata(await c.from('profiller').select('*').eq('id', s.user.id).maybeSingle());
      return { id: s.user.id, eposta: s.user.email, ad: (pr && pr.ad) || s.user.email, rol: (pr && pr.rol) || 'satis' };
    },
    async giris(eposta, sifre){ const c = await istemci(); hata(await c.auth.signInWithPassword({ email: eposta, password: sifre })); return canli.oturum(); },
    async cikis(){ const c = await istemci(); await c.auth.signOut(); },
    async yukle(){
      const c = await istemci();
      const ps = hata(await c.from('projeler').select('*, daireler(*), gunluk(*)').order('sira'));
      const talepler = hata(await c.from('talepler').select('*').order('zaman', { ascending: false }).limit(1000));
      const denetim = hata(await c.from('denetim').select('*').order('zaman', { ascending: false }).limit(500));
      const kullanicilar = hata(await c.from('profiller').select('*'));
      canliDb = { projeler: ps.map(r => Object.assign({}, r.veri || {}, { slug: r.slug, sira: r.sira, yayinda: r.yayinda, silindi: r.silindi, daireler: r.daireler || [], gunluk: r.gunluk || [] })),
        talepler, denetim, kullanicilar };
      return canliDb;
    },
    async kaydet(tur, n, slug){
      const c = await istemci();
      if(tur === 'proje') hata(await c.from('projeler').upsert(projeSatiri(n)));
      else if(tur === 'daire') hata(await c.from('daireler').upsert(Object.assign({}, n, { proje: slug })));
      else if(tur === 'gunluk') hata(await c.from('gunluk').upsert(Object.assign({}, n, { proje: slug })));
      else if(tur === 'talep') hata(await c.from('talepler').update({ durum: n.durum, danisman: n.danisman, notlar: n.notlar }).eq('id', n.id));
      else if(tur === 'denetim') hata(await c.from('denetim').insert(n));
      else if(tur === 'siralama') hata(await c.from('projeler').upsert(canliDb.projeler.map(projeSatiri)));
    },
    async kaliciSil(tur, n){
      const c = await istemci();
      if(tur === 'proje') hata(await c.from('projeler').delete().eq('slug', n.slug));
      else if(tur === 'daire') hata(await c.from('daireler').delete().eq('id', n.id));
      else if(tur === 'gunluk') hata(await c.from('gunluk').delete().eq('id', n.id));
      // görsel: proje kaydıyla birlikte silinir (gorseller proje.veri içinde); dosya depoda kalır, ayda bir temizlenir
    },
    async gorselYukle(file, slug){
      const c = await istemci(); const b = await kucult(file);
      const yol = (slug || 'genel') + '/' + V.uid('') + '.webp';
      hata(await c.storage.from('gorseller').upload(yol, b, { contentType: 'image/webp', upsert: false }));
      return c.storage.from('gorseller').getPublicUrl(yol).data.publicUrl;
    },
    async rolDegistir(u){ const c = await istemci(); hata(await c.from('profiller').update({ rol: u.rol }).eq('id', u.id)); },
    /* İlk kurulum: data/site.json içeriğini canlı veritabanına aktarır (yalnızca yönetici) */
    async iceAktar(){
      const c = await istemci();
      const db = await (await fetch(V.base() + 'data/site.json', { cache: 'no-cache' })).json();
      for(const [i, p] of db.projeler.entries()){
        p.sira = i; hata(await c.from('projeler').upsert(projeSatiri(p)));
        if(p.daireler.length) hata(await c.from('daireler').upsert(p.daireler.map(d => Object.assign({}, d, { proje: p.slug }))));
        if(p.gunluk.length) hata(await c.from('gunluk').upsert(p.gunluk.map(g => Object.assign({}, g, { proje: p.slug }))));
      }
    }
  };

  return Object.assign({ mod }, mod === 'canli' ? canli : demo);
})();

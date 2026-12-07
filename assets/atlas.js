/* Atlas Yapı · ortak header / menü / çekmece / footer
   <body data-base="./" | "../../"  data-page="home|proje">  ·  <div id="atlas-header"></div> ... <div id="atlas-footer"></div> */
(function(){
  const B = document.body.dataset.base || './';
  const page = document.body.dataset.page || 'home';
  const H = B + 'index.html';
  const LT = B + 'projeler/ladin-tepe/index.html';
  const mark = `<svg viewBox="0 0 40 40" aria-hidden="true"><rect x=".75" y=".75" width="38.5" height="38.5" rx="9" fill="none" stroke="currentColor" stroke-opacity=".45" stroke-width="1.5"/><path d="M9 31 L20 8 L31 31" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linejoin="round"/><path d="M13.6 22.5h12.8M11.4 27h17.2" stroke="#d4b27a" stroke-width="2.2"/></svg>`;
  const brand = `<a class="brand" href="${H}" aria-label="Atlas Yapı ana sayfa">${mark}<span class="bt"><b>ATLAS</b><small>YAPI · 1998</small></span></a>`;
  const chev = `<svg viewBox="0 0 10 10"><path d="M1.5 3.5 5 7l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>`;
  const PR = B + 'projeler/';
  const links = [
    ['Ladin Tepe Evleri','Satışta · Başiskele', LT],
    ['Körfez Konakları','Teslim edildi 2023 · Gölcük', PR+'korfez-konaklari/index.html'],
    ['Sahil Park Evleri','Teslim edildi 2020 · İzmit', PR+'sahil-park/index.html'],
    ['Kartepe Vadi','Yakında · ön talep açık', PR+'kartepe-vadi/index.html']
  ];
  const ddList = links.map(([t,s,u])=>`<a href="${u}"><b>${t}</b><span>${s}</span></a>`).join('') + `<a class="dd-all" href="${H}#projeler"><b>Tüm projeler →</b></a>`;
  const header = `
  <header class="nav" id="nav">
    ${brand}
    <nav class="menu" aria-label="Ana menü">
      <div class="dd" id="dd"><button aria-expanded="false" aria-haspopup="true" id="ddBtn">Projeler ${chev}</button>
        <div class="dd-panel" role="menu"><div class="dd-list">${ddList}</div>
          <a class="dd-feat" href="${LT}"><img src="${B}ai/lt-ai-facade-b.webp" alt="" loading="lazy"><em>Satışta · Başiskele</em><strong>Ladin Tepe Evleri</strong></a></div></div>
      <a href="${H}#kurumsal">Kurumsal</a>
      <a href="${H}#satis-ofisi">Satış ofisi</a>
      <a href="${H}#iletisim">İletişim</a>
    </nav>
    <a class="pill fill cta" href="${page==='proje' ? '#iletisim' : H+'#iletisim'}">Randevu al</a>
    <button class="burger" id="burger" aria-label="Menüyü aç"><i></i></button>
  </header>
  <div class="drawer" id="drawer" aria-hidden="true">
    <div class="dtop">${brand}<button class="x" id="drawerX" aria-label="Menüyü kapat">×</button></div>
    <a class="big" href="${H}#projeler">Projeler</a>
    <div class="sub" id="drawerSub">${links.map(([t,,u])=>`<a href="${u}">${t}</a>`).join('')}</div>
    <a class="big" href="${H}#kurumsal">Kurumsal</a>
    <a class="big" href="${H}#satis-ofisi">Satış ofisi</a>
    <a class="big" href="${H}#iletisim">İletişim</a>
    <a class="btn brass" href="${page==='proje' ? '#iletisim' : H+'#iletisim'}">Randevu al</a>
  </div>`;
  const footer = `
  <footer class="foot"><div class="wrap">
    <div class="foot-grid">
      <div>${brand}<p style="max-width:300px;opacity:.75;margin:0">Kocaeli'de konut ve karma kullanım projeleri geliştiren, kendi şantiyesini yöneten yapı firması.</p></div>
      <div id="ftProj"><h5>Projeler</h5><a href="${LT}">Ladin Tepe Evleri</a><a href="${PR}korfez-konaklari/index.html">Körfez Konakları</a><a href="${PR}sahil-park/index.html">Sahil Park Evleri</a><a href="${PR}kartepe-vadi/index.html">Kartepe Vadi</a></div>
      <div><h5>Kurumsal</h5><a href="${H}#kurumsal">Hakkımızda</a><a href="${H}#kurumsal">Kalite ve güvence</a><a href="${H}#satis-ofisi">Satış ofisi</a></div>
      <div><h5>İletişim</h5><a href="tel:+902620000000">0 (262) 000 00 00</a><a href="${H}#iletisim">Randevu formu</a><span style="display:block;opacity:.6;padding:4px 0">Başiskele / Kocaeli</span></div>
    </div>
    <div class="foot-base"><span>© 2026 Atlas Yapı</span><span>Örnek konsept çalışmasıdır; marka, projeler ve rakamlar kurgusaldır. Görseller temsilidir. Tasarım: Vetrina Studio</span></div>
  </div></footer>`;
  /* ÖLÇÜM · gerçek müşteride kimlikler yazılır; boşken olaylar yalnızca dataLayer'a düşer (GTM ile de okunur).
     Olaylar: lead, daire_goruntule, odeme_hesapla, daire_paylas, gece_gorunum, whatsapp_tikla, tel_tikla */
  const OLCUM = { ga4:'', pixel:'' };
  window.dataLayer = window.dataLayer || [];
  if(OLCUM.ga4){
    const s=document.createElement('script'); s.async=true; s.src='https://www.googletagmanager.com/gtag/js?id='+OLCUM.ga4; document.head.appendChild(s);
    window.gtag=function(){dataLayer.push(arguments);}; gtag('js',new Date()); gtag('config',OLCUM.ga4);
  }
  if(OLCUM.pixel){
    !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
    fbq('init',OLCUM.pixel); fbq('track','PageView');
  }
  window.track = function(name, p){
    p = p || {};
    try{
      dataLayer.push(Object.assign({event:name}, p));
      if(window.gtag && OLCUM.ga4) gtag('event', name, p);
      if(window.fbq && OLCUM.pixel){ if(name==='lead') fbq('track','Lead',p); else if(name==='daire_goruntule') fbq('track','ViewContent',{content_ids:[p.daire],content_type:'product'}); else fbq('trackCustom',name,p); }
    }catch(e){}
  };
  document.addEventListener('click', e=>{
    const a=e.target.closest && e.target.closest('a[href^="tel:"],a[href*="wa.me"]'); if(!a) return;
    track(a.href.startsWith('tel:')?'tel_tikla':'whatsapp_tikla',{yer:location.pathname});
  });

  /* Vetrina demo şeridi: örnek siteyi gezen firmaya "bunu bize yapın" kapısı */
  try{
    if(!sessionStorage.getItem('vtrHide')){
      const v=document.createElement('div'); v.className='vtr';
      v.innerHTML=`<span class="vtr-dot"></span><span class="vtr-t"><b>Örnek çalışma</b> · Projeniz için bu sanal satış ofisini kuralım</span><a href="https://vetrina-studyo-tr.netlify.app/?utm_source=atlas-demo&utm_medium=serit" target="_blank" rel="noopener">Vetrina Studio →</a><button aria-label="Kapat">×</button>`;
      v.querySelector('button').onclick=()=>{v.remove();try{sessionStorage.setItem('vtrHide','1')}catch(e){}};
      document.body.appendChild(v);
    }
  }catch(e){}
  const hs = document.getElementById('atlas-header'); if(hs) hs.outerHTML = header;
  const fs = document.getElementById('atlas-footer'); if(fs) fs.outerHTML = footer;

  // açılır menü: masaüstünde hover + tık, klavye
  const dd = document.getElementById('dd'), ddBtn = document.getElementById('ddBtn');
  let t;
  const setDD = o => { dd.classList.toggle('open', o); ddBtn.setAttribute('aria-expanded', o); };
  if(matchMedia('(hover:hover)').matches){
    dd.addEventListener('mouseenter', ()=>{ clearTimeout(t); setDD(true); });
    dd.addEventListener('mouseleave', ()=>{ t = setTimeout(()=>setDD(false), 180); });
  }
  ddBtn.addEventListener('click', e=>{ e.stopPropagation(); setDD(!dd.classList.contains('open')); });
  document.addEventListener('click', e=>{ if(!dd.contains(e.target)) setDD(false); });
  addEventListener('keydown', e=>{ if(e.key==='Escape'){ setDD(false); closeDrawer(); } });
  // çekmece
  const drawer = document.getElementById('drawer');
  const openDrawer = ()=>{ drawer.classList.add('open'); drawer.setAttribute('aria-hidden','false'); document.body.style.overflow='hidden'; };
  function closeDrawer(){ drawer.classList.remove('open'); drawer.setAttribute('aria-hidden','true'); document.body.style.overflow=''; }
  document.getElementById('burger').onclick = openDrawer;
  document.getElementById('drawerX').onclick = closeDrawer;
  drawer.querySelectorAll('a').forEach(a=>a.addEventListener('click', closeDrawer));
  // proje sekmesi linkleri (ana sayfadaysa sekmeyi çevir)
  document.querySelectorAll('[data-tab]').forEach(a=>a.addEventListener('click', ()=>{
    try{ sessionStorage.setItem('atlasTab', a.dataset.tab); }catch(e){}
    window.dispatchEvent(new CustomEvent('atlas:tab', {detail:a.dataset.tab}));
    setDD(false);
  }));
  // header zemini: data-solid="auto" ise ilk ekran geçilince
  const nav = document.getElementById('nav');
  if(document.body.dataset.solid === 'auto'){
    const f = ()=> nav.classList.toggle('solid', scrollY > innerHeight*.75);
    addEventListener('scroll', f, {passive:true}); f();
  }
  if(document.body.dataset.solid === 'always') nav.classList.add('solid');
  // reveal
  const io = new IntersectionObserver(es=>es.forEach(en=>{ if(en.isIntersecting){ en.target.classList.add('in'); io.unobserve(en.target); } }), {threshold:.12});
  document.querySelectorAll('.reveal').forEach(el=>io.observe(el));
  window.atlasReveal = root => (root||document).querySelectorAll('.reveal:not(.in)').forEach(el=>io.observe(el));

  // menü, çekmece ve footer proje listesi: veri katmanından (panelde eklenen proje otomatik görünür)
  if(window.AtlasVeri) AtlasVeri.siteVerisi().then(ps=>{
    const V=AtlasVeri, e=V.esc, kd=p=>`${(p.durum_metni||V.DURUM[p.durum]||'').split(' · ')[0]} · ${(p.konum||'').split(' · ')[0]}`;
    const ddl=document.querySelector('.dd-list');
    if(ddl) ddl.innerHTML = ps.map(p=>`<a href="${V.link(p)}"><b>${e(p.ad)}</b><span>${e(kd(p))}</span></a>`).join('') + `<a class="dd-all" href="${H}#projeler"><b>Tüm projeler →</b></a>`;
    const f=ps.find(p=>p.durum==='satista')||ps[0], df=document.querySelector('.dd-feat');
    if(f&&df){ df.href=V.link(f); const k=(f.gorseller.find(g=>g.kat==='dis'&&!g.kapak)||V.kapak(f)); if(k) df.querySelector('img').src=k.url; df.querySelector('em').textContent=kd(f); df.querySelector('strong').textContent=f.ad; }
    const ds=document.getElementById('drawerSub'); if(ds) ds.innerHTML=ps.map(p=>`<a href="${V.link(p)}">${e(p.ad)}</a>`).join('');
    ds && ds.querySelectorAll('a').forEach(a=>a.addEventListener('click', closeDrawer));
    const ft=document.getElementById('ftProj'); if(ft) ft.innerHTML='<h5>Projeler</h5>'+ps.map(p=>`<a href="${V.link(p)}">${e(p.ad)}</a>`).join('');
  }).catch(()=>{});
})();

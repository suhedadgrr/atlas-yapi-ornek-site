# Yönetim paneli · mimari karar ve kurulum

Adres: `/panel/` (canlıda https://suhedadgrr.github.io/atlas-yapi-ornek-site/panel/). Firma kodla uğraşmadan proje, görsel, daire tipi, daire/stok, fiyat, şantiye günlüğü ve müşteri taleplerini yönetir.

## Mimari karar (2026-12-07)
**Seçilen yol: statik site + tek veri kaynağı + Supabase.**
- Site GitHub Pages'te statik kalır. Bütün proje verisi tek yerde: `data/site.json` (demo) ya da Supabase (canlı). Ana sayfa kartları, Projeler menüsü, footer, sade proje sayfaları ve Ladin Tepe'nin stok/galeri/şantiye bölümü bu veriden çizilir (`assets/veri.js`, `assets/proje-sayfa.js`).
- Panel `/panel/` altında; arka ucu `panel/arka-uc.js` iki moddan birini kullanır:
  - **Demo:** veri tarayıcının IndexedDB'sinde. Satış görüşmesinde "paneli açın, daireyi Satıldı yapın, siteye bakın" gösterimi bununla yapılır; hesap gerekmez.
  - **Canlı:** Supabase ücretsiz katman (giriş + Postgres + görsel deposu + satır düzeyi güvenlik). Firma GitHub hesabı açmaz; e-posta ve şifreyle girer.
- Yeni proje panelde kaydedilince `projeler/proje.html?p=<slug>` adresinde sade şablonla hemen yayında. Paylaşım önizlemesi (OG) özel olsun isteniyorsa Vetrina `python projeler/_uret.py` ile klasörlü kabuk sayfa üretir (bakım işi).
- Ladin Tepe'nin özel sahneleri (drone inişi, 3D plan, odalar) kodda kalır; stok, fiyat, galeri ve şantiye günlüğü panelden gelir.
- **Hafif paket korunur:** yalnızca stok yönetmek isteyen firmada Google E-Tablo yolu (`STOK_URL`, `panel/KURULUM.md`) çalışmaya devam eder; doluysa o projede stok E-Tablo'dan okunur.

**Neden Decap CMS değil:** Decap içerikleri GitHub'a commit eder; firmanın GitHub hesabı (ya da Netlify Identity) gerekir, her değişiklik yeniden derleme bekler, daire durumu gibi gün içinde sık değişen veri ve müşteri talepleri (kişisel veri) için uygun değil. Supabase'te değişiklik anında sitede, talepler herkese açık depoya hiç girmez.

**Neden genişleyebilir:** tablolar `projeler.slug` anahtarına bağlı; ERP Faz 2 (maliyet, kasa, cari, çek, ortaklık, taksit) aynı veritabanına yeni tablolar olarak eklenir (`../erp-faz2-plan.md`). Daire tablosunda nitelik, alıcı, emlakçı, satış tarihi; proje künyesinde ada/parsel, inşaat ve arsa alanı şimdiden var. Roller modül modül tanımlı (`panel/panel.js` → `ROLLER`).

## Panelde ne var
- **Özet:** toplam/müsait/opsiyonlu/satılan daire, satış oranı, müsait stok değeri, yeni talep, proje bazında satış çubuğu ve inşaat ilerlemesi, son talepler, son işlemler.
- **Projeler:** yeni proje, künye ve sayfa metinleri, yayınla/yayından kaldır, sıralama, çöpe at.
- **Görseller:** sürükle-bırak yükleme (otomatik küçültülür, webp), bölüm (dış/iç/sosyal), açıklama, kapak, galeride geniş, sürükleyerek ya da ↑↓ ile sıra.
- **Daire tipleri**, **Daireler:** satır içinde durum ve fiyat değiştirme, "Kopyala" (aynı bilgilerle sıradaki numara), "Kaydet ve bir daha kopyala", alıcı/emlakçı/satış tarihi (sitede görünmez), Excel/CSV içe aktarma, fiyat listesi indirme.
- **Şantiye günlüğü:** tarih, % ilerleme, başlık, açıklama, fotoğraf; son giriş sitede ve ana sayfa kartında görünür.
- **Müşteriler:** siteden gelen form ve WhatsApp talepleri; durum (Yeni/Arandı/Randevu/Satış/Olumsuz), danışman, görüşme notu, CSV indirme.
- **Denetim kaydı** (silinemez), **Çöp kutusu** (geri yükle / kalıcı sil), **Ayarlar** (kullanıcılar, rol matrisi, veri indirme).
- Roller: **Yönetici** her şey; **Satış danışmanı** özet + daire durumu/alıcı + müşteriler (fiyatı görür, değiştiremez).

## Canlıya geçiş (Vetrina yapar, ~30 dk, kullanıcı onayıyla hesap açılır)
1. supabase.com'da firma adına ücretsiz proje aç (bölge: Frankfurt). Hesap firmanın e-postasıyla açılır; Vetrina davetli üye olur.
2. SQL Editor → `panel/supabase-kurulum.sql` içeriğini çalıştır.
3. Project Settings → API: Project URL ve `anon public` anahtarını `assets/veri.js` → `BAGLANTI` içine yaz (tek adım; anahtar gizli değildir, güvenlik RLS'tedir).
4. Authentication → Add user: firma yöneticisi (+ satış danışmanları). Yöneticinin rolü: SQL Editor'de `update profiller set rol='yonetici', ad='Ad Soyad' where id=(select id from auth.users where email='...');`
5. Yönetici olarak `/panel/` → Ayarlar → "data/site.json içeriğini veritabanına aktar".
6. Authentication → URL Configuration: Site URL olarak sitenin adresi. E-posta onayını kapatmak isteğe bağlı.
7. Test: panelde bir daireyi Satıldı yap → başka cihazdan sitede gri mi; siteden form gönder → Müşteriler'de mi; satış danışmanı ile fiyat değiştirmeyi dene → reddedilmeli.

Not: Supabase ücretsiz projeler 1 hafta hiç istek almazsa duraklatılır; site trafiği olduğu sürece sorun olmaz, yine de aylık bakımda kontrol edilir. Kalıcı müşteride Pro plan (aylık ücretli) maliyeti teklife yazılır.

## Demo nasıl gösterilir
`/panel/` → "Ayşe Yılmaz · Yönetici" → Daireler → bir daireyi Satıldı yap → aynı tarayıcıda siteyi yenile. Demo verisini temizlemek: Ayarlar → Demo verisini sıfırla.

## Bilinen sınırlar
- Demo modunda roller yalnızca arayüzde; gerçek yetki canlıda RLS ile.
- Demo modunda yüklenen görseller yalnızca o tarayıcıda; site.json'a girmez.
- Canlı mod (Supabase) kodu yazıldı ama gerçek hesapta denenmedi; ilk müşteride 7. adımdaki testler yapılmadan teslim edilmez.
- Proje sayfaları JavaScript ile çizilir; site noindex olduğu için sorun değil. Gerçek müşteride arama görünürlüğü istenirse `_uret.py` içeriği de önceden yazacak şekilde genişletilir.

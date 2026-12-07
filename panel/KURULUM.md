# Satış paneli (Google Sheet) · kurulum ve kullanım

> **Yeni (2026-12-07):** tam yönetim paneli `panel/` altında; ayrıntı `panel/KURULUM-PANEL.md`. Bu dosyadaki Google E-Tablo yolu "hafif paket" olarak geçerli.

Firma daire durumunu ve fiyatını bir Google E-Tablo'dan yönetir; site birkaç dakika içinde güncellenir. Siteden gelen talepler aynı dosyanın "Talepler" sayfasına düşer.

## Bir kerelik kurulum (Vetrina yapar, ~20 dk)
1. Firmanın Google hesabında yeni E-Tablo: **"<Proje> · Satış paneli"**.
2. **Stok** sayfası: `data/<proje>-stok.csv` içeriğini içe aktar (Dosya > İçe aktar > Yükle > "Geçerli sayfayı değiştir").
   - Firma yalnızca **durum** (Müsait / Opsiyonlu / Satıldı) ve **fiyat_tl** sütunlarını değiştirir. Diğer sütunlar plana bağlıdır; dokunulmaz.
   - durum sütununa Veri > Veri doğrulama > Açılır liste: Müsait, Opsiyonlu, Satıldı (yanlış yazımı önler).
   - Koşullu biçim: Satıldı = gri, Opsiyonlu = sarı, Müsait = yeşil.
3. Dosya > Paylaş > **Web'de yayınla** > sayfa: Stok, biçim: **CSV** > Yayınla. Çıkan bağlantıyı sitede `STOK_URL`'ye yaz.
   - Yayınlanan yalnızca Stok sayfasıdır; Talepler sayfası (müşteri verisi) asla yayınlanmaz.
4. Uzantılar > Apps Script > `panel/talep-kaydet.gs` kodunu yapıştır, `BILDIRIM_EPOSTA`'yı doldur > Dağıt > Yeni dağıtım > Web uygulaması: "Ben olarak çalıştır", erişim "Herkes" > adresi sitede `LEAD_URL`'ye yaz.
5. Ölçüm: firmanın GA4 ölçüm kimliği ve Meta Pixel kimliği `assets/atlas.js` içindeki `OLCUM`'a yazılır. GA4'te `lead` olayı "anahtar etkinlik" yapılır.
6. Test: siteden bir form gönder → Talepler'de satır + e-posta geldi mi; Stok'ta bir daireyi Satıldı yap → 5 dk içinde sitede gri mi.

## Firma günlük ne yapar
- Daire satılınca Stok'ta durumunu **Satıldı** yapar. Fiyat değişince fiyat_tl'yi günceller.
- Talepler'de `durum` (Yeni / Arandı / Randevu / Satış / Olumsuz) ve `danisman` sütunlarını doldurur.
- Google'ın yayınlanan CSV önbelleği nedeniyle sitedeki değişiklik **en fazla ~5 dk** gecikebilir.

## Aylık raporda (Vetrina, bakım paketi)
Talepler sayfası + GA4 olayları: hangi daireye kaç görüntüleme (`daire_goruntule`), hesaplayıcı kullanımı (`odeme_hesapla`), WhatsApp/telefon tıklaması, talep → randevu → satış oranı, talep kaynağı (Instagram, Google, reklam).

## KVKK notu
Talepler sayfası firmanın kendi Google hesabında durur; veri sorumlusu firmadır. Erişim yalnızca satış ekibine verilir. Aydınlatma metni firmanın hukuk metniyle değiştirilir.

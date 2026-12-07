/**
 * Atlas Yapı · satış paneli: siteden gelen talepleri "Talepler" sayfasına yazar.
 * Kurulum: panel/KURULUM.md (Uzantılar > Apps Script > bu kodu yapıştır > Dağıt > Web uygulaması).
 */
const BILDIRIM_EPOSTA = '';   // örn. satis@firma.com.tr · boşsa e-posta gönderilmez
const SAYFA = 'Talepler';
const SUTUNLAR = ['tarih','proje','kanal','daire','ad','telefon','tip','zaman','not','kvkk','ticari_ileti','kaynak','sayfa','durum','danisman'];

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const d = JSON.parse(e.postData.contents || '{}');
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    let sh = ss.getSheetByName(SAYFA);
    if (!sh) { sh = ss.insertSheet(SAYFA); sh.appendRow(SUTUNLAR); sh.setFrozenRows(1); }
    d.tarih = new Date();
    d.durum = 'Yeni';
    const temiz = v => String(v == null ? '' : v).replace(/^[=+\-@]/, "'$&").slice(0, 500); // formül enjeksiyonuna karşı
    sh.appendRow(SUTUNLAR.map(k => k === 'tarih' ? d.tarih : temiz(d[k])));
    if (BILDIRIM_EPOSTA) {
      MailApp.sendEmail(BILDIRIM_EPOSTA, `Yeni talep · ${d.proje || ''} ${d.daire || ''}`,
        SUTUNLAR.filter(k => d[k]).map(k => `${k}: ${d[k]}`).join('\n'));
    }
    return ContentService.createTextOutput('ok');
  } finally {
    lock.releaseLock();
  }
}

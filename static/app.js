/**
 * Seismira Web Sitesi — Ortak JavaScript Dosyası
 * ----------------------------------------------
 * Bu dosya tüm HTML sayfalarında ortak çalışır.
 * İki adresten JSON verisi alır (yerelde server.py, yayında hazır dosya):
 *   1) /api/info      -> Uygulamanın sürüm numarası ve indirme linkleri
 *   2) /api/scenarios -> 12 hazır deprem senaryosu listesi
 *
 * ÖNEMLİ: Her sayfada aynı HTML kutuları bulunmadığı için,
 * bir kutuyu doldurmadan önce "bu sayfada var mı?" diye kontrol ederiz.
 */

// Tektonik ortam kodlarını Türkçe açıklamaya çeviren sözlük
const SETTING_LABELS = {
  crust: "Sığ Kabuk",
  interface: "Dalma-Batma Arayüzü",
  intraslab: "Levha İçi",
};

/** Sayıyı Türkçe ondalık virgülle yazar (ör. 7.8 -> "7,8"). */
function formatNumber(value, digits) {
  return value.toLocaleString("tr-TR", { minimumFractionDigits: digits });
}

/**
 * Sunucudan sürüm numarasını ve indirme linklerini alır.
 * - Üst menüdeki sürüm rozetini (#nav-version) her sayfada günceller.
 * - Ana sayfadaki buton sürümünü (#hero-version) varsa günceller.
 * - İndirme sayfasındaki kartları (#download-grid) varsa doldurur.
 */
async function loadProjectInfo() {
  const response = await fetch("api/info");
  if (!response.ok) {
    throw new Error("Sunucu bilgi yanıtı başarısız.");
  }

  const info = await response.json();
  const verLabel = "v" + info.version;

  // 1) Üst menüdeki sürüm rozeti (tüm sayfalarda vardır)
  const navVersionEl = document.getElementById("nav-version");
  if (navVersionEl) {
    navVersionEl.textContent = verLabel;
  }

  // 2) Ana sayfa butonundaki sürüm yazısı (sadece index.html'de vardır)
  const heroVersionEl = document.getElementById("hero-version");
  if (heroVersionEl) {
    heroVersionEl.textContent = verLabel;
  }

  // 3) İndirme kartları kutusu (sadece indir.html'de vardır)
  const downloadGrid = document.getElementById("download-grid");
  if (downloadGrid) {
    let cardsHtml = "";

    for (const item of info.downloads) {
      cardsHtml += `
        <article class="dl-card">
          <div>
            <h2>${item.platform}</h2>
            <div class="dl-file">${item.file}</div>
            <p class="dl-meta">${item.size} · ${item.note}</p>
          </div>
          <a class="btn btn-primary" href="${item.url}" target="_blank" rel="noopener">GitHub'dan İndir ↗</a>
        </article>
      `;
    }

    downloadGrid.innerHTML = cardsHtml;
  }
}

/**
 * Sunucudan 12 deprem senaryosunu alır ve tabloya (#scenarios-tbody) yazar.
 * Sadece senaryolar.html sayfasında tablo bulunduğu için orada çalışır.
 */
async function loadScenarios() {
  const tbody = document.getElementById("scenarios-tbody");

  // Bu sayfada senaryo tablosu yoksa sunucuya boşuna istek atmayız
  if (!tbody) {
    return;
  }

  const response = await fetch("api/scenarios");
  if (!response.ok) {
    tbody.innerHTML =
      '<tr><td colspan="6" class="empty-cell">Senaryo verileri şu anda yüklenemedi.</td></tr>';
    return;
  }

  const data = await response.json();
  if (!data.scenarios || data.scenarios.length === 0) {
    tbody.innerHTML = '<tr><td colspan="6" class="empty-cell">Senaryo bulunamadı.</td></tr>';
    return;
  }

  let rowsHtml = "";

  for (const s of data.scenarios) {
    const settingText = SETTING_LABELS[s.setting] || s.setting;
    rowsHtml += `
      <tr>
        <td><strong>${s.title}</strong></td>
        <td>${s.region}</td>
        <td><span class="mw-badge">${formatNumber(s.mw, 1)}</span></td>
        <td>${formatNumber(s.depth_km, 0)} km</td>
        <td>${settingText}</td>
        <td><code>${s.usgs_id}</code></td>
      </tr>
    `;
  }

  tbody.innerHTML = rowsHtml;
}

// Sayfa açıldığında ilgili verileri güvenli şekilde yükle
loadProjectInfo().catch((err) => console.error("Proje bilgisi alınamadı:", err));
loadScenarios().catch((err) => console.error("Senaryolar alınamadı:", err));

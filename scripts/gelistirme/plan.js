/* Geliştirme planı raporu etkileşimleri. SIM (sim_core.js) ve OLC (ön ölçüm) sayfada tanımlıdır. */
(function () {
  'use strict';
  var SIM = window.SIM;
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function fmt(x, d) { return (+x).toFixed(d == null ? 1 : d).replace('.', ','); }
  function el(t, c, h) { var e = document.createElement(t); if (c) e.className = c; if (h != null) e.innerHTML = h; return e; }
  var RENDER = [];
  function kur(cv) {
    var w = cv.clientWidth; if (!w) return null;
    var h = parseFloat(cv.style.height) || cv.clientHeight, dpr = window.devicePixelRatio || 1;
    cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr);
    var c = cv.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, h);
    return { c: c, w: w, h: h };
  }
  function yazi(c, t, x, y, boy, renk, hiza) { c.font = (boy || 11) + 'px system-ui,Segoe UI,Arial'; c.fillStyle = renk || '#5b6b7c'; c.textAlign = hiza || 'left'; c.textBaseline = 'middle'; c.fillText(t, x, y); }
  var ipucuEl = $('#ipucu');
  function ipucu(h, e) {
    if (h == null) { ipucuEl.style.display = 'none'; return; }
    ipucuEl.innerHTML = h; ipucuEl.style.display = 'block';
    var x = e.clientX + 14, y = e.clientY + 14, r = ipucuEl.getBoundingClientRect();
    if (x + r.width > innerWidth - 8) x = e.clientX - r.width - 14;
    if (y + r.height > innerHeight - 8) y = e.clientY - r.height - 14;
    ipucuEl.style.left = x + 'px'; ipucuEl.style.top = y + 'px';
  }
  function sekmeler(kap, liste, secili, cb) {
    kap.innerHTML = '';
    liste.forEach(function (s) {
      var b = el('button', 'sekme' + (s.id === secili ? ' secili' : ''), (s.renk ? '<span class="nokta" style="background:' + s.renk + '"></span>' : '') + s.ad);
      b.type = 'button';
      b.onclick = function () { $$('.sekme', kap).forEach(function (x) { x.classList.remove('secili'); }); b.classList.add('secili'); cb(s.id); };
      kap.appendChild(b);
    });
  }
  var D_AD = { ayni: 'Aynı kalacak', gel: 'Geliştirilecek', yeni: 'Yeni' };
  function rozet(d) { return '<span class="etiket d-' + d + '">' + D_AD[d] + '</span>'; }

  /* ===================================================== 1. SİSTEM HARİTASI */
  var SUTUN = ['1 · Veri üretimi', '2 · Temsil', '3 · Karar', '4 · Değerlendirme'];
  function K(col, id, ad, d, kisa, bugun, yarin, neden, nasil, dosya, faz) { return { col: col, id: id, ad: ad, d: d, kisa: kisa, bugun: bugun, yarin: yarin, neden: neden, nasil: nasil, dosya: dosya, faz: faz }; }
  var P = [
    K(0, 'sinyal', 'Sinyal: ISAC-OFDM', 'gel', '1 kHz ton → 6G ISAC-OFDM', '32 kHz örneklemede 1 kHz\'lik tek kosinüs.', 'Hem veri taşıyan hem yankısı dinlenen OFDM: pilotlar, boş kaynaklar, trafik açık/kapalı (örn. 28 GHz, 120 kHz aralık, ~123 MHz).', 'ISAC 6G\'nin ana senaryolarından; ızgaraya hizalı ve algılama saldırıları ancak böyle anlamlı.', 'Python/NumPy üreteci; GNU Radio ile çapraz kontrol (gr-ieee802-11 Wi-Fi OFDM hazır).', 'src/sinyal/ofdm.py', 'F1'),
    K(0, 'kanal', 'Kanal', 'gel', '2 tap sabit → değişen çok yol', 'FIR [1, 0.3+0.3j], hiç değişmiyor.', '3GPP TDL tarzı çok yol, Doppler, frekans kayması, IQ dengesizliği; her kayıtta farklı.', 'Sabit kanalda model kanalı ezberleyebilir; yeni ortamda ne olacağı bilinmiyor.', 'NumPy/Sionna; her kayıt için rastgele gerçekleşme ve tohum.', 'src/sinyal/kanal.py', 'F1'),
    K(0, 'guc', 'Jammer gücü', 'gel', 'jammer_amp → dB (J/S)', 'jammer_amp 0–2 kaydırıcısı, kayıt sırasında elle.', 'Meşru sinyale göre dB olarak kalibre, otomatik ızgara (örn. −15…+20 dB).', 'Elle ayar tekrarlanamaz; güç bilinmeden sonuçlar karşılaştırılamaz. Zorluk yalnız zayıf güçte.', 'Üreteçte güç meşru sinyalin ölçülen gücüne göre ayarlanır; her pencereye etiket olarak yazılır.', 'src/sinyal/uretec.py', 'F1'),
    K(0, 'saldiri', 'Saldırı türleri', 'gel', '4 tür → ~10 tür, 4 aile', 'constant, tone, sweep, pulse (pulse tam sönmüyor).', 'Haberleşme: çoklu ton, atlama, gerçek darbe, pilot-farkında, senkron-hizalı, reaktif, Markov. Algılama: algılama gürültüsü, sahte hedef, hız aldatma.', 'Yeni 6G tehditleri ve "aile saklama" testi için gerekli.', 'Her saldırı bir fonksiyon + fiziksel imza belgesi + aile etiketi.', 'src/sinyal/saldirilar.py', 'F2'),
    K(0, 'uretec', 'Açık veri üreteci', 'yeni', 'tekrarlanabilir + yayınlanacak', 'Veri elle kaydediliyor; .dat dosyaları Kaggle\'da.', 'Tek komutla tüm veri; tohum, yapılandırma ve etiketlerle birlikte yayınlanacak.', 'Literatürde açık kod/veri az; tekrarlanabilirlik katkıdır.', 'Yapılandırma dosyaları (YAML) + üreteç betiği.', 'experiments/, src/sinyal/uretec.py', 'F1'),
    K(0, 'sahne', 'Algılama sahnesi', 'yeni', 'hedef, yankı, yansıtıcı', 'Yok.', 'Hareketli hedefler, sabit yansıtıcılar, öz-girişim; zararsız anomaliler (yeni hedef, engellenme).', 'Algılama gözü olmadan ISAC olmaz; zararsız anomaliler yanlış alarmı dürüstçe ölçtürür.', 'Yankı modeli (gecikme + Doppler) NumPy.', 'src/sinyal/sahne.py', 'P0'),
    K(1, 'harita', 'Mesafe-hız haritası', 'yeni', 'algılama gözü', 'Yok.', 'Yankıdan OFDM-radar işlemi (D = Y/X, IDFT + DFT) ve haritadan basit öznitelikler: gürültü tabanı, tepe sayısı, iz tutarlılığı.', 'İkinci gözün girdisi.', 'NumPy; birkaç satırlık işlem.', 'src/ozellik/mesafe_hiz.py', 'P0'),
    K(2, 'fuzyon', 'İki gözün birleşimi', 'yeni', 'VEYA, skor, öznitelik', 'Yok.', 'Tek göz, VEYA kuralı, skor birleştirme, ortak öznitelik: hepsi aynı toplam yanlış alarmda karşılaştırılır.', 'Birleştirme basit VEYA\'dan fazlasını sağlıyor mu? Hakemin ilk sorusu.', 'Eşikler normal veriden; kurtarma ve ikisi de kaçırdı oranları.', 'src/protokol/fuzyon.py', 'P0'),
    K(0, 'geometri', 'Jammer konumu', 'yeni', 'hangi göze ulaşıyor', 'Konum kavramı yok.', 'Jammer baz istasyonuna, kullanıcıya veya ikisine ulaşır; güçler konumdan tutarlı biçimde hesaplanır.', 'Güçler bağımsız seçilirse sonuç yapay olur.', 'Basit geometri + yol kaybı.', 'src/sinyal/geometri.py', 'P0'),
    K(2, 'sahtehedef', 'Sahte hedef (açık sınır)', 'yeni', 'iki gözün de kaçırdığı', 'Yok.', 'Yeni savunma iddiası yok: iz tutarlılığı ve ikinci baz istasyonu literatürde var. Sınır olarak ölçülüp raporlanacak; istenirse bilinen savunmalar kıyaslanır.', 'Demoda iki gözün de kaçırdığı tek sınıf; saklamak yerine göstermek gerekir.', 'Önce docs/literatur/09_sahte_hedef_taramasi okunur.', 'experiments/E15', 'F5'),
    K(1, 'pencere', 'Pencereleme', 'ayni', '1024 örnek', '1024 örneklik örtüşmesiz pencere.', 'Aynı; pencere uzunluğu ayrıca ablasyonda denenecek.', 'Karşılaştırılabilirlik için sabit tutulur.', 'Mevcut mantık.', 'src/ozellik/', 'F0'),
    K(1, 'oznitelik', 'Öznitelikler', 'gel', 'yalnız I → I + Q', '10 el yapımı öznitelik, yalnızca gerçel kısım.', 'I ve Q birlikte + spektral öznitelikler; ablasyonla hangisinin işe yaradığı gösterilir.', 'Q atılınca bilginin yarısı gidiyor; frekansın yönü kayboluyor.', 'feat() fonksiyonu notebook\'tan modüle taşınır ve genişletilir.', 'src/ozellik/oznitelik.py', 'F0'),
    K(1, 'derin', 'Derin öğrenme karşılaştırması', 'yeni', 'küçük CNN / otoenkoder', 'Yok.', 'Ham I/Q veya spektrogram üzerinde küçük bir model, karşılaştırma için.', 'Hakem "neden derin öğrenme değil?" diye soracak.', 'Küçük 1D-CNN ve otoenkoder; parametre ve süre raporlanır.', 'src/modeller/derin_baz.py', 'F3'),
    K(2, 'asama1', 'Aşama 1: saldırı var mı?', 'gel', 'tek model → karşılaştırmalı', 'Isolation Forest (+ denetimli RF).', 'Birçok dedektör aynı koşulda yarışır; en iyisi gerekçeyle seçilir.', 'Ön ölçümde LOF ve Mahalanobis, IF\'ten iyi ya da eşit çıktı.', 'Ortak arayüz: egit(normal) → skor(x).', 'src/modeller/dedektorler.py', 'F3'),
    K(2, 'asama2', 'Aşama 2: hangi tür?', 'ayni', 'Random Forest', 'Dört saldırı türü için Random Forest.', 'Aynı yaklaşım korunur, yeni türlerle yeniden eğitilir.', 'Basit, hızlı, yorumlanabilir.', 'Mevcut kod modüle taşınır.', 'src/modeller/tur_siniflandirici.py', 'F3'),
    K(2, 'bilmiyorum', '"Bilmiyorum" seçeneği', 'yeni', 'tanınmayan tür', 'Bilinmeyen saldırı mutlaka bildiği bir sınıfa atanıyor (pulse → %98 constant).', 'Güven düşükse "bilinmeyen saldırı" denir (max-logit / enerji skoru).', 'Operatör için yanlış etiket, "bilmiyorum"dan daha tehlikeli.', 'Sınıflandırıcı skorlarına eşik; eşik yine normal/bilinen veriden.', 'src/protokol/esik.py', 'F3'),
    K(2, 'esik', 'Alarm eşiği', 'gel', 'sabit → hedef yanlış alarm', 'contamination = 0.05 ile sabit.', 'Yalnızca normal kalibrasyon kümesinden, istenen yanlış alarm oranına göre (%1, %5).', 'Operatör "yüzde kaç yanlış alarm" diye düşünür; ayrıca eşik başka ortamda kayar.', 'Normal verinin yüzdelik değeri; saldırı verisi asla kullanılmaz.', 'src/protokol/esik.py', 'F0'),
    K(2, 'sirali', 'Zaman içinde karar', 'yeni', 'CUSUM / HMM', 'Her pencere tek başına.', 'Art arda kanıt biriktirilir; reaktif/Markov saldırgana karşı test edilir.', 'Zayıf ve sürekli saldırıyı tek pencere kaçırır.', 'Dedektör skoru üzerinde CUSUM; gecikme ve yanlış alarm birlikte.', 'src/zaman/cusum.py', 'F5'),
    K(3, 'bolme', 'Veri bölme', 'yeni', 'kayıt/kanal bazlı', 'Rastgele pencere bölmesi, tek kayıt.', 'Eğitim, kalibrasyon ve test farklı kayıt ve kanal koşullarından.', 'Literatürde kayıt dışına çıkınca başarı çok düşebiliyor.', 'Her pencereye kayıt kimliği; bölme kimliğe göre.', 'src/protokol/bolme.py', 'F0'),
    K(3, 'acikkume', '"Görülmemiş saldırı" testi', 'gel', 'tek tür → tür ve aile', 'Resmî sonuçta yalnız pulse saklanıyor.', 'Her tür sırayla ve her aile bütün olarak saklanır.', 'Aynı aileden bir tür eğitimde kalırsa test kolaylaşır.', 'Aile etiketlerine göre döngü.', 'src/protokol/bolme.py', 'F3'),
    K(3, 'metrik', 'Başarı ölçütleri', 'yeni', 'AUROC, TPR@FPR', 'Doğruluk, yakalama, yanlış alarm.', 'AUROC, sabit yanlış alarmda yakalama, güce (dB) göre eğriler, güven aralıkları (çok tohum).', 'Tek doğruluk sayısı yanıltıcıdır.', 'Ortak metrik modülü; her deney aynı tabloyu üretir.', 'src/protokol/metrik.py', 'F0'),
    K(3, 'baz', 'Baz çizgiler', 'yeni', 'enerji, EIF, LOF…', 'Karşılaştırma yok.', 'Enerji eşiği, EIF, LOF, OCSVM, Mahalanobis, otoenkoder, Deep SVDD, max-logit, OpenMax, Hong-tipi DT→IF.', 'Karşılaştırma olmadan "iyi" denemez. Enerji eşiği bugünkü veride çok güçlü.', 'scikit-learn + küçük PyTorch modelleri.', 'src/modeller/', 'F3'),
    K(3, 'aktarim', 'Eşik aktarım analizi', 'yeni', 'yeni ortamda yanlış alarm', 'Yok.', 'Bir ortamda seçilen eşik, başka ortamda kaç yanlış alarm veriyor? Ölçülür ve düzeltme denenir.', 'Literatürde eşiğin kaydığı gösterildi (Huso 2026: %4 → %38 → %61).', 'Çapraz kayıt döngüsü.', 'experiments/E6', 'F4'),
    K(3, 'dis', 'Dış doğrulama', 'yeni', 'açık veri / SDR', 'Yalnız kendi simülasyonumuz.', 'Başkasının gerçek verisi ve mümkünse kendi SDR ölçümümüz.', 'Simülasyonla eğitilen modeller gerçekte çökebiliyor.', 'Açık veri okuyucuları; isteğe bağlı ölçüm.', 'dis_veri/', 'F4'),
    K(3, 'hesap', 'Hız ve boyut', 'yeni', 'ms ve KB', 'Ölçülmemiş (ön ölçümde ~1,5 ms/pencere).', 'Her yöntem için gecikme, bellek, parametre.', '"Hafif, gerçek zamanlı" iddiası ancak ölçümle yapılır.', 'Tek çekirdekte zamanlama.', 'experiments/E10', 'F5')
  ];
  var seciliKutu = 'sinyal';
  function haritaCiz() {
    var say = { ayni: 0, gel: 0, yeni: 0 }; P.forEach(function (p) { say[p.d]++; });
    $('#sayilar').innerHTML = ['ayni', 'gel', 'yeni'].map(function (d) { return '<div style="border-top:5px solid var(--' + d + ')"><b style="color:var(--' + d + ')">' + say[d] + '</b><span class="kucuk">' + D_AD[d].toLowerCase() + ' bileşen</span></div>'; }).join('');
    var a = $('#akis'); a.innerHTML = '';
    SUTUN.forEach(function (s, i) {
      var c = el('div', 'sutun', '<h4>' + s + (i < 3 ? ' →' : '') + '</h4>');
      P.filter(function (p) { return p.col === i; }).forEach(function (p) {
        var k = el('div', 'kutu ' + p.d + (p.id === seciliKutu ? ' secili' : ''), '<b>' + p.ad + '</b><small>' + p.kisa + '</small>');
        k.onclick = function () { seciliKutu = p.id; haritaCiz(); };
        c.appendChild(k);
      });
      a.appendChild(c);
    });
    var p = P.filter(function (x) { return x.id === seciliKutu; })[0];
    $('#kutuDetay').innerHTML = '<h3 style="margin:0">' + p.ad + ' ' + rozet(p.d) + '</h3>' +
      '<div class="ikili"><div class="yan bugun"><h4>Bugün</h4>' + p.bugun + '</div><div class="ok">➜</div><div class="yan yarin"><h4>Yarın</h4>' + p.yarin + '</div></div>' +
      '<div class="izgara g2 kucuk"><div><b>Neden?</b><br>' + p.neden + '</div><div><b>Nasıl?</b><br>' + p.nasil + '<br><span class="soluk">Dosya: <code>' + p.dosya + '</code> · Faz: <b>' + p.faz + '</b></span></div></div>';
  }
  haritaCiz();
  function tabloCiz(suz) {
    var t = '<tr><th>Bileşen</th><th>Durum</th><th>Bugün</th><th>Yarın</th><th>Faz</th></tr>';
    P.filter(function (p) { return suz === 'tum' || p.d === suz; }).forEach(function (p) { t += '<tr><td><b>' + p.ad + '</b></td><td>' + rozet(p.d) + '</td><td class="kucuk">' + p.bugun + '</td><td class="kucuk">' + p.yarin + '</td><td>' + p.faz + '</td></tr>'; });
    $('#ozetTablo').innerHTML = t;
  }
  sekmeler($('#tabloSuz'), [{ id: 'tum', ad: 'Hepsi' }, { id: 'yeni', ad: 'Yalnız yeni' }, { id: 'gel', ad: 'Yalnız geliştirilecek' }, { id: 'ayni', ad: 'Aynı kalacak' }], 'tum', tabloCiz);
  tabloCiz('tum');

  /* ===================================================== 2. ÖN ÖLÇÜM GRAFİKLERİ */
  var SINIF = ['constant', 'tone', 'sweep', 'pulse'];
  var SRENK = { constant: '#C0392B', tone: '#8E44AD', sweep: '#2980B9', pulse: '#E67E22' };
  var TEMSILLER = Object.keys(OLC.temsil), temsil = TEMSILLER[0], fprSec = '5';
  function yontemCiz() {
    var k = kur($('#yontemCv')); if (!k) return; var c = k.c, w = k.w, h = k.h, T = OLC.temsil[temsil], yontem = Object.keys(T);
    var pl = 44, pr = 8, pt = 18, pb = 30, pw = w - pl - pr, ph = h - pt - pb, taban = 80;
    var mn = 100; yontem.forEach(function (m) { SINIF.forEach(function (s) { mn = Math.min(mn, T[m][s]['tpr@' + fprSec]); }); }); taban = Math.max(0, Math.floor((mn - 4) / 10) * 10);
    function Y(v) { return pt + ph * (1 - (v - taban) / (100 - taban)); }
    c.strokeStyle = '#e6ebf1'; for (var v = taban; v <= 100; v += (100 - taban) / 5) { c.beginPath(); c.moveTo(pl, Y(v)); c.lineTo(pl + pw, Y(v)); c.stroke(); yazi(c, '%' + Math.round(v), pl - 5, Y(v), 10, '#8896a5', 'right'); }
    var gw = pw / yontem.length, bw = gw * 0.8 / 4;
    yontem.forEach(function (m, i) {
      SINIF.forEach(function (s, j) {
        var val = T[m][s]['tpr@' + fprSec], x = pl + i * gw + gw * 0.1 + j * bw;
        c.fillStyle = SRENK[s]; c.fillRect(x, Y(val), bw - 2, pt + ph - Y(val));
        yazi(c, Math.round(val), x + (bw - 2) / 2, Y(val) - 7, 9, '#33475b', 'center');
      });
      if (m === 'Enerji eşiği') { c.strokeStyle = '#c0392b'; c.setLineDash([4, 3]); c.strokeRect(pl + i * gw + 3, pt - 4, gw - 6, ph + 4); c.setLineDash([]); }
      yazi(c, m, pl + i * gw + gw / 2, h - 14, 11, m === 'Enerji eşiği' ? '#c0392b' : '#33475b', 'center');
    });
    if (taban > 0) yazi(c, 'Dikkat: eksen %' + taban + '\'den başlıyor', pl, 8, 10, '#a12b20');
  }
  sekmeler($('#olcTemsil'), TEMSILLER.map(function (t) { return { id: t, ad: t }; }), temsil, function (t) { temsil = t; yontemCiz(); });
  sekmeler($('#olcFpr'), [{ id: '5', ad: 'yanlış alarm hedefi %5' }, { id: '1', ad: '%1' }], fprSec, function (f) { fprSec = f; yontemCiz(); });
  $('#yontemLej').innerHTML = SINIF.map(function (s) { return '<span style="cursor:default"><i style="background:' + SRENK[s] + '"></i>' + s + '</span>'; }).join('') + '<span style="cursor:default;color:#c0392b">▭ kesikli çerçeve: basit enerji eşiği</span>';
  function ampCiz() {
    var k = kur($('#ampCv')); if (!k) return; var c = k.c, w = k.w, h = k.h, pl = 44, pr = 10, pt = 10, pb = 32, pw = w - pl - pr, ph = h - pt - pb;
    function X(a) { return pl + pw * (a - 0.1) / 1.9; } function Y(v) { return pt + ph * (1 - v / 100); }
    c.strokeStyle = '#e6ebf1'; for (var v = 0; v <= 100; v += 25) { c.beginPath(); c.moveTo(pl, Y(v)); c.lineTo(pl + pw, Y(v)); c.stroke(); yazi(c, '%' + v, pl - 5, Y(v), 10, '#8896a5', 'right'); }
    [0.1, 0.5, 1, 1.5, 2].forEach(function (a) { yazi(c, fmt(a, 1), X(a), h - 18, 10, '#8896a5', 'center'); });
    yazi(c, 'jammer_amp (bugünkü güç kaydırıcısı) →', pl + pw / 2, h - 5, 10, '#8896a5', 'center');
    c.fillStyle = 'rgba(192,57,43,.08)'; c.fillRect(X(0.1) - 6, pt, X(0.2) - X(0.1) + 6, ph); yazi(c, 'zor bölge', X(0.2) + 6, pt + ph - 14, 11, '#a12b20');
    SINIF.forEach(function (s, i) {
      var L = OLC.amp_egrisi[s]; c.strokeStyle = SRENK[s]; c.lineWidth = 2; c.beginPath();
      L.forEach(function (p, j) { if (j) c.lineTo(X(p[0]), Y(p[1])); else c.moveTo(X(p[0]), Y(p[1])); }); c.stroke();
      c.fillStyle = SRENK[s]; L.forEach(function (p) { c.beginPath(); c.arc(X(p[0]), Y(p[1]), 3, 0, 6.3); c.fill(); });
      c.fillRect(pl + pw - 90, pt + ph - 80 + i * 16, 12, 4); yazi(c, s, pl + pw - 72, pt + ph - 78 + i * 16, 11, '#33475b');
    });
    c.lineWidth = 1;
  }
  RENDER.push(yontemCiz, ampCiz); yontemCiz(); ampCiz();

  /* ===================================================== 3. LİTERATÜR MATRİSİ */
  var KOL = ['Biz (bugün)', 'Biz (hedef)', 'Secure-ISAC', 'Meftah 25/26', 'Arcangeloni 24', 'Schösser 26', 'CITADEL 26', 'Hong 23', 'Huso 26'];
  var BILGI = ['Mevcut proje', 'Plan (henüz yapılmadı)', 'GitHub kodu; sonuç ve lisans yok', 'ISAC çift tehdit; ikili denetimli', 'ISAC, yalnız algılama', 'OFDMA spektrogram benchmark', 'Wi-Fi CSI, zero-day', 'Karar ağacı + IF; okunamadı', 'Iridium I/Q, tek-sınıf'];
  var V = 'v', X_ = 'x', Kk = 'k', S = '?';
  var M = [
    ['6G ISAC senaryosu', [X_, V, V, V, V, X_, X_, X_, X_], []],
    ['Haberleşme + algılama birlikte', [X_, V, V, V, X_, X_, X_, X_, X_], ['', '', '+ kamera', 'SCF + zaman-frekans']],
    ['Algılamayı hedefleyen saldırı', [X_, V, V, Kk, V, X_, X_, X_, X_], ['', 'gürültü, sahte hedef, hız aldatma', '', 'çift tehdit jammer', 'aldatıcı']],
    ['"Biri kaçırırsa diğeri?" ve "ikisi de kaçırdı" ölçümü', [X_, V, S, S, X_, X_, X_, X_, X_], ['', '', 'yayımlanmış sonuç yok', 'okunamadı']],
    ['Ham I/Q kullanır', [Kk, V, S, Kk, X_, X_, X_, S, V], ['yalnız I', '', '', 'spektral korelasyon', 'algılama çıktısı', 'spektrogram', 'CSI', 'paket düzeyi olabilir']],
    ['Görülmemiş saldırı testi', [Kk, V, V, X_, Kk, V, V, V, Kk], ['yalnız pulse', 'tür ve aile', '--held-out (ajan, koddan)', 'gelecek iş', 'normalle eğitilmiş VAE']],
    ['Saldırı ailesi saklanır', [X_, V, S, X_, X_, X_, Kk, S, X_], []],
    ['Eşik yalnız normal veriden', [Kk, V, V, X_, V, Kk, V, S, V], ['sabit contamination', '', 'koddan', '', 'Pfa = 0,05']],
    ['Eşiğin yeni ortamda bozulması ölçülür', [X_, V, S, S, X_, X_, X_, S, V], []],
    ['Gerçek ölçüm verisi', [X_, Kk, Kk, S, X_, X_, V, V, V], ['', 'koşullu', 'gerçek sahne, sentetik saldırı']],
    ['Zamansal / sıralı karar', [X_, V, S, S, X_, X_, X_, S, Kk], ['', 'CUSUM']],
    ['Kod / veri açık', [V, V, Kk, S, S, V, S, S, V], ['', 'lisanslı üreteç', 'lisans yok']]
  ];
  (function matris() {
    var SIM_ = { v: '✔', x: '✖', k: '◐', '?': '?' }, CLS = { v: 'v', x: 'x', k: 'k', '?': 's' };
    var t = '<tr><th>Özellik</th>' + KOL.map(function (k, i) { return '<th title="' + BILGI[i] + '">' + k + '</th>'; }).join('') + '</tr>';
    M.forEach(function (r) {
      var digerlerinde = r[1].slice(2).indexOf(V) >= 0, fark = r[1][1] === V && !digerlerinde;
      t += '<tr class="' + (fark ? 'fark' : '') + '"><td>' + r[0] + '</td>';
      r[1].forEach(function (v, i) { t += '<td class="h ' + CLS[v] + (i === 1 ? ' biz2' : '') + '" data-n="' + KOL[i] + ': ' + (r[2][i] || (v === V ? 'var' : v === X_ ? 'yok' : v === Kk ? 'kısmen' : 'doğrulanamadı')).replace(/"/g, '&quot;') + '">' + SIM_[v] + '</td>'; });
      t += '</tr>';
    });
    var kap = $('#matris'); kap.innerHTML = t;
    $$('td.h', kap).forEach(function (td) { td.onmousemove = function (e) { ipucu(td.getAttribute('data-n'), e); }; td.onmouseleave = function () { ipucu(null); }; });
  })();

  /* ===================================================== 4. SİNYAL VE SALDIRILAR */
  var AILE = [
    { id: 'genis', ad: 'Geniş bant gürültü', s: ['normal', 'constant', 'markov'] },
    { id: 'dar', ad: 'Dar bant (ton)', s: ['tone', 'multitone'] },
    { id: 'degisen', ad: 'Zamanla değişen', s: ['sweep', 'fh', 'pulse'] },
    { id: 'protokol', ad: 'Protokol-farkında (6G odağı)', s: ['pilot', 'sync', 'reaktif'] }
  ];
  var SAL = {
    normal: { ad: 'Normal (saldırı yok)', d: 'ayni', bugun: 'normal', acik: 'Yalnız meşru sinyal ve gürültü. Yarınki sinyalde trafik açık/kapalı olduğu için "boş" anlar da normaldir.' },
    constant: { ad: 'Sürekli gürültü', d: 'ayni', bugun: 'constant', acik: 'Bandın tamamına sürekli gürültü. Enerjiyi belirgin artırır; yakalaması görece kolay.' },
    markov: { ad: 'Markov patlama', d: 'gel', bugun: null, acik: 'Saldırı öbek öbek açılıp kapanır (iki durumlu zincir). Bugün yalnız Python yan simülasyonunda var; I/Q üretecine bağlanacak.' },
    tone: { ad: 'Tek ton', d: 'ayni', bugun: 'tone', acik: 'Tek bir frekansta güçlü sinyal. Spektrogramda yatay çizgi.' },
    multitone: { ad: 'Çoklu ton', d: 'yeni', bugun: null, acik: 'Birkaç frekansta aynı anda ton. Tek-tonla aynı ailede; aile saklama testinde kullanılır.' },
    sweep: { ad: 'Süpürme (chirp)', d: 'ayni', bugun: 'sweep', acik: 'Frekansı sürekli değişen jammer. Spektrogramda eğik çizgiler.' },
    fh: { ad: 'Frekans atlamalı ton', d: 'yeni', bugun: null, acik: 'Belirli aralıklarla rastgele frekansa atlar.' },
    pulse: { ad: 'Darbeli (aç/kapa)', d: 'gel', bugun: 'pulse', acik: 'Bugünkü şemada kapı hiç tam kapanmıyor (genlik 0,5–1,1). Yarın gerçek aç/kapa: zamanın %20\'sinde açık (URLLC tarzı kısa saldırı).' },
    pilot: { ad: 'Pilot-farkında', d: 'yeni', bugun: null, acik: 'Yalnızca 4 pilot alt taşıyıcısını bozar: kanal tahmini çöker ama toplam enerji çok az artar (hedeflediği taşıyıcıda güçlü, bandın geri kalanında yok). Literatürde görülmemişken en zor yakalanan saldırı sınıflarından (Schösser 2026).' },
    sync: { ad: 'Senkron bloğu hizalı', d: 'yeni', bugun: null, acik: 'Yalnızca senkron/yayın bloklarında yayın yapar (5G\'deki SSB benzeri). Zamanın çok küçük kısmında açık, bağlantı kurulumunu hedefler.' },
    reaktif: { ad: 'Reaktif', d: 'gel', bugun: null, acik: 'Kanalda trafik gördükten bir sembol sonra saldırır; boşta susar. Bugün yalnız Python yan simülasyonunda var.' }
  };
  var secSal = 'pilot', tohum = 7;
  function saldiriGrid() {
    var g = $('#saldiriGrid'); g.innerHTML = '';
    AILE.forEach(function (a) {
      var d = el('div', 'aile', '<h4>' + a.ad + '</h4>');
      a.s.forEach(function (id) {
        var b = el('button', 'sald' + (id === secSal ? ' secili' : ''), SAL[id].ad + ' <span style="float:right">' + (id === 'normal' ? '' : '<span class="etiket d-' + SAL[id].d + '">' + (SAL[id].d === 'ayni' ? 'var' : SAL[id].d === 'gel' ? 'gelişecek' : 'yeni') + '</span>') + '</span>');
        b.type = 'button'; b.onclick = function () { secSal = id; saldiriGrid(); spekCiz(); };
        d.appendChild(b);
      });
      g.appendChild(d);
    });
  }
  /* --- OFDM taslağı --- */
  var N = 64, CP = 16, L = N + CP, NS = 56;
  function ofdm(tur, js, seed) {
    var rng = SIM.mulberry32(seed * 7919 + 3), rj = SIM.mulberry32(seed * 104729 + 11);
    function g(r) { var u = r() || 1e-12, v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
    var COS = [], SN = []; for (var q = 0; q < N; q++) { COS.push(Math.cos(2 * Math.PI * q / N)); SN.push(Math.sin(2 * Math.PI * q / N)); }
    function sembol(Xk) { /* Xk: {k: [re, im]} -> CP'li zaman sembolü */
      var re = new Float64Array(L), im = new Float64Array(L), keys = Object.keys(Xk);
      for (var n = 0; n < L; n++) {
        var m = (n - CP + N) % N, a = 0, b = 0;
        for (var i = 0; i < keys.length; i++) { var k = +keys[i], idx = ((k * m) % N + N) % N, x = Xk[keys[i]]; a += x[0] * COS[idx] - x[1] * SN[idx]; b += x[0] * SN[idx] + x[1] * COS[idx]; }
        re[n] = a / Math.sqrt(N); im[n] = b / Math.sqrt(N);
      }
      return [re, im];
    }
    function qpsk(r, g_) { return [(r() < 0.5 ? -1 : 1) * g_ / Math.SQRT2, (r() < 0.5 ? -1 : 1) * g_ / Math.SQRT2]; }
    var PILOT = [-21, -7, 7, 21], aktif = [], durum = 1;
    for (var s = 0; s < NS; s++) { var z = rng(); durum = durum ? (z < 0.12 ? 0 : 1) : (z < 0.3 ? 1 : 0); aktif.push(durum); }
    var xr = new Float64Array(NS * L), xi = new Float64Array(NS * L), Ps = 0, say = 0;
    for (s = 0; s < NS; s++) {
      var Xk = {};
      if (s % 14 === 0) { for (var k = -12; k <= 12; k++) if (k) Xk[k] = [(rng() < 0.5 ? -1.4 : 1.4), 0]; }
      else if (aktif[s]) { for (k = -26; k <= 26; k++) if (k) Xk[k] = qpsk(rng, PILOT.indexOf(k) >= 0 ? 1.6 : 1); }
      var t = sembol(Xk);
      for (var n = 0; n < L; n++) { xr[s * L + n] = t[0][n]; xi[s * L + n] = t[1][n]; if (aktif[s]) { Ps += t[0][n] * t[0][n] + t[1][n] * t[1][n]; say++; } }
    }
    Ps /= Math.max(1, say);
    var T = NS * L, jr = new Float64Array(T), ji = new Float64Array(T), A = Math.sqrt(Ps * Math.pow(10, js / 10));
    function gurultuEkle(s) { for (var n = 0; n < L; n++) { jr[s * L + n] += A * g(rj) / Math.SQRT2; ji[s * L + n] += A * g(rj) / Math.SQRT2; } }
    function hizali(s, kler) {
      var Xk = {}, gg = Math.sqrt(N / 52); /* hedeflenen alt taşıyıcıda, geniş bant jammer ile aynı güç yoğunluğu */ kler.forEach(function (k) { Xk[k] = qpsk(rj, gg); });
      var t = sembol(Xk); for (var n = 0; n < L; n++) { jr[s * L + n] += A * t[0][n]; ji[s * L + n] += A * t[1][n]; }
    }
    var mdurum = 0, faz = 0, fk = 10;
    for (s = 0; s < NS; s++) {
      if (tur === 'constant') gurultuEkle(s);
      if (tur === 'markov') { var z2 = rj(); mdurum = mdurum ? (z2 < 0.25 ? 0 : 1) : (z2 < 0.18 ? 1 : 0); if (mdurum) gurultuEkle(s); }
      if (tur === 'pulse' && s % 10 < 2) gurultuEkle(s);
      if (tur === 'reaktif' && s > 0 && aktif[s - 1]) gurultuEkle(s);
      if (tur === 'pilot') hizali(s, PILOT);
      if (tur === 'sync' && s % 14 === 0) { var kl = []; for (var kk = -12; kk <= 12; kk++) if (kk) kl.push(kk); hizali(s, kl); }
      if (tur === 'fh' && s % 4 === 0) fk = Math.round(rj() * 48) - 24;
      if (tur === 'tone' || tur === 'multitone' || tur === 'sweep' || tur === 'fh') {
        for (n = 0; n < L; n++) {
          var idx = s * L + n;
          if (tur === 'tone') { jr[idx] = A * Math.cos(2 * Math.PI * 10 * idx / N); ji[idx] = A * Math.sin(2 * Math.PI * 10 * idx / N); }
          else if (tur === 'multitone') { [-18, 4, 15].forEach(function (m) { jr[idx] += A / Math.sqrt(3) * Math.cos(2 * Math.PI * m * idx / N); ji[idx] += A / Math.sqrt(3) * Math.sin(2 * Math.PI * m * idx / N); }); }
          else { var f = tur === 'fh' ? fk : -26 + 52 * ((idx / (8 * L)) % 1); faz += 2 * Math.PI * f / N; jr[idx] = A * Math.cos(faz); ji[idx] = A * Math.sin(faz); }
        }
      }
    }
    var sg = Math.sqrt(Ps * Math.pow(10, -25 / 10) / 2), P0 = 0, P1 = 0, acik = 0, rr = new Float64Array(T), ri = new Float64Array(T);
    for (n = 0; n < T; n++) {
      var a = xr[n] + sg * g(rng), b = xi[n] + sg * g(rng);
      P0 += a * a + b * b; rr[n] = a + jr[n]; ri[n] = b + ji[n]; P1 += rr[n] * rr[n] + ri[n] * ri[n];
      if (jr[n] !== 0 || ji[n] !== 0) acik++;
    }
    var grid = [], ref = [], jam = [];
    for (s = 0; s < NS; s++) {
      var fj = SIM.fft(jr.slice(s * L + CP, s * L + L), ji.slice(s * L + CP, s * L + L)), cj = [];
      for (k = 0; k < N; k++) { var sj = (k + N / 2) % N; cj.push(10 * Math.log10((fj.re[sj] * fj.re[sj] + fj.im[sj] * fj.im[sj]) / N + 1e-9)); }
      jam.push(cj);
      var f1 = SIM.fft(rr.slice(s * L + CP, s * L + L), ri.slice(s * L + CP, s * L + L));
      var f0 = SIM.fft(xr.slice(s * L + CP, s * L + L), xi.slice(s * L + CP, s * L + L));
      var col = [], col0 = [];
      for (k = 0; k < N; k++) { var src = (k + N / 2) % N; col.push(10 * Math.log10((f1.re[src] * f1.re[src] + f1.im[src] * f1.im[src]) / N + 1e-6)); col0.push(10 * Math.log10((f0.re[src] * f0.re[src] + f0.im[src] * f0.im[src]) / N + 1e-6)); }
      grid.push(col); ref.push(col0);
    }
    var jmx = -999; jam.forEach(function (c) { c.forEach(function (v) { if (v > jmx) jmx = v; }); });
    var maske = jam.map(function (c) { return c.map(function (v) { return v > jmx - 12 && v > -25; }); });
    return { grid: grid, ref: ref, maske: maske, artis: 10 * Math.log10(P1 / P0), gorev: acik / T * 100 };
  }
  function renk(t) { /* 0..1 -> lacivert-mavi-sarı */
    t = Math.max(0, Math.min(1, t));
    var d = [[12, 20, 45], [31, 80, 150], [40, 160, 150], [235, 205, 80], [255, 245, 200]], i = Math.min(3, Math.floor(t * 4)), u = t * 4 - i;
    return [0, 1, 2].map(function (j) { return Math.round(d[i][j] + (d[i + 1][j] - d[i][j]) * u); });
  }
  function isiHaritasi(cv, grid, vmax, aralik, maske) {
    var k = kur(cv); if (!k) return; var c = k.c, w = k.w, h = k.h, nx = grid.length, ny = grid[0].length;
    var off = document.createElement('canvas'); off.width = nx; off.height = ny; var oc = off.getContext('2d'), img = oc.createImageData(nx, ny);
    for (var x = 0; x < nx; x++) for (var y = 0; y < ny; y++) { var col = renk((grid[x][ny - 1 - y] - (vmax - aralik)) / aralik), p = (y * nx + x) * 4; if (maske && maske[x] && maske[x][ny - 1 - y]) col = [Math.round(col[0] * 0.25 + 190), Math.round(col[1] * 0.25 + 25), Math.round(col[2] * 0.25 + 30)]; img.data[p] = col[0]; img.data[p + 1] = col[1]; img.data[p + 2] = col[2]; img.data[p + 3] = 255; }
    oc.putImageData(img, 0, 0); c.imageSmoothingEnabled = false; c.drawImage(off, 0, 0, w, h);
    yazi(c, 'frekans ↑', 6, 10, 10, '#fff'); yazi(c, 'zaman →', w - 6, h - 9, 10, '#fff', 'right');
  }
  function stft(x) {
    var n = x.i.length, W = 64, hop = 32, out = [];
    for (var s = 0; s + W <= n; s += hop) {
      var re = new Float64Array(W), im = new Float64Array(W);
      for (var i = 0; i < W; i++) { var w = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / (W - 1)); re[i] = x.i[s + i] * w; im[i] = x.q[s + i] * w; }
      var F = SIM.fft(re, im), col = [];
      for (var k = 0; k < W; k++) { var src = (k + W / 2) % W; col.push(10 * Math.log10((F.re[src] * F.re[src] + F.im[src] * F.im[src]) / W + 1e-6)); }
      out.push(col);
    }
    return out;
  }
  function enb(grid) { var v = []; grid.forEach(function (c) { c.forEach(function (x) { v.push(x); }); }); v.sort(function (a, b) { return a - b; }); return v[Math.floor(v.length * 0.99)]; }
  function guc(x) { var s = 0; for (var i = 0; i < x.i.length; i++) s += x.i[i] * x.i[i] + x.q[i] * x.q[i]; return s / x.i.length; }
  function spekCiz() {
    var js = +$('#js').value; $('#jsD').textContent = (js > 0 ? '+' : '') + js + ' dB';
    var info = SAL[secSal];
    /* bugün */
    var ref = SIM.simule('normal', 0, { n: 2048, seed: tohum }), amp = Math.pow(10, js / 20);
    var ortu = $('#yokOrtu');
    var bug = info.bugun ? SIM.simule(info.bugun, amp, { n: 2048, seed: tohum }) : ref;
    var gr = stft(bug.kanal), gr0 = stft(ref.kanal);
    var goster = $('#jamGoster').checked, mskB = null;
    if (goster && info.bugun && secSal !== 'normal') { var gj = stft(bug.jam), mj = -999; gj.forEach(function (c) { c.forEach(function (v) { if (v > mj) mj = v; }); }); mskB = gj.map(function (c) { return c.map(function (v) { return v > mj - 12; }); }); }
    isiHaritasi($('#spBugun'), gr, enb(gr0) + 14, 48, mskB);
    if (!info.bugun) { ortu.style.display = 'flex'; ortu.innerHTML = 'Bu saldırı bugünkü sistemde YOK<br><span style="font-weight:400;font-size:.85rem">1 kHz\'lik tek tonda pilot, senkron bloğu veya trafik yapısı bulunmuyor.</span>'; $('#enBugun').innerHTML = '—'; }
    else {
      ortu.style.display = 'none';
      $('#enBugun').innerHTML = secSal === 'normal' ? 'Referans.' : 'Toplam enerji artışı: <b>' + fmt(10 * Math.log10(guc(bug.kanal) / guc(ref.kanal)), 1) + ' dB</b> · eşdeğer jammer_amp = ' + fmt(amp, 2) + (amp > 2 ? ' <span style="color:#a12b20">(bugünkü kaydırıcı 2\'de biter)</span>' : '');
    }
    /* yarın */
    var o = ofdm(secSal, js, tohum);
    isiHaritasi($('#spYarin'), o.grid, enb(o.ref) + 12, 46, goster && secSal !== 'normal' ? o.maske : null);
    var zor = secSal !== 'normal' && o.artis < 1;
    $('#enYarin').innerHTML = secSal === 'normal' ? 'Referans: dikey boşluklar trafiğin kapalı olduğu anlar; parlak orta bant senkron blokları.' : 'Toplam enerji artışı: <b style="color:' + (zor ? '#a12b20' : '#1c2733') + '">' + fmt(o.artis, 1) + ' dB</b> · jammer zamanın <b>%' + Math.round(o.gorev) + '</b>\'inde açık' + (zor ? ' <span class="etiket d-yeni">basit enerji eşiği burada zorlanır</span>' : '');
    $('#saldiriAciklama').innerHTML = '<b>' + info.ad + '</b> ' + (secSal === 'normal' ? '' : rozet(info.d)) + '<br>' + info.acik;
  }
  $('#js').oninput = spekCiz; $('#jamGoster').onchange = spekCiz; $('#yeniRast').onclick = function () { tohum++; spekCiz(); };
  saldiriGrid(); RENDER.push(spekCiz); spekCiz();

  /* ===================================================== 5. KANAL */
  function tapCiz(cv, taps) {
    var k = kur(cv); if (!k) return; var c = k.c, w = k.w, h = k.h, pb = 18;
    c.strokeStyle = '#b9c3cf'; c.beginPath(); c.moveTo(10, h - pb); c.lineTo(w - 10, h - pb); c.stroke();
    taps.forEach(function (v, i) { var x = 28 + i * ((w - 56) / 9), y = h - pb - v * (h - pb - 14); c.strokeStyle = '#1f5fa8'; c.lineWidth = 3; c.beginPath(); c.moveTo(x, h - pb); c.lineTo(x, y); c.stroke(); c.fillStyle = '#1f5fa8'; c.beginPath(); c.arc(x, y, 4, 0, 6.3); c.fill(); c.lineWidth = 1; });
    yazi(c, 'gecikme →', w - 10, h - 6, 10, '#8896a5', 'right'); yazi(c, 'güç', 6, 8, 10, '#8896a5');
  }
  function takimCiz() {
    var k = kur($('#takim')); if (!k) return; var c = k.c, w = k.w, h = k.h, r = SIM.mulberry32(5);
    var multi = $('#kMulti').checked, cfo = $('#kCfo').checked, iq = $('#kIq').checked, gur = $('#kGur').checked;
    c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); c.strokeStyle = '#e6ebf1'; c.beginPath(); c.moveTo(w / 2, 0); c.lineTo(w / 2, h); c.moveTo(0, h / 2); c.lineTo(w, h / 2); c.stroke();
    function g() { var u = r() || 1e-12, v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
    var onceki = [[0, 0], [0, 0]], sc = Math.min(w, h) / 3.6;
    for (var n = 0; n < 700; n++) {
      var s = [(r() < 0.5 ? -1 : 1) / Math.SQRT2, (r() < 0.5 ? -1 : 1) / Math.SQRT2], a = s[0], b = s[1];
      if (multi) { var p1 = onceki[0], p2 = onceki[1]; a += 0.22 * (p1[0] * 0.36 - p1[1] * 0.93) + 0.12 * (p2[0] * 0.76 + p2[1] * 0.65); b += 0.22 * (p1[0] * 0.93 + p1[1] * 0.36) + 0.12 * (-p2[0] * 0.65 + p2[1] * 0.76); }
      onceki = [s, onceki[0]];
      if (cfo) { var th = 0.0011 * n, ca = Math.cos(th), sa = Math.sin(th), t = a * ca - b * sa; b = a * sa + b * ca; a = t; }
      if (iq) { var a2 = a + 0.17 * a, b2 = b - 0.17 * b; a = a2; b = b2 + 0.1 * a; }
      if (gur) { a += 0.06 * g(); b += 0.06 * g(); }
      c.fillStyle = 'rgba(31,95,168,.45)'; c.beginPath(); c.arc(w / 2 + a * sc, h / 2 - b * sc, 2, 0, 6.3); c.fill();
    }
  }
  function kanalCiz() { tapCiz($('#tapBugun'), [1, 0.18]); tapCiz($('#tapYarin'), [1, 0.62, 0.48, 0.22, 0.3, 0.12, 0.16, 0.05, 0.07]); takimCiz(); }
  $$('.kusur').forEach(function (e) { e.onchange = takimCiz; }); RENDER.push(kanalCiz); kanalCiz();

  /* ===================================================== 6. EŞİK */
  var esikSinif = 'tone';
  function nicelik(a, q) { var s = a.slice().sort(function (x, y) { return x - y; }), p = (s.length - 1) * q, i = Math.floor(p), u = p - i; return s[i] + (s[Math.min(s.length - 1, i + 1)] - s[i]) * u; }
  function esikCiz() {
    var fpr = 0.001 * Math.pow(200, +$('#fpr').value / 100); $('#fprD').textContent = '%' + fmt(fpr * 100, fpr < 0.01 ? 2 : 1);
    var Sk = OLC.skorlar, esik = nicelik(Sk.kalibrasyon, 1 - fpr);
    var k = kur($('#skorCv')); if (!k) return; var c = k.c, w = k.w, h = k.h, pl = 10, pr = 10, pt = 18, pb = 24, pw = w - pl - pr, ph = h - pt - pb;
    var tum = Sk.normal_test.concat(Sk[esikSinif]), lo = nicelik(tum, 0.001), hi = nicelik(tum, 0.995), NB = 60;
    function hist(a) { var H = new Array(NB).fill(0); a.forEach(function (v) { var b = Math.floor((v - lo) / (hi - lo) * NB); H[Math.max(0, Math.min(NB - 1, b))]++; }); return H.map(function (x) { return x / a.length; }); }
    var h0 = hist(Sk.normal_test), h1 = hist(Sk[esikSinif]), mx = Math.sqrt(Math.max(Math.max.apply(null, h0), Math.max.apply(null, h1)));
    [[h0, 'rgba(46,125,84,.65)'], [h1, SRENK[esikSinif] + 'aa']].forEach(function (z) { c.fillStyle = z[1]; z[0].forEach(function (v, i) { var bh = Math.sqrt(v) / mx * ph; c.fillRect(pl + i * pw / NB, pt + ph - bh, pw / NB - 1, bh); }); });
    var ex = pl + (esik - lo) / (hi - lo) * pw; c.strokeStyle = '#1c2733'; c.lineWidth = 2; c.setLineDash([6, 4]); c.beginPath(); c.moveTo(ex, pt - 4); c.lineTo(ex, pt + ph); c.stroke(); c.setLineDash([]); c.lineWidth = 1;
    yazi(c, 'eşik', ex + 5, pt, 11, '#1c2733'); yazi(c, 'anomali skoru →  (dikey eksen kök ölçekli)', pl + pw / 2, h - 8, 10, '#8896a5', 'center');
    yazi(c, '■ normal', pl, 8, 11, '#2E7D54'); yazi(c, '■ ' + esikSinif, pl + 70, 8, 11, SRENK[esikSinif]);
    var gercek = Sk.normal_test.filter(function (v) { return v > esik; }).length / Sk.normal_test.length * 100;
    $('#esikSonuc').innerHTML = 'Gerçekleşen yanlış alarm (ayrı normal testte): <b>%' + fmt(gercek, 2) + '</b> &nbsp;·&nbsp; Yakalama: ' + SINIF.map(function (s) { return '<span style="color:' + SRENK[s] + ';font-weight:700">' + s + ' %' + fmt(Sk[s].filter(function (v) { return v > esik; }).length / Sk[s].length * 100, 1) + '</span>'; }).join(' · ');
  }
  sekmeler($('#esikSinif'), SINIF.map(function (s) { return { id: s, ad: s, renk: SRENK[s] }; }), esikSinif, function (s) { esikSinif = s; esikCiz(); });
  $('#fpr').value = 74; $('#fpr').oninput = esikCiz; RENDER.push(esikCiz); esikCiz();

  /* ===================================================== 7. PROTOKOL */
  var sakli = 'protokol';
  function aileCiz() {
    var g = $('#aileGrid'); g.innerHTML = '';
    AILE.forEach(function (a) {
      var d = el('div', 'aile' + (a.id === sakli ? ' sakli' : ''), '<h4>' + a.ad + (a.id === sakli ? ' · SAKLI' : '') + '</h4><div class="kucuk">' + a.s.filter(function (x) { return x !== 'normal'; }).map(function (x) { return SAL[x].ad; }).join('<br>') + '</div>');
      d.style.cursor = 'pointer'; d.onclick = function () { sakli = a.id; aileCiz(); }; g.appendChild(d);
    });
    function ad(a) { return a.s.filter(function (x) { return x !== 'normal'; }).map(function (x) { return SAL[x].ad.toLowerCase(); }).join(', '); }
    var s = AILE.filter(function (a) { return a.id === sakli; })[0], bil = AILE.filter(function (a) { return a.id !== sakli; });
    $('#aileSonuc').innerHTML = '<div class="tablo-kutu"><table><tr><th>Aşama</th><th>Eğitimde ne görür?</th><th>Testte ne beklenir?</th></tr>' +
      '<tr><td><b>Saldırı dedektörü</b></td><td>Yalnızca <b>normal</b> kayıtlar (saldırı görmez)</td><td><b>' + ad(s) + '</b> "anormal" bulunmalı</td></tr>' +
      '<tr><td><b>Eşik</b></td><td>Ayrı normal kalibrasyon kayıtları</td><td>Yeni kayıtta yanlış alarm hedefe yakın kalmalı</td></tr>' +
      '<tr><td><b>Tür sınıflandırıcı</b></td><td>Bilinen aileler: ' + bil.map(ad).join('; ') + '</td><td>Saklanan aile için <b>"bilmiyorum"</b> demeli; bilinenleri doğru türe atamalı</td></tr></table></div>' +
      '<p class="kucuk soluk" style="margin:8px 0 0">Sonra sıradaki aile saklanır; dört ailenin hepsi için tekrarlanır ve sonuçlar ayrı ayrı raporlanır.</p>';
  }
  aileCiz();
  (function bloklar() {
    var r = SIM.mulberry32(9), h = ''; for (var i = 0; i < 96; i++) h += '<i style="background:' + (r() < 0.7 ? '#1f5fa8' : '#c0392b') + '"></i>'; $('#blokBugun').innerHTML = h;
    var ad = ['Kayıt A', 'Kayıt B', 'Kayıt C', 'Kayıt D'], rk = ['#1f5fa8', '#1f5fa8', '#e8a33d', '#c0392b'], g = '';
    for (var j = 0; j < 4; j++) { g += '<div style="margin:3px 8px 3px 0"><div class="kucuk soluk">' + ad[j] + '</div><div class="bloklar" style="margin:0">'; for (var q = 0; q < 12; q++) g += '<i style="background:' + rk[j] + '"></i>'; g += '</div></div>'; }
    $('#blokYarin').innerHTML = g;
  })();

  /* ===================================================== 8. CUSUM */
  var cTohum = 3, cFa = 0.01;
  function cusumCiz() {
    var mu = +$('#mu').value; $('#muD').textContent = fmt(mu, 1);
    var r = SIM.mulberry32(cTohum * 31 + 1), T = 30000, KK = mu / 2, i;
    function g() { var u = r() || 1e-12, v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
    var kal = [], test = []; for (i = 0; i < T; i++) kal.push(g()); for (i = 0; i < T; i++) test.push(g());
    function birik(x, h) { var S = 0; return x.map(function (v) { S = Math.max(0, Math.min(h + 1, S + v - KK)); return S; }); }
    function oran(x, e) { var n = 0; for (var j = 0; j < x.length; j++) if (x[j] > e) n++; return n / x.length; }
    /* iki yöntemin eşiği de YALNIZ normal veriden, aynı yanlış alarm hedefine göre */
    var sirali = kal.slice().sort(function (a, b) { return a - b; }), ESIK = sirali[Math.floor((1 - cFa) * (T - 1))];
    var lo = 0, hi = 60; for (var it = 0; it < 22; it++) { var m = (lo + hi) / 2; if (oran(birik(kal, m), m) > cFa) lo = m; else hi = m; }
    var H = hi, d = 0, st = [], sk = [];
    for (i = 0; i < T; i++) { var z = r(); d = d ? (z < 0.07 ? 0 : 1) : (z < 0.025 ? 1 : 0); st.push(d); sk.push(g() + mu * d); }
    var cs = birik(sk, H);
    function olc(alarm) {
      var obek = 0, yak = 0, gec = 0, kap = 0, sal = 0, i = 0;
      while (i < T) {
        if (st[i]) { obek++; var j = i, bul = -1; while (j < T && st[j]) { sal++; if (alarm(j)) { kap++; if (bul < 0) bul = j - i; } j++; } if (bul >= 0) { yak++; gec += bul; } i = j; }
        else i++;
      }
      return { yak: yak / obek * 100, gec: yak ? gec / yak : 0, kap: kap / sal * 100 };
    }
    var tek = olc(function (i) { return sk[i] > ESIK; }), cum = olc(function (i) { return cs[i] > H; });
    var ya1 = oran(test, ESIK) * 100, ya2 = oran(birik(test, H), H) * 100;
    $('#cusumTablo').innerHTML = '<tr><th>Yöntem</th><th class="sayi">Saldırı süresince alarmın açık olduğu oran</th><th class="sayi">En az bir kez yakalanan saldırı öbeği</th><th class="sayi">İlk alarma kadar gecikme (pencere)</th><th class="sayi">Saldırısız veride yanlış alarm</th></tr>' +
      '<tr><td>Bugün: tek pencere</td><td class="sayi">%' + fmt(tek.kap, 0) + '</td><td class="sayi">%' + fmt(tek.yak, 0) + '</td><td class="sayi">' + fmt(tek.gec, 1) + '</td><td class="sayi">%' + fmt(ya1, 1) + '</td></tr>' +
      '<tr class="vurgu"><td><b>Yarın: CUSUM (biriktirerek)</b></td><td class="sayi"><b>%' + fmt(cum.kap, 0) + '</b></td><td class="sayi">%' + fmt(cum.yak, 0) + '</td><td class="sayi">' + fmt(cum.gec, 1) + '</td><td class="sayi">%' + fmt(ya2, 1) + '</td></tr>';
    var k = kur($('#cusumCv')); if (!k) return; var c = k.c, w = k.w, h = k.h, n = 320, pl = 8, pw = w - 16, h1 = h * 0.46, h2 = h * 0.46, y2 = h - h2;
    function X(i) { return pl + pw * i / (n - 1); }
    for (i = 0; i < n; i++) if (st[i]) { c.fillStyle = 'rgba(192,57,43,.12)'; c.fillRect(X(i), 0, pw / n + 1, h); }
    var alt = -3.5, ust = Math.max(5, mu + 3.2); function Y1(v) { return 4 + (h1 - 8) * (1 - (Math.max(alt, Math.min(ust, v)) - alt) / (ust - alt)); }
    c.strokeStyle = '#1f5fa8'; c.beginPath(); for (i = 0; i < n; i++) { if (i) c.lineTo(X(i), Y1(sk[i])); else c.moveTo(X(i), Y1(sk[i])); } c.stroke();
    c.strokeStyle = '#1c2733'; c.setLineDash([5, 4]); c.beginPath(); c.moveTo(pl, Y1(ESIK)); c.lineTo(pl + pw, Y1(ESIK)); c.stroke(); c.setLineDash([]);
    yazi(c, 'Bugün: her pencerenin skoru ve sabit eşik', pl + 4, 11, 11, '#33475b');
    var mx = H + 2; function Y2(v) { return y2 + (h2 - 6) * (1 - v / mx); }
    c.strokeStyle = '#2E7D54'; c.lineWidth = 2; c.beginPath(); for (i = 0; i < n; i++) { if (i) c.lineTo(X(i), Y2(cs[i])); else c.moveTo(X(i), Y2(cs[i])); } c.stroke(); c.lineWidth = 1;
    c.strokeStyle = '#1c2733'; c.setLineDash([5, 4]); c.beginPath(); c.moveTo(pl, Y2(H)); c.lineTo(pl + pw, Y2(H)); c.stroke(); c.setLineDash([]);
    yazi(c, 'Yarın: biriken kanıt (CUSUM) ve eşik', pl + 4, y2 + 6, 11, '#33475b');
  }
  sekmeler($('#cusumFa'), [{ id: '0.01', ad: 'yanlış alarm hedefi %1' }, { id: '0.05', ad: '%5' }], '0.01', function (f) { cFa = +f; cusumCiz(); });
  $('#mu').oninput = cusumCiz; $('#cusumYeni').onclick = function () { cTohum++; cusumCiz(); };
  RENDER.push(cusumCiz); cusumCiz();

  /* ===================================================== 10. YOL HARİTASI */
  var FAZ = [
    { id: 'P0', ad: 'P0 · ISAC deneme (git/gitme)', b: 1, s: 3, hedef: 'İki göz gerçekten birbirini tamamlıyor mu?', g: ['Küçük ISAC-OFDM + yankı üreteci (NumPy)', 'Haberleşme ve algılama saldırıları, jammer konumu', 'Yalnız-haberleşme, yalnız-algılama, VEYA, skor birleştirme; aynı yanlış alarm', 'Aile × göz × güç tablosu: kurtarma ve ikisi de kaçırdı oranları', 'Sahte hedefte kaçırma oranını ölç (sınır olarak)', 'Danışmanla karar toplantısı'], c: 'Kısa deneme raporu', k: 'Birleştirme VEYA\'dan fazlasını veriyor mu? Vermiyorsa yön değiştir.' },
    { id: 'F0', ad: 'F0 · Deney altyapısı', b: 4, s: 1, hedef: 'Mevcut veriyle güçlü, tekrarlanabilir bir temel.', g: ['feat() ve model kodunu notebook\'tan modüllere taşı', 'I + Q öznitelikleri ekle', 'Kayıt bazlı bölme ve normalden eşik kalibrasyonu', 'AUROC, TPR@FPR metrik modülü; çok tohum', 'Tüm 4 türü sırayla sakla; enerji, LOF, Mahalanobis baz çizgileri'], c: 'Güçlendirilmiş "bugünkü sistem" sonuç tablosu', k: 'Mevcut yöntem baz çizgilere karşı nerede duruyor?' },
    { id: 'F1', ad: 'F1 · Gerçekçi sinyal ve kanal', b: 5, s: 3, hedef: '1 kHz tondan OFDM\'e geçiş.', g: ['OFDM üreteci (pilot, senkron bloğu, trafik aç/kapa)', 'Çok yollu değişen kanal, Doppler, CFO, IQ dengesizliği', 'dB olarak kalibre jammer gücü', 'Yapılandırma dosyalarıyla tek komutta veri üretimi', 'GNU Radio ile bir OFDM çapraz kontrol şeması'], c: 'Yeni veri seti v1', k: 'Yeni veride sistem hâlâ çalışıyor mu? (Düşüş beklenir.)' },
    { id: 'F2', ad: 'F2 · Saldırı kataloğu', b: 7, s: 3, hedef: '4 türden ~10 türe, 4 aileye.', g: ['Çoklu ton, frekans atlama, gerçek aç/kapa darbe', 'Pilot-farkında ve senkron-hizalı saldırılar', 'Reaktif ve Markov saldırgan', 'Her saldırı için fiziksel imza belgesi ve görsel kontrol', 'Aile etiketleri'], c: 'Saldırı kataloğu + veri seti v2', k: 'Enerji eşiğinin kaçırdığı saldırılar var mı? (Olmalı.)' },
    { id: 'F3', ad: 'F3 · Modeller ve protokol', b: 10, s: 4, hedef: 'Dürüst "görülmemiş saldırı" karşılaştırması.', g: ['EIF, LOF, OCSVM, otoenkoder, Deep SVDD', 'Hong-tipi karar ağacı → Isolation Forest hibriti', 'max-logit / enerji skoru ile "bilmiyorum"', 'Tür bazlı ve aile bazlı saklama döngüsü', 'Küçük 1D-CNN karşılaştırması'], c: 'Ana sonuç tabloları (E1–E5, E8, E9)', k: 'Net bir avantaj var mı? Yoksa makale kıyas/protokol makalesi olur.' },
    { id: 'F4', ad: 'F4 · Dış doğrulama (açık veri)', b: 13, s: 3, hedef: 'Kendi simülasyonumuzun dışına çık.', g: ['Alhazbi ve uygun diğer açık veri setleri için okuyucu', 'Kayıt/ortam dışı ve eşik aktarım analizi', 'Simülasyondan gerçeğe düşüşü raporla ve azaltmayı dene'], c: 'Aktarım tabloları (E6, E7)', k: 'Sonuçlar gerçek veride anlamlı mı?' },
    { id: 'F4b', ad: 'F4b · SDR ölçümü (isteğe bağlı)', b: 14, s: 4, ek: true, hedef: 'Kendi gerçek verimiz.', g: ['Danışman/üniversite onayı; kablolu veya ekranlı düzenek', 'Verici + jammer + alıcı ile kısa ölçüm kampanyası', 'Gerçek veride E2, E6, E7 tekrarı'], c: 'Kendi ölçüm verimiz', k: 'Donanım ve izin var mı?' },
    { id: 'F5', ad: 'F5 · Zaman ve hız', b: 15, s: 2, hedef: 'Sıralı karar ve ölçülmüş maliyet.', g: ['CUSUM/HMM; gecikme–yanlış alarm eğrisi', 'Reaktif/Markov saldırgan altında test', 'Her yöntem için ms/pencere ve bellek'], c: 'E10, E11', k: 'Biriktirme gerçekten kazandırıyor mu?' },
    { id: 'F6', ad: 'F6 · Yazım (konferans)', b: 16, s: 4, hedef: 'Bildiri ve açık kod.', g: ['Güncel yenilik taraması (IEEE Xplore, Scopus)', 'Taslak, şekiller, tablolar', 'Kod ve veri üretecini yayınla', 'Danışman/ekip incelemesi ve gönderim'], c: 'Gönderilmiş bildiri + açık depo', k: '—' },
    { id: 'F7', ad: 'F7 · Dergi sürümü (isteğe bağlı)', b: 19, s: 4, ek: true, hedef: 'Genişletilmiş sürüm.', g: ['Ek saldırılar (RIS tabanlı veya OTFS)', 'Genişletilmiş deneyler', 'Dergi taslağı'], c: 'Dergi gönderimi', k: '—' }
  ];
  var secFaz = 'P0';
  function anahtar(f, i) { return 'plan-gorev-' + f + '-' + i; }
  function oku(k) { try { return localStorage.getItem(k) === '1'; } catch (e) { return false; } }
  function yaz(k, v) { try { localStorage.setItem(k, v ? '1' : '0'); } catch (e) { /* saklanamazsa yalnızca sayfada kalır */ } }
  var bellek = {};
  function bitti(f, i) { var k = anahtar(f, i); return (k in bellek) ? bellek[k] : oku(k); }
  function yol() {
    var g = $('#gantt'); g.innerHTML = '';
    var bas = el('div', 'g-satir', '<span class="kucuk soluk">Faz</span><div style="display:grid;grid-template-columns:repeat(22,1fr);font-size:11px;color:#8896a5;text-align:center">' + Array.from({ length: 22 }, function (_, i) { return '<span>' + (i + 1) + '</span>'; }).join('') + '</div>'); bas.style.cursor = 'default'; g.appendChild(bas);
    var top = 0, bit = 0;
    FAZ.forEach(function (f) {
      var n = f.g.filter(function (_, i) { return bitti(f.id, i); }).length; if (!f.ek) { top += f.g.length; bit += n; }
      var s = el('div', 'g-satir' + (f.id === secFaz ? ' secili' : ''), '<span class="g-ad kucuk">' + f.ad + (n === f.g.length ? ' ✔' : '') + '</span><div class="g-iz"><div class="g-bar' + (f.ek ? ' ek' : '') + '" style="left:' + ((f.b - 1) / 22 * 100) + '%;width:' + (f.s / 22 * 100) + '%">' + n + '/' + f.g.length + '</div></div>');
      s.onclick = function () { secFaz = f.id; yol(); }; g.appendChild(s);
    });
    $('#ilerBar').style.width = (top ? bit / top * 100 : 0) + '%'; $('#ilerYazi').textContent = bit + ' / ' + top + ' zorunlu görev tamamlandı';
    var f = FAZ.filter(function (x) { return x.id === secFaz; })[0], det = $('#fazDetay');
    det.innerHTML = '<h3 style="margin-top:0">' + f.ad + ' <span class="kucuk soluk">hafta ' + f.b + '–' + (f.b + f.s - 1) + '</span></h3><p>' + f.hedef + '</p><div id="gorevler"></div><div class="izgara g2 kucuk" style="margin-top:10px"><div><b>Çıktı:</b> ' + f.c + '</div><div><b>Karar kapısı:</b> ' + f.k + '</div></div>';
    f.g.forEach(function (m, i) {
      var l = el('label', 'gorev' + (bitti(f.id, i) ? ' bitti' : ''), '<input type="checkbox"' + (bitti(f.id, i) ? ' checked' : '') + '><span>' + m + '</span>');
      l.querySelector('input').onchange = function () { bellek[anahtar(f.id, i)] = this.checked; yaz(anahtar(f.id, i), this.checked); yol(); };
      $('#gorevler', det).appendChild(l);
    });
  }
  yol();

  /* ===================================================== 11-13 */
  $('#hedefAgac').innerHTML = [
    ['src/sinyal/        ofdm.py, kanal.py, uretec.py', 'yeni'], ['src/sinyal/        saldirilar.py (genişletilmiş)', 'gel'],
    ['src/ozellik/       oznitelik.py (I+Q)', 'gel'], ['src/modeller/      dedektorler.py, derin_baz.py', 'yeni'],
    ['src/modeller/      tur_siniflandirici.py', 'ayni'], ['src/protokol/      bolme.py, esik.py, metrik.py', 'yeni'],
    ['src/zaman/         cusum.py', 'yeni'], ['experiments/       E1 … E11 yapılandırmaları', 'yeni'],
    ['dis_veri/          açık veri okuyucuları', 'yeni'], ['gnuradio/          OFDM şeması (eski 5 şema korunur)', 'gel'],
    ['paper/             makale taslağı ve şekiller', 'yeni'], ['docs/              raporlar', 'ayni']
  ].map(function (r) { return '<span style="color:var(--' + r[1] + ')">■</span> ' + r[0]; }).join('\n');
  var E = [
    ['E1', 'Tür sınıflandırma (bilinen türler)', 'var', 'Karışıklık matrisi'], ['E2', 'Her tür sırayla saklanır', 'kısmen', 'AUROC, TPR@FPR tablosu'],
    ['E3', 'Her aile sırayla saklanır', 'yok', 'Aile bazlı tablo'], ['E4', 'Eşik yalnız normalden; gerçekleşen yanlış alarm', 'yok', 'Eşik duyarlılık eğrisi'],
    ['E5', 'Jammer gücü taraması (dB)', 'yok', 'TPR – J/S eğrisi'], ['E6', 'Kayıt/kanal dışı ve eşik aktarımı', 'yok', 'Çapraz ortam tablosu'],
    ['E7', 'Dış veri / SDR', 'yok', 'Aktarım tablosu'], ['E8', 'Baz çizgi karşılaştırması', 'yok', 'Ana karşılaştırma tablosu'],
    ['E9', 'Ablasyon: I / I+Q, pencere, öznitelik grupları', 'yok', 'Ablasyon tablosu'], ['E10', 'Hız ve bellek', 'yok', 'ms/pencere, KB'],
    ['E11', 'Reaktif/Markov saldırgan + sıralı karar', 'yok', 'Gecikme – yanlış alarm eğrisi'],
    ['E12', 'Aile × göz × güç: kurtarma ve ikisi de kaçırdı', 'yok', 'Ana tamamlayıcılık tablosu'], ['E13', 'Birleştirme yöntemleri, aynı toplam yanlış alarmda', 'yok', 'VEYA / skor / öznitelik kıyası'],
    ['E14', 'Jammer konumu taraması', 'yok', 'Kapsama haritası'], ['E15', 'Sahte hedef ve hız aldatma: sınırın ölçümü', 'yok', 'Yakalama – yanlış alarm']
  ];
  $('#deneyTablo').innerHTML = '<tr><th>Deney</th><th>Ne sorulacak</th><th>Bugün</th><th>Makaledeki çıktı</th></tr>' + E.map(function (r) {
    var d = r[2] === 'var' ? 'ayni' : r[2] === 'kısmen' ? 'gel' : 'yeni';
    return '<tr><td><b>' + r[0] + '</b></td><td>' + r[1] + '</td><td><span class="etiket d-' + d + '">' + r[2] + '</span></td><td>' + r[3] + '</td></tr>';
  }).join('');
  var R = [
    ['Birleştirme basit bir VEYA\'ya iner', 'P0\'da ölçülür; öyleyse katkıyı tamamlayıcılık ölçümüne kaydır ya da yön değiştir.'],
    ['Sahte hedef iki gözde de ayırt edilemez (tek anten)', 'Bu bir sınır olarak dürüstçe raporlanır; zamansal tutarlılık denenir; çok anten gelecek iş.'],
    ['Secure-ISAC yayına dönüşür', 'Depoyu düzenli kontrol et, atıf yap, farkı net tut; gönderimden önce taramayı yinele.'],
    ['Güç asimetrisi: algılama tarafı çok daha kırılgan, tek göz baskın çıkar', 'Güçleri konumdan tutarlı hesapla; baskınlığı bir bulgu olarak raporla.'],
    ['Literatürde benzer çalışma çıkması (Hong 2023, Chong 2026, "Holding the Line" okunamadı)', 'Başlamadan bu üçünü oku; katkıyı protokol + katalog + doğrulamaya dayandır; yazımdan önce taramayı tazele.'],
    ['OFDM\'e geçince başarı düşer', 'Beklenen ve değerli bir bulgu: hangi saldırıda, hangi güçte düştüğünü raporla.'],
    ['Yeni yöntem baz çizgileri geçemez', 'Makale "kıyas ve protokol" makalesi olur; yine yayınlanabilir bir türdür.'],
    ['Donanım yok', 'Açık veriyle dış doğrulama; sim-to-real iddiasını sınırlı tut.'],
    ['Açık I/Q verisi az (Alhazbi yalnız ton ve Gauss)', 'Kapsamı o türlerle sınırlı raporla; diğerleri için simülasyon olduğunu açıkça yaz.'],
    ['"NR değil, 6G neresi?" sorusu', '"6G-yönelimli, NR-benzeri" de; ızgaraya hizalı saldırıların gerekçesini ve sınırlarını açıkça yaz.'],
    ['Süre uzar', 'F4b ve F7 isteğe bağlı; asgari makale F0–F3 + F4 (açık veri).']
  ];
  $('#riskTablo').innerHTML = '<tr><th>Risk</th><th>Planımız</th></tr>' + R.map(function (r) { return '<tr><td>' + r[0] + '</td><td>' + r[1] + '</td></tr>'; }).join('');

  /* ===================================================== gezinme */
  var linkler = $$('nav.yan a'), io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) linkler.forEach(function (a) { a.classList.toggle('aktif', a.getAttribute('href') === '#' + e.target.id); }); }); }, { rootMargin: '-25% 0px -65% 0px' });
  $$('main section').forEach(function (s) { io.observe(s); });
  var zaman = null; addEventListener('resize', function () { clearTimeout(zaman); zaman = setTimeout(function () { RENDER.forEach(function (f) { f(); }); }, 120); });
  $$('details').forEach(function (d) { d.addEventListener('toggle', function () { RENDER.forEach(function (f) { f(); }); }); });
})();

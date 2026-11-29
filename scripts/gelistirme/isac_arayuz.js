/* "İki göz" demosu. ISAC (isac_core.js) ve plan.js sonrasında yüklenir. */
(function () {
  'use strict';
  var I = window.ISAC;
  function $(s) { return document.querySelector(s); }
  var TUR = [
    ['yok', 'Saldırı yok', 'Yalnız hedefler, sabit yansıtıcılar ve gürültü.'],
    ['barrage', 'Geniş bant gürültü', 'Her yere gürültü: hangi alıcıya ulaşırsa onun gözünde belirgin.'],
    ['pilot', 'Pilot-farkında', 'Yalnız pilot kaynaklarını bozar: haberleşme çöker, algılamada neredeyse iz bırakmaz.'],
    ['reaktif', 'Reaktif', 'Trafik gördükten bir sembol sonra saldırır.'],
    ['ton', 'Tek ton', 'Algılama haritasında veri sembolleri rastgele olduğu için çizgi değil, gürültü tabanı artışı olarak görünür.'],
    ['supurme', 'Süpürme', 'Frekansı sürekli değişen dar bantlı saldırı.'],
    ['sahte', 'Sahte hedef (kopya)', 'Gerçek yankıyla aynı yapıda gecikmiş kopya: algılama ONU HEDEF SANAR; haberleşme bir yansıma daha sanar.'],
    ['doppler', 'Hız aldatma', 'Gerçek bir hedefin yanında farklı hızda sahte bir iz üretir.']
  ];
  var tur = 'sahte', tohum = 4, esik = null;
  function kur(cv) {
    var w = cv.clientWidth; if (!w) return null;
    var h = parseFloat(cv.style.height) || cv.clientHeight, dpr = window.devicePixelRatio || 1;
    cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr);
    var c = cv.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, h); return { c: c, w: w, h: h };
  }
  function yazi(c, t, x, y, boy, renk, hiza) { c.font = (boy || 11) + 'px system-ui,Segoe UI,Arial'; c.fillStyle = renk; c.textAlign = hiza || 'left'; c.textBaseline = 'middle'; c.fillText(t, x, y); }
  function renk(t) {
    t = Math.max(0, Math.min(1, t)); var d = [[12, 20, 45], [31, 80, 150], [40, 160, 150], [235, 205, 80], [255, 245, 200]], i = Math.min(3, Math.floor(t * 4)), u = t * 4 - i;
    return [0, 1, 2].map(function (j) { return Math.round(d[i][j] + (d[i + 1][j] - d[i][j]) * u); });
  }
  function ayar(seed) { return { seed: seed, gNB: $('#iGnb').checked, UE: $('#iUe').checked, jsAlg: +$('#iJsA').value, jsHab: +$('#iJsH').value }; }

  var HB = 18; /* gösterilen hız kutusu yarı genişliği */
  function haritaCiz(f) {
    var k = kur($('#rdCv')); if (!k) return; var c = k.c, w = k.w, h = k.h, pl = 46, pb = 26, pw = w - pl - 6, ph = h - pb - 6;
    var nx = f.NR, ny = HB * 2 + 1, off = document.createElement('canvas'); off.width = nx; off.height = ny;
    var oc = off.getContext('2d'), img = oc.createImageData(nx, ny), mid = f.M / 2, lo = esik ? esik.taban - 6 : f.taban - 6;
    for (var x = 0; x < nx; x++) for (var y = 0; y < ny; y++) {
      var col = renk((f.harita[x][mid + HB - y] - lo) / 52), p = (y * nx + x) * 4; img.data[p] = col[0]; img.data[p + 1] = col[1]; img.data[p + 2] = col[2]; img.data[p + 3] = 255;
    }
    oc.putImageData(img, 0, 0); c.imageSmoothingEnabled = false; c.drawImage(off, pl, 6, pw, ph);
    function X(R) { return pl + (R / f.DR + 0.5) / nx * pw; } function Y(v) { return 6 + (HB - v / f.DV + 0.5) / ny * ph; }
    f.hedefler.forEach(function (t) { c.strokeStyle = '#fff'; c.lineWidth = 2; c.beginPath(); c.arc(X(t.R), Y(t.v), 8, 0, 6.3); c.stroke(); });
    if ($('#iGnb').checked) f.sahteler.forEach(function (t) { c.strokeStyle = '#ff4d4d'; c.setLineDash([3, 3]); c.lineWidth = 2.5; c.beginPath(); c.arc(X(t.R), Y(t.v), 10, 0, 6.3); c.stroke(); c.setLineDash([]); });
    c.lineWidth = 1;
    [0, 50, 100, 150, 200].forEach(function (r) { yazi(c, r + ' m', X(r), h - 15, 10, '#6b7a8a', 'center'); });
    [-60, 0, 60].forEach(function (v) { yazi(c, (v > 0 ? '+' : '') + v, pl - 5, Y(v), 10, '#6b7a8a', 'right'); });
    yazi(c, 'mesafe →', pl + pw / 2, h - 4, 10, '#6b7a8a', 'center'); yazi(c, 'hız (m/s)', 2, 12, 10, '#6b7a8a');
  }
  function takimCiz(f) {
    var k = kur($('#hbCv')); if (!k) return; var c = k.c, w = k.w, h = k.h, s = Math.min(w, h) / 3.0;
    c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); c.strokeStyle = '#e6ebf1'; c.beginPath(); c.moveTo(w / 2, 0); c.lineTo(w / 2, h); c.moveTo(0, h / 2); c.lineTo(w, h / 2); c.stroke();
    c.fillStyle = 'rgba(31,95,168,.5)'; f.takim.forEach(function (p) { c.beginPath(); c.arc(w / 2 + Math.max(-1.45, Math.min(1.45, p[0])) * s, h / 2 - Math.max(-1.45, Math.min(1.45, p[1])) * s, 1.8, 0, 6.3); c.fill(); });
  }
  function goz(ad, nedenler, ulasti) {
    var gordu = nedenler.length > 0;
    return '<div style="border:2px solid ' + (gordu ? '#c0392b' : '#b9c3cf') + ';border-radius:10px;padding:10px 12px;background:' + (gordu ? '#fdecea' : '#f5f7fa') + '"><b>' + ad + '</b><div style="font-size:1.15rem;font-weight:800;color:' + (gordu ? '#c0392b' : '#5b6b7c') + '">' + (gordu ? 'ALARM' : 'sessiz') + '</div><div class="kucuk">' + (gordu ? nedenler.join(', ') : 'normalden ayırt edilemiyor') + (ulasti ? '' : '<br><span class="soluk">(jammer bu alıcıya ulaşmıyor)</span>') + '</div></div>';
  }
  function ciz() {
    if (!esik) return;
    $('#iJsAD').textContent = $('#iJsA').value + ' dB'; $('#iJsHD').textContent = $('#iJsH').value + ' dB';
    var f = I.cerceve(tur, ayar(tohum)), d = I.karar(f, esik);
    haritaCiz(f); takimCiz(f);
    var herhangi = d.alg.length || d.hab.length;
    $('#iKarar').innerHTML = goz('Algılama gözü', d.alg, $('#iGnb').checked || tur === 'yok') + goz('Haberleşme gözü', d.hab, $('#iUe').checked || tur === 'yok') +
      '<div style="border:2px solid ' + (herhangi ? '#c0392b' : '#b9c3cf') + ';border-radius:10px;padding:10px 12px;background:#fff"><b>Birleşik (biri yeterse)</b><div style="font-size:1.15rem;font-weight:800;color:' + (herhangi ? '#c0392b' : (tur === 'yok' ? '#2E7D54' : '#a12b20')) + '">' + (herhangi ? 'ALARM' : (tur === 'yok' ? 'sessiz (doğru)' : 'İKİSİ DE KAÇIRDI')) + '</div></div>';
    $('#iAlt').innerHTML = 'Hata vektörü (EVM): %' + f.evm.toFixed(1).replace('.', ',') + ' · algılanan tepe sayısı: ' + f.tepeSayisi + ' · gerçek hedef: ' + f.hedefler.length + ' (beyaz halka)' + (f.sahteler.length && $('#iGnb').checked ? ' · sahte: kırmızı halka' : '');
    $('#iAciklama').innerHTML = '<b>' + TUR.filter(function (t) { return t[0] === tur; })[0][1] + ':</b> ' + TUR.filter(function (t) { return t[0] === tur; })[0][2];
    $('#iSayim').innerHTML = '';
  }
  function say() {
    if (!esik) return; $('#iSayim').innerHTML = '<span class="soluk">hesaplanıyor…</span>';
    setTimeout(function () {
      var n = 60, a = 0, h = 0, v = 0;
      for (var k = 0; k < n; k++) { var d = I.karar(I.cerceve(tur, ayar(900 + k)), esik); if (d.alg.length) a++; if (d.hab.length) h++; if (d.alg.length || d.hab.length) v++; }
      function y(x) { return '%' + Math.round(x / n * 100); }
      $('#iSayim').innerHTML = '<b>60 farklı sahnede alarm oranı:</b> algılama ' + y(a) + ' · haberleşme ' + y(h) + ' · birleşik ' + y(v) + (tur === 'yok' ? ' <span class="soluk">(saldırı yok: bunlar yanlış alarm)</span>' : ' · <b style="color:#a12b20">ikisi de kaçırdı ' + y(n - v) + '</b>');
    }, 30);
  }
  var kap = $('#iTur');
  TUR.forEach(function (t) {
    var b = document.createElement('button'); b.type = 'button'; b.className = 'sekme' + (t[0] === tur ? ' secili' : ''); b.textContent = t[1];
    b.onclick = function () { Array.prototype.forEach.call(kap.children, function (x) { x.classList.remove('secili'); }); b.classList.add('secili'); tur = t[0]; ciz(); };
    kap.appendChild(b);
  });
  ['iGnb', 'iUe'].forEach(function (id) { $('#' + id).onchange = ciz; });
  ['iJsA', 'iJsH'].forEach(function (id) { $('#' + id).oninput = ciz; });
  $('#iYeni').onclick = function () { tohum++; ciz(); }; $('#iSay').onclick = say;
  var basladi = false;
  function basla() { if (basladi) return; basladi = true; $('#iKarar').innerHTML = '<span class="soluk">Eşikler yalnız normal sahnelerden hesaplanıyor…</span>'; setTimeout(function () { esik = I.kalibre(40); ciz(); }, 60); }
  if ('IntersectionObserver' in window) { var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { basla(); io.disconnect(); } }); }, { rootMargin: '600px' }); io.observe($('#iki-goz')); } else basla();
  var z = null; window.addEventListener('resize', function () { clearTimeout(z); z = setTimeout(ciz, 150); });
})();

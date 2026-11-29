/* Kalibrasyon demosu: öğretici, Gauss skorlu oyuncak model. Gerçek veri değildir. */
(function (kok) {
  'use strict';
  function ureteç(t) { return function () { t |= 0; t = t + 0x6D2B79F5 | 0; var x = Math.imul(t ^ t >>> 15, 1 | t); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; }; }
  function phi(x) { /* standart normal dağılım fonksiyonu */
    var t = 1 / (1 + 0.2316419 * Math.abs(x)), d = 0.3989423 * Math.exp(-x * x / 2);
    var p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))));
    return x > 0 ? 1 - p : p;
  }
  /* n: kalibrasyon penceresi, rho: ardışık pencere bağımlılığı, kir: kalibrasyondaki jammer'lı oran,
     alfa: hedef yanlış alarm, kayma: saldırının skoru kaç sigma artırdığı */
  function dene(n, rho, kir, alfa, kayma, tekrar, tohum) {
    var R = ureteç(tohum || 7), yedek = null;
    function z() { if (yedek !== null) { var y = yedek; yedek = null; return y; } var u = 1 - R(), v = R(), r = Math.sqrt(-2 * Math.log(u)); yedek = r * Math.sin(6.283185307 * v); return r * Math.cos(6.283185307 * v); }
    var k = Math.ceil((n + 1) * (1 - alfa)), fa = [], yak = [], s = new Float64Array(n), kok1 = Math.sqrt(1 - rho * rho);
    /* kirlenme ardışık bir blok olarak gelir (jammer bir süre açık kalır) */
    var kn = Math.round(n * kir);
    for (var t = 0; t < tekrar; t++) {
      var x = z(), bas = Math.floor(R() * Math.max(1, n - kn + 1));
      for (var i = 0; i < n; i++) { x = rho * x + kok1 * z(); s[i] = x + (i >= bas && i < bas + kn ? kayma : 0); }
      var esik = Infinity;
      if (k <= n) { var sirali = Float64Array.from(s); sirali.sort(); esik = sirali[k - 1]; }
      fa.push(esik === Infinity ? 0 : 1 - phi(esik));
      yak.push(esik === Infinity ? 0 : 1 - phi(esik - kayma));
    }
    function ortanca(a) { var b = a.slice().sort(function (p, q) { return p - q; }); return b[Math.floor(b.length / 2)]; }
    return {
      fa: fa, ortancaFA: ortanca(fa), ortFA: fa.reduce(function (a, b) { return a + b; }, 0) / tekrar,
      asan: fa.filter(function (v) { return v > 2 * alfa; }).length / tekrar, yakalama: ortanca(yak), esikYok: k > n
    };
  }
  function tasinan(fark, alfa) { /* eski sahada seçilen eşik, skorları 'fark' sigma kaymış yeni sahada */
    var a = 0, b = 6; for (var i = 0; i < 60; i++) { var m = (a + b) / 2; if (1 - phi(m) > alfa) a = m; else b = m; }
    return 1 - phi(a - fark);
  }
  var KAL = { dene: dene, tasinan: tasinan };
  if (typeof module !== 'undefined' && module.exports) { module.exports = KAL; return; }
  kok.KAL = KAL;

  function $(s) { return document.querySelector(s); }
  if (!$('#kHist')) return;
  function yuzde(v, h) { return '%' + (v * 100).toFixed(h === undefined ? 1 : h).replace('.', ','); }
  function ciz() {
    var n = +$('#kN').value, rho = +$('#kRho').value, kir = +$('#kKir').value / 100, alfa = +$('#kAlfa').value, fark = +$('#kFark').value;
    $('#kFarkD').textContent = (fark > 0 ? '+' : '') + String(fark).replace('.', ',') + ' σ';
    $('#kKirD').textContent = '%' + Math.round(kir * 100);
    var r = dene(n, rho, kir, alfa, 3, 400, 11), tas = tasinan(fark, alfa);
    var cv = $('#kHist'), w = cv.clientWidth, h = 190; if (!w) return;
    var dpr = window.devicePixelRatio || 1; cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr);
    var c = cv.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, h);
    var ust = alfa * 5, B = 40, say = new Array(B).fill(0);
    r.fa.forEach(function (v) { say[Math.min(B - 1, Math.floor(v / ust * B))]++; });
    var enb = Math.max.apply(null, say), pw = w - 20, ph = h - 40;
    say.forEach(function (v, i) { c.fillStyle = (i + 0.5) / B * ust > 2 * alfa ? '#c0392b' : '#1f5fa8'; var y = v / enb * ph; c.fillRect(10 + i * pw / B + 1, 14 + ph - y, pw / B - 2, y); });
    c.strokeStyle = '#2E7D54'; c.lineWidth = 2; c.setLineDash([5, 4]); var xa = 10 + alfa / ust * pw; c.beginPath(); c.moveTo(xa, 6); c.lineTo(xa, 14 + ph); c.stroke(); c.setLineDash([]);
    c.font = '11px system-ui'; c.fillStyle = '#2E7D54'; c.fillText('hedef ' + yuzde(alfa, 0), xa + 4, 12);
    c.fillStyle = '#6b7a8a'; c.textAlign = 'center';
    [0, 1, 2, 3, 4, 5].forEach(function (i) { c.fillText(yuzde(alfa * i, 0) + (i === 5 ? '+' : ''), 10 + pw * i / 5 + (i === 0 ? 10 : i === 5 ? -14 : 0), h - 14); });
    c.fillText('gerçekleşen yanlış alarm (400 ayrı kalibrasyon denemesi)', w / 2, h - 2); c.textAlign = 'left';
    function kutu(baslik, deger, alt, kotu) { return '<div style="border:2px solid ' + (kotu ? '#c0392b' : '#b9c3cf') + ';background:' + (kotu ? '#fdecea' : '#fff') + ';border-radius:10px;padding:9px 12px"><span class="kucuk">' + baslik + '</span><div style="font-size:1.35rem;font-weight:800">' + deger + '</div><span class="kucuk soluk">' + alt + '</span></div>'; }
    $('#kSonuc').innerHTML =
      kutu('Eski sahanın eşiğini taşırsak', yuzde(tas), 'yanlış alarm (hedef ' + yuzde(alfa, 0) + ')', tas > 2 * alfa || tas < alfa / 5) +
      kutu('Yeni sahada kalibre edersek', r.esikYok ? 'eşik yok' : yuzde(r.ortancaFA), r.esikYok ? 'bu hedef için örnek yetmiyor: hiç alarm veremez' : 'ortanca yanlış alarm', r.esikYok || r.ortancaFA > 2 * alfa) +
      kutu('Kötü şans riski', yuzde(r.asan, 0), 'denemede yanlış alarm hedefin 2 katını aşıyor', r.asan > 0.1) +
      kutu('Saldırıyı yakalama', yuzde(r.yakalama, 0), 'güçlü saldırı (+3 σ) için ortanca', r.yakalama < 0.5);
    $('#kEtkin').innerHTML = rho > 0 ? '<b>' + n + ' pencere</b> topladınız ama ardışık pencereler birbirine benzediği için çok daha az bilgi taşıyor: asıl sayılması gereken pencere değil, <b>kayıt süresi ve çeşitliliği</b>.' : 'Pencereler bağımsız varsayıldı (gerçek kayıtlarda genellikle değildir).';
  }
  ['kN', 'kRho', 'kAlfa'].forEach(function (id) { $('#' + id).onchange = ciz; });
  ['kKir', 'kFark'].forEach(function (id) { $('#' + id).oninput = ciz; });
  var z = null; window.addEventListener('resize', function () { clearTimeout(z); z = setTimeout(ciz, 150); });
  ciz();
})(typeof window !== 'undefined' ? window : this);

/* ISAC öğretici simülasyonu (tek antenli, frekans-bölgesi modeli). SIM.fft gerektirir.
   Algılama (monostatik, verici yanında): Y = X·H_yankı + gürültü + jammer;  D = Y/X; mesafe için IDFT, hız için DFT.
   Haberleşme (uzaktaki alıcı):          Z = X·H_kanal + gürültü + jammer;  pilottan kanal kestirimi, EVM, boş-RE enerjisi.
   Demo ölçekleri küçüktür; sonuç üretmek için değil, fikri göstermek içindir. */
(function (root) {
  'use strict';
  var SIM = root.SIM || (typeof require !== 'undefined' ? require('../rapor_verisi/sablon/sim_core.js') : null);
  var N = 256, M = 128, DF = 120e3, T = 8.92e-6, FC = 28e9, C = 3e8, LAM = C / FC;
  var DR = C / (2 * N * DF), DV = LAM / (2 * M * T);
  var QAM = [-3, -1, 1, 3].map(function (v) { return v / Math.sqrt(10); });

  function kur(seed) {
    var r = SIM.mulberry32(seed * 2654435761 % 4294967296 + 17);
    return { u: r, g: function () { var a = r() || 1e-12, b = r(); return Math.sqrt(-2 * Math.log(a)) * Math.cos(2 * Math.PI * b); } };
  }

  /* tek çerçeve: tur = yok|barrage|pilot|reaktif|ton|supurme|sahte|doppler ; gNB/UE: jammer hangi alıcıya ulaşıyor */
  function cerceve(tur, o) {
    var seed = o.seed || 1, R = kur(seed), RJ = kur(seed + 7777);
    var NM = N * M, i, n, m;
    var xr = new Float64Array(NM), xi = new Float64Array(NM), tip = new Uint8Array(NM); /* 0 boş, 1 veri, 2 pilot, 3 sessiz */
    var trafik = [], d = 1;
    for (m = 0; m < M; m++) { var z = R.u(); d = d ? (z < 0.10 ? 0 : 1) : (z < 0.3 ? 1 : 0); trafik.push(d); }
    for (m = 0; m < M; m++) {
      var pilotSem = (m % 14 === 3 || m % 14 === 10);
      for (n = 0; n < N; n++) {
        i = m * N + n;
        if (pilotSem && n % 4 === 0) { tip[i] = 2; xr[i] = (R.u() < 0.5 ? -1 : 1) / Math.SQRT2; xi[i] = (R.u() < 0.5 ? -1 : 1) / Math.SQRT2; }
        else if (trafik[m]) {
          if (R.u() < 0.015) { tip[i] = 3; }
          else { tip[i] = 1; xr[i] = QAM[(R.u() * 4) | 0]; xi[i] = QAM[(R.u() * 4) | 0]; }
        }
      }
    }
    /* sahne: hareketli hedefler, sabit yansıtıcılar, öz-girişim */
    var hedefler = [], nh = 1 + ((R.u() * 3) | 0);
    for (i = 0; i < nh; i++) hedefler.push({ R: 20 + R.u() * 140, v: (R.u() < 0.5 ? -1 : 1) * (9 + R.u() * 28), a: Math.sqrt(0.1) * (0.8 + R.u() * 0.5) });
    var yansima = hedefler.slice();
    for (i = 0; i < 3; i++) yansima.push({ R: 10 + R.u() * 170, v: 0, a: 0.3 });
    yansima.push({ R: 0, v: 0, a: 1.0 });
    var sahteler = [];
    if (tur === 'sahte') sahteler.push({ R: 30 + RJ.u() * 130, v: (RJ.u() < 0.5 ? -1 : 1) * (9 + RJ.u() * 28), a: Math.sqrt(0.1) * (0.8 + RJ.u() * 0.5) });
    if (tur === 'doppler') sahteler.push({ R: hedefler[0].R, v: hedefler[0].v + (hedefler[0].v > 0 ? -23 : 23), a: hedefler[0].a });

    var gNB = o.gNB !== false, UE = o.UE !== false;
    var gAlg = 0.5 * Math.pow(10, (o.gurAlg || 0) / 20), gHab = Math.pow(10, (o.gurHab || 0) / 20); /* normal gürültü seviyesi (dB sapma) */
    var Pa = 0.1 * Math.pow(10, (o.jsAlg == null ? 5 : o.jsAlg) / 10);   /* algılamada: tek hedef yankısına göre */
    var Pc = Math.pow(10, (o.jsHab == null ? -6 : o.jsHab) / 10);         /* haberleşmede: sinyale göre */

    /* jammer deseni (RE başına birim güçte); tur 'sahte'/'doppler' ayrı işlenir */
    function desen(rj) {
      var jr = new Float64Array(NM), ji = new Float64Array(NM);
      function ekle(i, g) { jr[i] += g * rj.g() / Math.SQRT2; ji[i] += g * rj.g() / Math.SQRT2; }
      for (var m = 0; m < M; m++) {
        for (var n = 0; n < N; n++) {
          var i = m * N + n;
          if (tur === 'barrage') ekle(i, 1);
          else if (tur === 'pilot') { if (tip[i] === 2) ekle(i, 1); }
          else if (tur === 'reaktif') { if (m > 0 && trafik[m - 1]) ekle(i, 1); }
        }
        if (tur === 'ton') { var f = 2 * Math.PI * 0.137 * m, g = Math.sqrt(N / 2);[61, 62].forEach(function (k) { jr[m * N + k] = g * Math.cos(f + k); ji[m * N + k] = g * Math.sin(f + k); }); }
        if (tur === 'supurme') { var k0 = (m * 5) % N, g2 = Math.sqrt(N / 4); for (var q = 0; q < 4; q++) { var kk = (k0 + q) % N, ph = 2 * Math.PI * rj.u(); jr[m * N + kk] = g2 * Math.cos(ph); ji[m * N + kk] = g2 * Math.sin(ph); } }
      }
      return [jr, ji];
    }

    /* ---- algılama alıcısı ---- */
    var yr = new Float64Array(NM), yi = new Float64Array(NM);
    function yankiEkle(h, hedefR, hedefI) {
      var tau = 2 * h.R / C, fd = 2 * h.v / LAM, en = [], em = [], k;
      for (k = 0; k < N; k++) en.push([Math.cos(-2 * Math.PI * k * DF * tau), Math.sin(-2 * Math.PI * k * DF * tau)]);
      for (k = 0; k < M; k++) em.push([Math.cos(2 * Math.PI * fd * k * T), Math.sin(2 * Math.PI * fd * k * T)]);
      for (var m = 0; m < M; m++) for (var n = 0; n < N; n++) {
        var i = m * N + n, a = en[n][0] * em[m][0] - en[n][1] * em[m][1], b = en[n][0] * em[m][1] + en[n][1] * em[m][0];
        hedefR[i] += h.a * (xr[i] * a - xi[i] * b); hedefI[i] += h.a * (xr[i] * b + xi[i] * a);
      }
    }
    yansima.forEach(function (h) { yankiEkle(h, yr, yi); });
    if (gNB) sahteler.forEach(function (h) { yankiEkle(h, yr, yi); });
    for (i = 0; i < NM; i++) { yr[i] += R.g() / Math.SQRT2 * gAlg; yi[i] += R.g() / Math.SQRT2 * gAlg; }
    if (gNB && tur !== 'yok' && tur !== 'sahte' && tur !== 'doppler') { var J = desen(RJ), s = Math.sqrt(Pa); for (i = 0; i < NM; i++) { yr[i] += s * J[0][i]; yi[i] += s * J[1][i]; } }

    /* mesafe-hız haritası */
    var wn = [], wm = [];
    for (n = 0; n < N; n++) wn.push(0.5 - 0.5 * Math.cos(2 * Math.PI * n / (N - 1)));
    for (m = 0; m < M; m++) wm.push(0.5 - 0.5 * Math.cos(2 * Math.PI * m / (M - 1)));
    var NR = 48, prof = [];
    for (m = 0; m < M; m++) {
      var re = new Float64Array(N), im = new Float64Array(N);
      for (n = 0; n < N; n++) {
        i = m * N + n; var p = xr[i] * xr[i] + xi[i] * xi[i];
        if (p > 1e-9) { re[n] = (yr[i] * xr[i] + yi[i] * xi[i]) / p * wn[n]; im[n] = -((yi[i] * xr[i] - yr[i] * xi[i]) / p) * wn[n]; } /* eşlenik: IDFT = eşlenik(DFT(eşlenik)) */
      }
      var F = SIM.fft(re, im); prof.push([F.re.slice(0, NR), F.im.slice(0, NR)]);
    }
    var harita = [];
    for (var rb = 0; rb < NR; rb++) {
      var ar = new Float64Array(M), ai = new Float64Array(M);
      for (m = 0; m < M; m++) { ar[m] = prof[m][0][rb] * wm[m]; ai[m] = -prof[m][1][rb] * wm[m]; }
      var G = SIM.fft(ar, ai), col = new Float64Array(M);
      for (var v = 0; v < M; v++) { var src = (v + M / 2) % M; col[v] = 10 * Math.log10((G.re[src] * G.re[src] + G.im[src] * G.im[src]) / (N * M) + 1e-12); }
      harita.push(col);
    }
    var tum = []; for (rb = 2; rb < NR; rb++) for (v = 0; v < M; v++) tum.push(harita[rb][v]);
    tum.sort(function (a, b) { return a - b; }); var taban = tum[(tum.length / 2) | 0];
    var tepeler = [];
    for (rb = 2; rb < NR - 1; rb++) for (v = 1; v < M - 1; v++) {
      if (Math.abs(v - M / 2) <= 1) continue; /* sıfır-hız (sabit yansımalar) hariç */
      var val = harita[rb][v]; if (val < taban + 24) continue;
      var tepe = true;
      for (var dr = -2; dr <= 2 && tepe; dr++) for (var dv = -2; dv <= 2; dv++) { var a1 = rb + dr, b1 = v + dv; if ((dr || dv) && a1 >= 0 && a1 < NR && b1 >= 0 && b1 < M && harita[a1][b1] > val) { tepe = false; break; } }
      if (tepe) tepeler.push([rb, v]);
    }

    /* ---- haberleşme alıcısı ---- */
    /* normal kanal her çerçevede farklı: 2-3 yansıma, rastgele güç/gecikme (CP içinde) */
    var RC = kur(seed + 31), yol = [], ny = 2 + ((RC.u() * 2) | 0);
    for (i = 0; i < ny; i++) yol.push([0.15 + 0.55 * RC.u(), (40 + 260 * RC.u()) * 1e-9, 2 * Math.PI * RC.u()]);
    var hr = new Float64Array(N), hi = new Float64Array(N);
    for (n = 0; n < N; n++) { hr[n] = 1; yol.forEach(function (y) { var ph = y[2] - 2 * Math.PI * n * DF * y[1]; hr[n] += y[0] * Math.cos(ph); hi[n] += y[0] * Math.sin(ph); }); }
    var zr = new Float64Array(NM), zi = new Float64Array(NM), sg = Math.sqrt(0.01 / 2) * gHab;
    for (m = 0; m < M; m++) for (n = 0; n < N; n++) { i = m * N + n; zr[i] = xr[i] * hr[n] - xi[i] * hi[n] + sg * RC.g(); zi[i] = xr[i] * hi[n] + xi[i] * hr[n] + sg * RC.g(); }
    if (UE && tur !== 'yok') {
      var sc = Math.sqrt(Pc);
      if (tur === 'sahte' || tur === 'doppler') { /* gecikmeli kopya, CP içinde: kanal kestirimi bunu "kanal" sayar */
        for (m = 0; m < M; m++) for (n = 0; n < N; n++) { i = m * N + n; var ph = -2 * Math.PI * n * DF * 150e-9, c = Math.cos(ph), s1 = Math.sin(ph); zr[i] += sc * (xr[i] * c - xi[i] * s1); zi[i] += sc * (xr[i] * s1 + xi[i] * c); }
      } else { var Jc = desen(kur(seed + 999)); for (i = 0; i < NM; i++) { zr[i] += sc * Jc[0][i]; zi[i] += sc * Jc[1][i]; } }
    }
    var er = new Float64Array(N), ei = new Float64Array(N), say = new Float64Array(N), pil = [];
    for (m = 0; m < M; m++) { if (!(m % 14 === 3 || m % 14 === 10)) continue; var satir = []; for (n = 0; n < N; n += 4) { i = m * N + n; var qr = zr[i] * xr[i] + zi[i] * xi[i], qi = zi[i] * xr[i] - zr[i] * xi[i]; er[n] += qr; ei[n] += qi; say[n]++; satir.push([qr, qi]); } pil.push(satir); }
    for (n = 0; n < N; n += 4) { er[n] /= say[n]; ei[n] /= say[n]; }
    var kr = new Float64Array(N), ki = new Float64Array(N);
    for (n = 0; n < N; n++) { var a0 = n - n % 4, a2 = Math.min(a0 + 4, N - 4), t = (n % 4) / 4; kr[n] = er[a0] * (1 - t) + er[a2] * t; ki[n] = ei[a0] * (1 - t) + ei[a2] * t; }
    var pr = 0, pn = 0; pil.forEach(function (s) { s.forEach(function (q, j) { var n = j * 4; pr += (q[0] - er[n]) * (q[0] - er[n]) + (q[1] - ei[n]) * (q[1] - ei[n]); pn++; }); });
    var hata = 0, nv = 0, bos = 0, nb = 0, takim = [];
    function yakin(v) { var b = QAM[0]; for (var k = 1; k < 4; k++) if (Math.abs(v - QAM[k]) < Math.abs(v - b)) b = QAM[k]; return b; }
    for (m = 0; m < M; m++) for (n = 0; n < N; n++) {
      i = m * N + n;
      if (tip[i] === 3) { bos += zr[i] * zr[i] + zi[i] * zi[i]; nb++; }
      else if (tip[i] === 1) {
        var p = kr[n] * kr[n] + ki[n] * ki[n] + 1e-9, qr = (zr[i] * kr[n] + zi[i] * ki[n]) / p, qi = (zi[i] * kr[n] - zr[i] * ki[n]) / p;
        var dr1 = qr - yakin(qr), di1 = qi - yakin(qi); hata += dr1 * dr1 + di1 * di1; nv++;
        if (nv % 29 === 0 && takim.length < 700) takim.push([qr, qi]);
      }
    }
    return {
      harita: harita, taban: taban, tepeSayisi: tepeler.length, tepeler: tepeler, hedefler: hedefler, sahteler: sahteler,
      evm: Math.sqrt(hata / Math.max(1, nv)) * 100, bosRE: 10 * Math.log10(bos / Math.max(1, nb) / 0.01), pilotHata: 10 * Math.log10(pr / Math.max(1, pn)), takim: takim,
      DR: DR, DV: DV, M: M, NR: NR
    };
  }

  /* eşikler YALNIZ normal çerçevelerden: her özniteliğin n normal denemedeki en büyüğü */
  function kalibre(n) {
    var e = { taban: -999, tepe: 0, evm: 0, bosRE: -999, pilotHata: -999 };
    for (var k = 0; k < n; k++) {
      var f = cerceve('yok', { seed: 50000 + k });
      e.taban = Math.max(e.taban, f.taban); e.tepe = Math.max(e.tepe, f.tepeSayisi); e.evm = Math.max(e.evm, f.evm); e.bosRE = Math.max(e.bosRE, f.bosRE); e.pilotHata = Math.max(e.pilotHata, f.pilotHata);
    }
    return e;
  }
  function karar(f, e) {
    var alg = [], hab = [];
    if (f.taban > e.taban + 0.2) alg.push('gürültü tabanı yükseldi');
    if (f.tepeSayisi > e.tepe) alg.push('beklenenden çok hedef');
    if (f.evm > e.evm * 1.05) hab.push('hata vektörü (EVM) arttı');
    if (f.bosRE > e.bosRE + 0.5) hab.push('boş kaynaklarda enerji');
    if (f.pilotHata > e.pilotHata + 0.5) hab.push('pilotlar tutarsız');
    return { alg: alg, hab: hab };
  }
  var API = { cerceve: cerceve, kalibre: kalibre, karar: karar, N: N, M: M, DR: DR, DV: DV };
  if (typeof module !== 'undefined' && module.exports) module.exports = API; else root.ISAC = API;
})(typeof window !== 'undefined' ? window : globalThis);

/* ISAC kapı testi: her sahne için iki gözün özniteliklerini CSV olarak yazar.
   Kullanım: node isac_ozellik_uret.js <parça> <parça_sayısı>   (çıktı: cikti/isac_<parça>.csv)
   Küçültülmüş öğretici model kullanılır (../gelistirme/isac_core.js); sonuçlar yön göstermek içindir. */
'use strict';
const fs = require('fs'), path = require('path');
const ISAC = require('../gelistirme/isac_core.js');

const PARCA = +process.argv[2] || 0, KAC = +process.argv[3] || 1;
const OYNAMA = 3; // dB
const isler = [];
let tohum = 100000;
function ekle(kume, tur, seviye, adet) { for (let i = 0; i < adet; i++) isler.push({ kume, tur, seviye, seed: tohum++ }); }
ekle('egitim', 'yok', 0, 1500);
ekle('kalib', 'yok', 0, 2000);
ekle('test', 'yok', 0, 3000);
for (const tur of ['barrage', 'pilot', 'reaktif', 'ton', 'supurme', 'sahte', 'doppler'])
  for (const seviye of [-15, -10, -5, 0, 5]) ekle('test', tur, seviye, 300);

function medyan(a) { const b = Array.from(a).sort((x, y) => x - y); return b[b.length >> 1]; }
function yuzdelik(a, q) { const b = Array.from(a).sort((x, y) => x - y); return b[Math.floor(q * (b.length - 1))]; }

const satirlar = ['kume,tur,seviye,s_taban,s_tepe,s_p99,s_hizsirti,s_mesafesirti,h_evm,h_bosre,h_pilot'];
isler.forEach((is, k) => {
  if (k % KAC !== PARCA) return;
  // saldırısız gürültü seviyesi sahneden sahneye değişir (tohuma bağlı, +-OYNAMA dB)
  const rs = require('../rapor_verisi/sablon/sim_core.js').mulberry32(is.seed * 7919 + 5);
  const gurAlg = OYNAMA * (2 * rs() - 1), gurHab = OYNAMA * (2 * rs() - 1);
  const f = ISAC.cerceve(is.tur, { seed: is.seed, jsAlg: 5 + is.seviye, jsHab: -6 + is.seviye, gurAlg, gurHab });
  const H = f.harita.slice(2), tum = [];
  H.forEach(s => s.forEach(v => tum.push(v)));
  const hizSirti = Math.max(...Array.from({ length: f.M }, (_, v) => medyan(H.map(s => s[v])))) - f.taban;
  const mesafeSirti = Math.max(...H.map(s => medyan(s))) - f.taban;
  satirlar.push([is.kume, is.tur, is.seviye, f.taban, f.tepeSayisi, yuzdelik(tum, 0.99) - f.taban, hizSirti, mesafeSirti, f.evm, f.bosRE, f.pilotHata].join(','));
});
fs.mkdirSync(path.join(__dirname, 'cikti'), { recursive: true });
fs.writeFileSync(path.join(__dirname, 'cikti', `isac_${PARCA}.csv`), satirlar.join('\n') + '\n');
console.log('parça', PARCA, 'satır', satirlar.length - 1);

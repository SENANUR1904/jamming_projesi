# Pilot: jamming altında yapay zekâlı hedef tespiti (ISAC algılaması)

Çalıştırılmadan önce yazıldı (30 Kasım 2026).

**Kurgu.** Menzil-Doppler haritasında hedef bulan küçük bir evrişimli ağ yalnız NORMAL sahnelerle eğitilir; jamming
hiç görmez. Klasik karşılığı CA-CFAR (ve OS-CFAR). Eşikler yalnız normal veriden: harita başına 0,1 yanlış tespit.
Jamming aileleri: geniş bant, kısmi bant, darbeli, ton, menzil şeridi, Doppler şeridi (son ikisi yapılı tekrarlayıcı).

**Ana ağ:** girdisi harita ortancasına göre normalize edilmiş log güç (haksız zayıflatmamak için). Normalize edilmemiş
girdili ağ yalnız ek bilgi olarak raporlanır. 3 rastgele tohum.

| No | Kontrol | Karar |
|---|---|---|
| S0 | Saldırısız yakalama: ağ >= CA-CFAR - 5 puan mı? | Hayır ise sonuçlar **geçersiz**; ağ iyileştirilmeden yargı yok |
| P1 | En az bir jamming ailesinde, normal veriden seçilen eşikle ağın yanlış tespiti hedefin 2 katını (harita başına 0,2) aşıyor mu? | Hayır ise **sorun yok, bırak** |
| P2 | Eşit yanlış tespitte (her aile için eşik ayrıca ayarlanarak) ağ, en az bir ailede CFAR'ların en iyisinden >= 5 puan fazla hedef buluyor mu? | Hayır ise **ağa gerek yok** |
| P3 | Ağın iç özniteliklerinden üretilen saldırı uyarısı, en az bir ailede klasik testlerden >= 10 puan iyi mi? | Hayır ise **uyarı katkısı yok** |

**Not (ağ sonucu görülmeden önce):** hız denemesinde şerit jammer'lar normalden ayırt edilemeyecek kadar zayıf çıktı;
eleman başına güçleri -25..-10 dB yerine -15..0 dB yapıldı. Ölçütler değişmedi.

**Önceden beklentim:** P1 "evet" (en azından şeritli ailelerde), P3 "hayır".

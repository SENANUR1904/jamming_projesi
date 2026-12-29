import os, itertools, csv, datetime
import numpy as np
from scipy.stats import kurtosis, skew
import joblib
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from collections import deque

plt.style.use('dark_background')
BURASI   = os.path.dirname(os.path.abspath(__file__))
VERI_DIR = os.path.join(BURASI, '..', '..', 'gnuradio_veriler')
PENCERE, PENCERE_SAYISI = 1024, 1500

dosyalar = {'normal':'ofdm_normal.dat','constant':'ofdm_constant.dat','tone':'ofdm_tone.dat',
    'sweep':'ofdm_sweep.dat','pulse':'ofdm_pulse.dat','coklu_ton':'ofdm_multitone.dat',
    'kismi_bant':'ofdm_kismibant.dat','rastgele_atlama':'ofdm_rastgele.dat','aldatici':'ofdm_aldatici.dat'}

def ozellik_cikar(x):
    mag=np.abs(x); re=np.real(x); guc=mag**2; ort=guc.mean()+1e-12
    spek=np.abs(np.fft.fft(x))[:512]; frek=np.arange(len(spek)); tpl=spek.sum()+1e-12
    merkez=(frek*spek).sum()/tpl; parca=guc.reshape(32,-1).mean(axis=1); pmean=parca.mean()+1e-12
    return [mag.mean(),mag.std(),guc.mean(),kurtosis(mag),skew(mag),mag.max()**2/ort,
        np.exp(np.log(spek+1e-12).mean())/(spek.mean()+1e-12),spek.max()/(spek.mean()+1e-12),
        int(frek[np.argmax(spek)]),np.sqrt(((frek-merkez)**2*spek).sum()/tpl),parca.std()/pmean,
        int((re[:-1]*re[1:]<0).sum()),parca.min()/pmean,float((parca<0.3*pmean).mean())]

det=joblib.load(os.path.join(BURASI,'model_tespit.pkl'))
tur=joblib.load(os.path.join(BURASI,'model_tur.pkl'))
print("Veriler yukleniyor...")
oz_havuz,ham_havuz={},{}
for et,d in dosyalar.items():
    veri=np.fromfile(os.path.join(VERI_DIR,d),dtype=np.complex64)
    n=min(len(veri)//PENCERE,PENCERE_SAYISI)
    pen=[veri[i*PENCERE:(i+1)*PENCERE] for i in range(n)]
    ham_havuz[et]=pen; oz_havuz[et]=np.array([ozellik_cikar(p) for p in pen]); print(f"  {et}: {n}")
jammer_turleri=[k for k in dosyalar if k!='normal']
K,W=5,64; rng=np.random.default_rng()
def kanal_spektrumu(w): return np.abs(np.fft.fft(w))[:512].reshape(W,-1).mean(axis=1)

# --- olay kaydi (CSV, ekleme modu: her run birikir) ---
LOG_YOLU=os.path.join(BURASI,'olay_kaydi.csv')
_yeni=(not os.path.exists(LOG_YOLU)) or os.path.getsize(LOG_YOLU)==0
log_dosya=open(LOG_YOLU,'a',newline='',encoding='utf-8'); log_yaz=csv.writer(log_dosya)
if _yeni: log_yaz.writerow(['tarih_saat','olay','tur','kanal_once','kanal_sonra'])

suanki=0; jammer_var=False; bekleme=int(rng.integers(8,14)); sure=0
jammer_k,jammer_tur,tur_son='?','-','-'; tepki=0; durum='IZLENIYOR'; REACT=4
t=0;toplam=0;ai_ok=0;sb_ok=0;saldiri_say=0;kacis_say=0
trend_ai,trend_sb=deque(maxlen=250),deque(maxlen=250); olaylar=deque(maxlen=6)
GECMIS=90; fall=np.zeros((GECMIS,K*W))

fig=plt.figure(figsize=(13,8.5))
gs=fig.add_gridspec(3,2,height_ratios=[1.6,1.8,1.2],width_ratios=[2.4,1],hspace=0.55,wspace=0.22)
axS=fig.add_subplot(gs[0,:]); axW=fig.add_subplot(gs[1,0])
axI=fig.add_subplot(gs[1,1]); axB=fig.add_subplot(gs[2,0]); axL=fig.add_subplot(gs[2,1])
fig.suptitle("6G OFDM — AI Tabanli Jamming Savunma Paneli (CANLI)",fontsize=15,weight='bold')

def guncelle(_):
    global suanki,jammer_var,bekleme,sure,jammer_k,jammer_tur,tur_son,tepki,durum
    global t,toplam,ai_ok,sb_ok,saldiri_say,kacis_say,fall
    t+=1
    if jammer_var:
        sure-=1
        if sure<=0 and tepki==0: jammer_var=False; bekleme=int(rng.integers(8,14)); durum='IZLENIYOR'
    else:
        bekleme-=1
        if bekleme<=0:
            jammer_var=True; jammer_k=suanki                  # saldiri hep sinyali hedef alir
            jammer_tur=str(rng.choice(jammer_turleri)); sure=int(rng.integers(10,18))

    oz=[]
    for c in range(K):
        et=jammer_tur if (jammer_var and c==jammer_k) else 'normal'
        h=oz_havuz[et]; oz.append(h[rng.integers(len(h))])
    oz=np.array(oz); tahmin=det.predict(oz)
    caught=jammer_var and (suanki==jammer_k)

    if caught and tepki==0:
        if tahmin[suanki]==1:
            tepki=REACT; tur_son=str(tur.predict(oz[[suanki]])[0]); durum='SALDIRI'
            saldiri_say+=1; olaylar.appendleft(f"[t{t:03d}] SALDIRI  K{suanki}  tur:{tur_son}")
            log_yaz.writerow([datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),'SALDIRI',tur_son,suanki,suanki]); log_dosya.flush()
        else: durum='SALDIRI'
    elif tepki>0:
        tepki-=1; durum='SALDIRI'
        if tepki==0:
            temiz=np.where(tahmin==0)[0]; temiz=temiz[temiz!=suanki]
            if len(temiz):
                eski=suanki; suanki=int(rng.choice(temiz)); durum='KACIS'
                kacis_say+=1; olaylar.appendleft(f"[t{t:03d}] KACILDI  K{eski} -> K{suanki}")
                log_yaz.writerow([datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),'KACILDI',tur_son,eski,suanki]); log_dosya.flush()
    else: durum='IZLENIYOR'

    caught=jammer_var and (suanki==jammer_k)        # cizim icin guncelle
    toplam+=1
    ai_ok+=0 if caught else 1                        # AI: sadece tepki suresince jammed
    sb_ok+=0 if jammer_var else 1                    # savunmasiz: kacamaz, tum saldiri boyunca jammed
    trend_ai.append(ai_ok/toplam*100); trend_sb.append(sb_ok/toplam*100)

    spek=np.full(K*W,2.0)+np.abs(rng.normal(0,0.3,K*W))
    spek[suanki*W:(suanki+1)*W]+=kanal_spektrumu(ham_havuz['normal'][rng.integers(len(ham_havuz['normal']))])
    if jammer_var:
        spek[jammer_k*W:(jammer_k+1)*W]+=kanal_spektrumu(ham_havuz[jammer_tur][rng.integers(len(ham_havuz[jammer_tur]))])
    spek_db=10*np.log10(spek+1e-9); fall=np.roll(fall,1,axis=0); fall[0]=spek_db

    renk={'IZLENIYOR':'#51cf66','SALDIRI':'#ff6b6b','KACIS':'#4dabf7'}[durum]
    eksen=np.arange(K*W); ust=spek_db.max()+5
    axS.clear(); axS.plot(eksen,spek_db,color='#00e5ff',lw=1.2)
    axS.fill_between(eksen,spek_db,spek_db.min(),color='#00e5ff',alpha=0.12)
    rs='#ff6b6b' if caught else '#51cf66'
    axS.axvspan(suanki*W,(suanki+1)*W,color=rs,alpha=0.18)
    axS.text((suanki+0.5)*W,ust,'SINYAL',ha='center',color=rs,fontsize=8,weight='bold')
    if jammer_var and jammer_k!=suanki:
        axS.axvspan(jammer_k*W,(jammer_k+1)*W,color='#ff922b',alpha=0.18)
        axS.text((jammer_k+0.5)*W,ust,'JAMMER',ha='center',color='#ff922b',fontsize=8,weight='bold')
    for c in range(1,K): axS.axvline(c*W,color='gray',ls=':',lw=0.5)
    axS.set_xlim(0,K*W); axS.set_ylim(spek_db.min()-1,ust+3); axS.set_ylabel("Guc (dB)")
    axS.set_xticks([(c+0.5)*W for c in range(K)]); axS.set_xticklabels([f"K{c}" for c in range(K)])
    if durum=='SALDIRI': axS.set_title(f"SALDIRI  |  tur: {tur_son}  |  jammer K{jammer_k}",color=renk,weight='bold')
    elif durum=='KACIS': axS.set_title(f"KACILDI >> Kanal {suanki}  (jammer turu: {tur_son})",color=renk,weight='bold')
    else: axS.set_title("IZLENIYOR  |  ortam guvenli",color=renk)

    axW.clear(); axW.imshow(fall,aspect='auto',cmap='turbo',extent=[0,K*W,GECMIS,0])
    axW.set_xticks([(c+0.5)*W for c in range(K)]); axW.set_xticklabels([f"K{c}" for c in range(K)])
    axW.set_ylabel("Zaman (selale)"); axW.set_xlabel("Frekans")

    axI.clear(); axI.axis('off'); axI.set_title("Sistem Bilgisi",fontsize=10,loc='left')
    jam=f"K{jammer_k} ({jammer_tur})" if jammer_var else "yok"
    satir=[(f"DURUM: {durum}",renk),(f"Sinyal kanali : K{suanki}",'white'),
           (f"Jammer        : {jam}",'white'),(f"Tespit turu   : {tur_son}",'white'),("",'white'),
           (f"Toplam saldiri: {saldiri_say}",'white'),(f"Basarili kacis: {kacis_say}",'white'),
           (f"Savunmali  %  : {trend_ai[-1]:.0f}",'#51cf66'),(f"Savunmasiz %  : {trend_sb[-1]:.0f}",'#ff922b')]
    for i,(s,c) in enumerate(satir):
        axI.text(0.0,0.93-i*0.108,s,color=c,family='monospace',fontsize=9,transform=axI.transAxes)

    axB.clear(); axB.plot(list(trend_ai),color='#51cf66',lw=2,label=f'Savunmali: {trend_ai[-1]:.0f}%')
    axB.plot(list(trend_sb),color='#ff922b',lw=2,ls='--',label=f'Savunmasiz: {trend_sb[-1]:.0f}%')
    axB.set_ylim(0,105); axB.set_ylabel("Basari %"); axB.set_xlabel("Zaman"); axB.legend(loc='lower left',fontsize=8); axB.grid(alpha=0.2)

    axL.clear(); axL.axis('off'); axL.set_title("Olay Gunlugu",fontsize=10,loc='left')
    for i,s in enumerate(olaylar):
        axL.text(0.0,0.9-i*0.15,s,color='#ff6b6b' if 'SALDIRI' in s else '#4dabf7',
                 fontsize=8.5,family='monospace',transform=axL.transAxes)

ani=animation.FuncAnimation(fig,guncelle,frames=itertools.count(),interval=600,cache_frame_data=False)
plt.show()
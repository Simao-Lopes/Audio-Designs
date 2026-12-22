from audio import *
import csv, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=root/'results';out.mkdir(exist_ok=True)
def save(name,labels,rows):
 with (out/(name+'.csv')).open('w',newline='') as f:
  w=csv.writer(f);w.writerow(labels.split());w.writerows(rows)
 print(name,flush=True)
def db(x):return 20*np.log10(abs(x))
base=dict(C24='zl 0 1e-18',C25='zr 0 1e-18',R5='bl 0 56k',R6='0 br 56k',R17='gl sense 56k',R18='gr orr 56k',C18='cl dl 47p',C19='cr dr 47p',C22='fl kl 1e-18',C23='fr kr 1e-18')
variants={'split':base, 'trial82':dict(C24='zl 0 1e-18',C25='zr 0 1e-18',C18='cl dl 82p',C19='cr dr 82p',C22='fl kl 4.7p',C23='fr kr 4.7p'),'final':{}}
rows=[];bias=[];audio=[];starts=[];curves=[];summary=[]
for tag,kw in variants.items():
 for mode in ('uniform','outputs','tracking50','tracking100'):
  for dt in ([-27] if mode=='uniform' else [])+[0,20,40,60]:
   params={'.temp':27+dt} if mode=='uniform' else dict(rise=dt)
   if mode.startswith('tracking'):
    for l in (root/'stereo.cir').read_text().splitlines():
     if l.startswith('D') and 'Dproxy' in l:params[l.split()[0]]=l.split(' ',1)[1]+' dtemp='+str(dt*int(mode[8:])/100)
   bias.append([tag,mode,dt,*dc(**kw,**params)])
 for rail in (21.6,24,26.4):bias.append([tag,'rail_V',rail,*dc(**kw,Vpos=f'vp 0 {rail}',Vneg=f'vn 0 -{rail}')])
 for b in (0.01,47,68,150,1508):bias.append([tag,'R22_R23_ohm',b,*dc(**kw,R22=f'c dl {b}',R23=f'g dr {b}')])
 for cap in (1,2000,10000):
  k=dict(kw,Ccable=f'ol 0 {cap}p');run('ac dec 300 1 100meg',**k,Vin='src 0 ac 0',Vfb='sense ol ac 1');f=vec('frequency').real;t=-vec('ol')/vec('sense');ix=np.where(np.diff(np.sign(abs(t)-1)))[0];pm=180+np.unwrap(np.angle(t))*180/np.pi
  assert len(ix) and np.all(np.diff(f)>0) and np.isfinite(t).all()
  for i in ix:
   w=-db(t[i])/(db(t[i+1])-db(t[i]));rows.append([tag,cap,f[i]*(f[i+1]/f[i])**w,pm[i]+w*(pm[i+1]-pm[i])])
  run('ac dec 300 1 100meg',**k);g=vec('ol');assert np.isfinite(g).all() and np.allclose(f,vec('frequency').real);ref=abs(g[900]);band=(f>=20)&(f<=20000);a=db(g/ref)
  if cap==1:
   curves.append(a);run('noise v(ol) vin dec 100 20 20k',**kw);noise=vec('onoise_total')[0];summary.append([tag,ref,min(a[band]),max(a[band]),max(a),noise,db(np.sqrt(160)/noise),db(np.sqrt(8)/noise)])
  save(tag+str(cap),'Hz gain_V_V response_dB loop_dB phase_deg',zip(f,abs(g),a,db(t),pm-180))
 for delay in [0,.01,-.01]:
  run('tran 20u 1 0 20u',**kw,Vpos=f'vp 0 PWL(0 0 {max(0,delay)+1e-6} 0 {max(0,delay)+.02} 24)',Vneg=f'vn 0 PWL(0 0 {max(0,-delay)+1e-6} 0 {max(0,-delay)+.02} -24)',Vin='src 0 0');assert vec('time')[-1]>=.99999;starts.append([tag,delay,min(vec('ol')),max(vec('ol')),vec('ol')[-1],max(abs(vec('el')-vec('ol')))/.47]);
 if tag=='final':
  run('ac dec 100 1 10meg',Vin='src 0 ac 0',Vr='sr 0 ac 1');print('right gain',abs(vec('orr')[300]));assert abs(abs(vec('orr')[300])-ref)<.001
save('bias','case test level fp_V fn_V z_V L_mV R_mV I28_mA P24_W P25_W I29_mA I31_mA I30_mA',bias);save('loop','case cable_pF crossing_Hz PM_deg',rows);save('startup','case positive_lag_s min_V max_V end_V peak_I28_A',starts);save('ac','case V_V low_dB high_dB peak_dB noise_V SNR20_dB SNR1_dB',summary)
for tag,kw in variants.items():
 for power,step,hz in [(1,.5,1000),(20,.5,1000),(20,.25,1000),(20,.05,10000),(20,.025,10000),(1,.05,10000),(23,.5,1000)]:
  audio.append([tag,*tone(power,step,hz,**kw)])
  print(tag,*[round(x,6) for x in audio[-1][1:7]],flush=True)
save('thd','case Hz target_W step_us input_Vpk left_W left_pct right_W right_pct DC_W peak_I28_A',audio)
fig,axs=plt.subplots(2,2,figsize=(11,6.6),layout='constrained');fig.suptitle('LYNXZ    /    02     •     Stereo restoration study     /     8 Ω per channel',fontsize=15,weight='bold')
for tag,y,color in zip(variants,curves,['#b85c26','#878b98','#007579']):
 a,b,c,h=axs.flat;a.semilogx(f,y,label=tag,color=color);a.set(xlim=(10,2000000),ylim=(-4,3),title='Response relative to 1 kHz (dB)',xlabel='Frequency (Hz)');a.legend();
 for ax,data,xcol,ycol in [(b,[v for v in rows if v[0]==tag],1,3),(c,[v for v in bias if v[0]==tag and v[1]=='uniform'],2,6)]:ax.plot([v[xcol] for v in data],[v[ycol] for v in data],'o-',color=color)
for mode in ('outputs','tracking50','tracking100'):
 data=[v for v in bias if v[0]=='final' and v[1]==mode];h.plot([v[2] for v in data],[v[8] for v in data],'o-',label=mode)
h.legend(fontsize=8);h.set(title='Final • R28 idle current (mA)',xlabel='Output temperature rise (°C)');b.axhline(60,ls=':',color='gray');b.set(title='Loop phase margin estimate (°)',xlabel='Parallel load (pF)');c.set(title='Left offset (mV)',xlabel='Uniform temperature relative to 27 °C');
for ax in axs.flat:ax.grid(alpha=.18)
fig.savefig(out/'study.png',dpi=150)

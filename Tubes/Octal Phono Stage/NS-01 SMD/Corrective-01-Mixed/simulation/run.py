from engine import *
import csv,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
# Low level single-pole screen: limited to linear operation and ideal bias sources.
rows=[];fig,ax=plt.subplots(1,2,figsize=(10,4),layout='constrained')
for tag,cap in [('legacy',1),('repair',1),('candidate',4.7),('effective -30%',3.29)]:
 for rl in [32,300]:
  for pf in [100,1000]:
   kw={f'C{i}':f'{a} {b} {cap}u' for i,a,b in [(14,'tip','il'),(15,'ring','ir'),(16,'kl','0'),(17,'kr','0'),(23,'al','p1'),(25,'al','p2'),(24,'dead' if tag=='legacy' else 'ar','p3'),(26,'dead' if tag=='legacy' else 'ar','p4')]};kw.update(Rtl=f'lo 0 {rl}',Rtr=f'ro 0 {rl}',Ctl=f'lo 0 {pf}p',Ctr=f'ro 0 {pf}p')
   run('ac dec 200 1 100meg',**kw);freq=vec('frequency').real;g=abs(vec('lo'));right=abs(vec('ro'));assert np.isfinite(g+right).all();db=20*np.log10(g/g[600]);at=lambda x:np.interp(x,freq,db);ix=(freq>=20)&(freq<=20000);low=min(min(db[ix]),at(20),at(20000));high=max(max(db[ix]),at(20),at(20000));rows.append([tag,cap,rl,pf,g[600],right[600],low,high,max(db)])
   if tag=='legacy':assert right[600]<1e-8
   else:assert abs(g[600]-right[600])<1e-6
   if rl==32 and pf==100:
    print(rows[-1]);ax[0].semilogx(freq,db,label=tag);ax[1].bar(tag,[right[600]],color='#186b76');
with (root/'response.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('case effective_uF ohms cable_pF L_1k_VV R_1k_VV min_band_dB max_band_dB peak_all_dB'.split());w.writerows(rows)
ax[0].set(xlim=(10,25000),ylim=(-10,1),title='Left / relative to 1 kHz',xlabel='Hz',ylabel='dB');ax[0].legend();ax[1].set(title='Right / 1 kHz',ylabel='V/V');ax[1].tick_params(axis='x',rotation=20);fig.suptitle('NS-01 / ideal external rails • 32 Ω • 100 pF • small signal');fig.savefig(root/'response.png',dpi=145)
dc=[]
for legacy in [True,False]:
 run('op',source='rails.cir',C21='vp p 2.2u' if legacy else 'p 0 2.2u\nRlinkp vp p .01',C22='vn n 2.2u' if legacy else 'n 0 2.2u\nRlinkn vn n .01');print(legacy,vec('p')[0],vec('n')[0]);assert abs(vec('p')[0]-(0 if legacy else 5))<.001 and abs(vec('n')[0]+(0 if legacy else 5))<.001
 dc.append(['series' if legacy else 'shunt',vec('p')[0],vec('n')[0]])
with (root/'power.csv').open('w',newline='') as stream:
 writer=csv.writer(stream);writer.writerow(['connection','VCC_V','VEE_V']);writer.writerows(dc)

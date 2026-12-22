from audio import *
import csv
out=root/'results';out.mkdir(exist_ok=True)
lines={l.split()[0]:l.split(' ',1)[1] for l in (root/'stereo.cir').read_text().splitlines() if ' ' in l}
def hot(dt,frac,drv):
 return dict(rise=dt,**{q:lines[q]+f' dtemp={dt*frac if int(q[1:])>14 else drv}' for q in ['Q7','Q8','Q9','Q10','Q15','Q16','Q17','Q18']})
def save(n,h,rows):
 with (out/(n+'.csv')).open('w',newline='') as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(rows)
rows=[]
for dt in [0,20,40,60]:
 for frac in [0,.5,.75,1]:
  for drv in [0,dt*.3]:
   k=hot(dt,frac,drv)
   for fault,params in [('normal',{}),('Q15_open',{'Q15':k['Q15']+' area=1e-10'}),('R22_open',{'R22':'ul ma 1e10'}),('R34_open',{'R34':'ma dl 1e10'}),('one_cold',{'Q15':lines['Q15']}),('Q15_short',{'.op':'\nRfail ul dl .01'})]:
    v=dc(**(k|params));rows.append([fault,dt,frac,drv,*v]);
    if dt==40 and frac==.75 and drv==12:print(fault,v[5])
for t in [0,27,47,67,87]:rows.append(['uniform',t-27,1,t-27,*dc(**{'.temp':t})])
for sign in [-1,1]:
 for tol in [.001,.01,.05]:
  k={r:lines[r].split()[0]+' '+lines[r].split()[1]+' '+str(val*(1+sign*tol*sgn)) for r,val,sgn in [('R22',1740,1),('R35',1740,1),('R34',680,-1),('R36',680,-1)]};rows.append(['ratio',sign*tol,0,0,*dc(**k)])
save('bias','case rise_C_or_tolerance tracking driver_rise_C FP FN Z L_mV R_mV I28_mA P24_W P25_W I29_mA I31_mA I30_mA',rows)
rows=[];tones=[];loops=[]
for tag,kw in [('nominal',{}),('warm',hot(40,.75,12))]:
 run('ac dec 200 1 1gig',**kw);g=abs(vec('spkl'));f=vec('frequency').real;db=20*np.log10(g/g[600]);b=(f>=20)&(f<=20000);assert np.isfinite(db).all();run('noise v(spkl) vin dec 100 20 20k',**kw);n=vec('onoise_total')[0];rows.append([tag,g[600],min(db[b]),max(db[b]),n,20*np.log10(np.sqrt(8)/n)]);print(rows[-1],flush=True)
 for contact in ['.03','1e9']:
  for cable in (1,2000,10000):
   for lead in (0,1,3):
    run('ac dec 200 1 1gig',**kw,Vin='src 0 ac 0',Vfb='sense ol ac 1',RcontactL='ol spkl '+contact,Ccable=f'ol 0 {cable}p',C22=f'fl kl {3.3+lead}p');t=-vec('ol')/vec('sense');ix=np.where(np.diff(np.sign(abs(t)-1)))[0];pm=180+np.unwrap(np.angle(t))*180/np.pi;assert len(ix) and np.isfinite(t).all()
    for i in ix:loops.append([tag,contact,cable,lead,f[i],pm[i]])
 for p,step,hz in [(1,.5,1000),(20,.5,1000),(20,.25,1000),(20,.05,10000),(1,.05,10000)]:
  tones.append([tag,*tone(p,step,hz,**kw)]);print(tag,p,hz,tones[-1][6],flush=True)
save('ac','case V_V low_dB high_dB noise_V SNR1_dB',rows);save('loop','case contact_ohm cable_pF extra_pF crossing_Hz PM_deg',loops);save('thd','case Hz target_W step_us input_Vpk left_W left_pct right_W right_pct DC_W peak_I28_A',tones);print(min(loops,key=lambda x:x[-1]))

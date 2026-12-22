from engine import *
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=root/'results';out.mkdir(exist_ok=True)
def save(name,h,data):
 with (out/(name+'.csv')).open('w',newline='') as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(data)
def op(k):
 run('op',**k);i=vec('l1#branch')[0];p=(vec('rail')[0]-vec('s')[0])*i;return [i,p,vec('gate')[0],vec('out')[0]]
def trim(x):return dict(Rupper=f'hi tap {max(.01,20000*(1-x))}',Rlower=f'tap 0 {max(.01,20000*x)}')
def bias(k):
 lo=0;hi=1
 for _ in range(24):
  x=(lo+hi)/2
  if op(k|trim(x))[0]<1:lo=x
  else:hi=x
 return x
ac=[];dc=[];tones=[];events=[];fig,ax=plt.subplots(1,2,figsize=(11,4.4),layout='constrained')
for tag,base in [('original',dict(R6='adj 0 1e14',C2='s x 6200u')),('trial100k',dict(R6='adj 0 100k')),('R01',{})]:
 x=bias(base);k=base|trim(x);print(tag,x,op(k));assert abs(op(k)[0]-1)<.0001
 for v in (10.8,12,13.2):
  for vt in (2,3,4):
   for r in (.5,1,2):
    z=k|dict(Vdd=f'rail 0 {v}',Rdcr=f'dc 0 {r}',**{'.model':f'proxy NMOS(level=1 VTO={vt} KP=4 lambda=.002)'})
    for key,mod in [('set',{}),('max',trim(1)),('min',trim(0)),('open_wiper',dict(Rwiper='tap adj 1e14')),('open_low',dict(Rlower='tap 0 1e14'))]:
     dc.append([tag,key,v,vt,r,x,*op(z|mod)])
 for rl,cap in [(8,0),(8,1e-8),(4,0),(1e8,1e-8)]:
  run('ac dec 100 1 10meg',**k,Rload=f'out 0 {rl}\nCcable out 0 {max(1e-14,cap)}');f=vec('frequency').real;g=abs(vec('out'));assert np.isfinite(g).all();db=20*np.log10(g/g[300]);b=(f>=20)&(f<=20000);ac.append([tag,rl,cap,g[300],np.interp(20,f,db),min(min(db[b]),np.interp(20,f,db),np.interp(20000,f,db)),max(max(db[b]),np.interp(20,f,db),np.interp(20000,f,db)),max(db)])
  if rl==8 and not cap:ax[0].semilogx(f,db,label=tag);print(ac[-1])
 for hz in [100,1000,10000]:
  for step in ([.5,.25] if hz==1000 else [.1 if hz==10000 else 5]):
   run(f'ac lin 1 {hz} {hz}',**k);amp=np.sqrt(1.6)/abs(vec('out')[0]);dt=step*1e-6
   for j in range(2):
    run(f'tran {dt} {20/hz} 0 {dt}',**k,Vin=f'src 0 sin(0 {amp} {hz})');t=vec('time');assert t[-1]>=19.999/hz and np.all(np.diff(t)>0);u=np.linspace(14/hz,20/hz,32768,endpoint=False);y=np.interp(u,t,vec('out'));win=np.hanning(32769)[:-1];a=abs(np.fft.rfft(y*win))*2/win.sum();power=a[6]**2/16;thd=100*np.linalg.norm(a[12:61:6])/a[6];assert np.isfinite(thd)
    if j==0:amp*=np.sqrt(.1/power)
   tones.append([tag,hz,step,amp,power,thd]);print(tones[-1]);assert abs(power-.1)<.001
 for name,mod in [('rail',dict(Vdd='rail 0 PWL(0 0 .01 0 .03 12 .8 12 .82 0)')),('lost_wiper',dict(Rwiper='tap adj 1e14\nSlink tap adj ctrl 0 edge\nVctrl ctrl 0 PWL(0 1 .01 1 .01001 0)\n.model edge SW(Ron=.01 Roff=1e14 Vt=.5)'))]:
  run('tran 20u 1.5 0 20u',**(k|mod));t=vec('time');i=vec('l1#branch');assert t[-1]>1.499 and np.isfinite(i).all() and np.all(np.diff(t)>0);events.append([tag,name,max(abs(vec('out'))),max(abs(vec('gate')-vec('s'))),max(abs(i)),i[-1],min(vec('s')-vec('x'))]);print(events[-1]);
  if name=='lost_wiper':ax[1].plot(t,i,label=tag)
save('bias','case fault VDD VTO DCR nominal_fraction current_A MOS_W gate_V out_V',dc);save('ac','case load_ohm cable_F gain_1k dB20 min_band_dB max_band_dB max_all_dB',ac);save('tone','case Hz step_us input_pk_V W THD_pct',tones);save('events','case event peak_out_V peak_abs_Vgs peak_L_A final_L_A min_C2_V',events)
ax[0].set(xlim=(10,50000),ylim=(-2,1),xlabel='Hz',ylabel='dB re 1 kHz',title='8 Ω  /  small-signal response');ax[1].set(xlabel='seconds',ylabel='choke current (A)',title='Wiper opens at 10 ms  /  zero input');fig.suptitle('MoFo   •   12 V proxy simulation   |   matched 1 A idle, not a trim instruction')
for a in ax:a.grid(alpha=.22);a.legend()
fig.savefig(out/'comparison.png',dpi=150)
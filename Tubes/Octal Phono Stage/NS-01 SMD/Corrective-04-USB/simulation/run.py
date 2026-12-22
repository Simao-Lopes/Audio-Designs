from engine import *
import hashlib,re,csv,engine
lib=Path(sys.argv[2]).read_bytes()
assert hashlib.sha256(lib).hexdigest()=='c130cbd159cc72e36dc9fb368c2491cee6329a5312ed3c85641c7b8492433391'
assert not ng.ngSpice_Command(b'set ngbehavior=psa')
engine.cards='.param temp=27\n'+lib.decode('latin1').replace('|','||')
def switch(m):
 a=m[0]; on,off=[float(re.search(k+r'=([\d.E-]+)',a)[1]) for k in ('VON','VOFF')];on*=.001 if 'MV' in a else 1
 return '.model '+a.split()[1]+' SW(Ron='+re.search('RON=([^ ]+)',a)[1]+' Roff=1e12 Vt='+str((on+off)/2)+' Vh=0)'
engine.cards=re.sub(r'(?im)^\.model .*VSWITCH.*',switch,engine.cards)
def table(m):
 pts=[tuple(map(float,a.split(','))) for a in re.findall(r'\+\((.*?)\)',m[0])]
 terms=[str(pts[0][1])]+[f'{(v-u)/(b-a)}*max(0,min(V(VC+,VC-),{b})-{a})' for (a,u),(b,v) in zip(pts,pts[1:])]
 return 'G1 IOUT+ IOUT- VALUE={'+'+'.join(terms)+'}'
engine.cards=re.sub(r'(?m)^G1 .* TABLE .*?(?:\n\+.*)+',table,engine.cards.replace('\r',''))
stage=(root/'stage.cir').read_text().split('.subckt')[0]
def deck(shared=True,rf='10k',cf='4.7u',load=32,pf=100,spread=0,offset=0,rb=1):
 s=stage.replace('Vsig src 0 AC 1','Vsig src 0 AC 1\nVp vp 0 5\nVn vn 0 -5').replace('Rleak dead 0 1G','')
 if shared:
  s=re.sub(r'^(C25|C26|R10|R11) .*','',s,flags=re.M).replace('p2','p1').replace('p4','p3')
 s=re.sub(r'^(X\w+ \w+ \w+) (\w+) amp',r'\1 vp vn \2 OPA167x',s,flags=re.M)
 s=re.sub(r'^(R[3456] .* )10k',r'\g<1>'+rf,s,flags=re.M);s=re.sub(r'^(C1[67] .* )4.7u',r'\g<1>'+cf,s,flags=re.M)
 s=s.replace('X2b p1 ','X2b sense ').replace('X2b p2 ','X2b sense ')+f'\nVoff sense {"p1" if shared else "p2"} {offset}\n'
 for i in [23,24,25,26]:s=re.sub(f'^(C{i} .* )4.7u',r'\g<1>'+str(4.7*(1+(spread if i<25 else -spread)))+'u',s,flags=re.M)
 s=re.sub(r'^(R1[2345] .* )1$',lambda m:m[1]+str(rb),s,flags=re.M)
 return s.replace(' 0 32\n',f' 0 {load}\n').replace(' 0 100p',f' 0 {pf}p')+'.include desktop.inc\n.end\n'
def test(cmd,**args):
 run(cmd,deck=deck(**args))
 if any('warning' in a.lower() for a in log):print(log[:8])
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,2,figsize=(10,4),layout='constrained');rows=[];noise=[]
(root/"final.cir").write_text(deck(rf="4.7k",cf="10u",rb=2.2))
for tag,params in [('R01',dict(shared=False)),('Shared only',{}),('R04',dict(rf='4.7k',cf='10u',rb=2.2))]:
 rb=params.get('rb',1)
 test('noise v(lo) vsig dec 100 20 20k',**params);nv=vec('onoise_total')[0]*1e6;noise.append(nv)
 test('op',**params);dc=vec('lo')[0]*1000;iq=-vec('vp#branch')[0]*1e3
 test('op',offset=.002,**params);circ=abs(vec('o1')[0]-vec('o2')[0])*500/rb
 for rl,pf,sp in [(32,100,0),(32,100,.2),(32,1000,0),(300,1000,0),(1e6,1000,0),(1e6,2000,0)]:
  test('ac dec 200 1 100meg',**params,load=rl,pf=pf,spread=sp);hz=vec('frequency').real;g=abs(vec('lo'));b=abs(vec('ro'));assert len(g)==1601 and np.all(np.diff(hz)>0) and np.isfinite(g+b).all() and np.allclose(g,b,rtol=1e-4,atol=1e-6)
  db=20*np.log10(g/g[600]);imb=abs(vec('o1')-vec('o2'))*50/rb;at=lambda v:np.interp(20,hz,v);r=[tag,rl,pf,sp,g[600],at(db),max(db),at(imb),dc,iq,circ,nv,min(db[(hz>=20)&(hz<=20000)].min(),at(db)),max(db[(hz>=20)&(hz<=20000)].max(),at(db)),hz[np.argmax(db)]];rows.append(r);print(tag,*[round(float(x),5) for x in r[1:]])
  if sp:ax[0].semilogx(hz,imb,label=tag,linestyle='--' if tag=='R04' else '-')
with (root/'comparison.csv').open('w',newline='') as stream:
 out=csv.writer(stream);out.writerow('design ohm pF spread gain1k relative20_dB peak_dB circulating20_mA_at100mVpeak dc_mV_32 idlePositive_mA offset2mV_mA noise_uVrms_32 low_dB high_dB peak_Hz'.split());out.writerows(rows)
ax[0].set(xlim=(10,1000),xlabel='Hz',ylabel='mA peak',title='Circulating current • ±20% branch stress');ax[0].legend();ax[1].bar(['R01','Shared only','R04'],noise,color=['#aa5740','#787f94','#007873']);ax[1].set(title='Output noise • 20 Hz – 20 kHz',ylabel='µV RMS');fig.suptitle('NS-01   /   TI macro screen   •   ±5 V   •   32 Ω   •   100 pF   •   27 °C');fig.savefig(root/'comparison.png',dpi=150)
for row in rows:
 assert np.isfinite(row[1:]).all()
 if row[0]=='R04':assert 1.90<=row[4]<=2.10 and row[12]>=-1 and row[13]<=1 and row[6]<1
print('Noise reduction %',100*(1-noise[-1]/noise[0]))
with (root/'rejection.csv').open('w',newline='') as stream:
 out=csv.writer(stream);out.writerow(['rail','Hz','output_V_per_V','rejection_dB'])
 for rail in ('Vp vp 0 5','Vn vn 0 -5'):
  stim=deck(rf='4.7k',cf='10u',rb=2.2).replace('Vsig src 0 AC 1','Vsig src 0 DC 0 AC 0').replace(rail,rail+' AC 1')
  run('ac dec 100 1 10meg',deck=stim)
  for i in [200,300,400,500,np.argmin(abs(vec("frequency").real-220000)),600]:
   v=abs(vec('lo')[i]);assert 0<v<1;out.writerow([rail[:2],round(vec('frequency')[i].real),v,-20*np.log10(v)])
with (root/'budget.csv').open('w',newline='') as stream:
 out=csv.writer(stream);out.writerow('ohm Vrms mW_each avg_mA peak_mA avg_raw_mA peak_raw_mA Vin low_raw_model_V low_raw_stress_V high_loss_mW_at_peak estimate_USB_avg_mA'.split())
 for rl in (32,80,150,300):
  for rms in (0,.25,.30,.5,.75,1,1.5,2):
   swing=2000*np.sqrt(2)*rms/rl;avg=iq+.5+swing/np.pi;peak=iq+.5+swing
   for vin in (4.5,4.75,4.9,5,5.25):
    line=1.2*(vin/5-1);low=9*(1+line-.075*((peak+6)/111-.1)/.9);stress=9*(.84+line)-.1;high=9*(1.16+line)+.1
    out.writerow([rl,rms,1000*rms**2/rl,avg,peak,avg+6,peak+6,vin,low,stress,(high-5)*peak+high*6,18*(avg+6)/(.7*vin)])
# First-order assumed converter slope and effective raw capacitance; no switching model.
with (root/'dynamic.csv').open('w',newline='') as stream:
 out=csv.writer(stream);out.writerow('ohm Vrms Hz effective_uF Vin min_raw_V max_raw_V fraction_above40mA'.split())
 for rl,rms in [(32,.25),(32,1),(150,1)]:
  for freq in [20,1000,20000]:
   for cap in [.4,1]:
    R=.075*9/(.9*.111);alpha=np.exp(-1/(freq*1000*R*cap*1e-6));v=9.;trace=[]
    load=iq+.5+2000*np.sqrt(2)*rms/rl*np.maximum(0,np.sin(2*np.pi*np.arange(1000)/1000))
    for i in np.tile(load,6):
     target=9*(1-1.2*.05)-R*(i+6-11.1)*.001;v=alpha*v+(1-alpha)*target;trace.append(v)
    out.writerow([rl,rms,freq,cap,4.75,min(trace[-1000:]),max(trace[-1000:]),np.mean(load>40)])
with (root/'sine.csv').open('w',newline='') as stream:
 out=csv.writer(stream);out.writerow('load Vrms_target Vrms_L Vrms_R positive_peak_mA negative_peak_mA'.split())
 for rl,goal in [(32,.25),(150,1),(32,1)]:
  base=deck(rf='4.7k',cf='10u',rb=2.2,load=rl)
  run('ac lin 2 1000 1001',deck=base);amp=goal*np.sqrt(2)/abs(vec('lo')[0]);run('tran 2u 5m 0 2u',deck=base.replace('Vsig src 0 AC 1',f'Vsig src 0 SIN(0 {amp} 1000)'))
  t=vec('time');assert t[-1]>=.004999;mask=t>=.004;grid=np.linspace(.004,.005,1000,endpoint=False)
  rms=lambda node:np.std(np.interp(grid,t,vec(node)))
  vals=[rl,goal,rms('lo'),rms('ro'),max(-vec('vp#branch')[mask])*1e3,max(vec('vn#branch')[mask])*1e3];print(vals);out.writerow(vals)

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
def deck(shared=True,rf='10k',cf='4.7u',load=32,pf=100,spread=0,offset=0,rb=1,raw=0,cap=22,rs=15):
 s=stage.replace('Vsig src 0 AC 1','Vsig src 0 AC 1\nVp vp 0 5\nVn vn 0 -5').replace('Rleak dead 0 1G','')
 if raw:
  supply=f"""Vp rawp 0 {raw}
Vn rawn 0 -{raw}
C12 rawp 0 1u
C13 rawn 0 1u
R16 rawp vp {rs}
R17 rawn vn {rs}
C21 vp 0 {cap}u
C22 vn 0 {cap}u
CbP vp 0 600n
CbN vn 0 600n
Iled 0 vn 1m"""
  s=s.replace('Vp vp 0 5\nVn vn 0 -5',supply)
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
(root/"final.cir").write_text(deck(rf="4.7k",cf="10u",rb=2.2,raw=9))
for tag,params in [('R01',dict(shared=False)),('R04',dict(rf='4.7k',cf='10u',rb=2.2)),('R05',dict(rf='4.7k',cf='10u',rb=2.2,raw=9))]:
 rb=params.get('rb',1)
 test('noise v(lo) vsig dec 100 20 20k',**params);nv=vec('onoise_total')[0]*1e6;noise.append(nv)
 test('op',**params);dc=vec('lo')[0]*1000;iq=-vec('vp#branch')[0]*1e3
 test('op',offset=.002,**params);circ=abs(vec('o1')[0]-vec('o2')[0])*500/rb
 for rl,pf,sp in [(32,100,0),(32,100,.2),(32,1000,0),(300,1000,0),(1e6,1000,0),(1e6,2000,0)]:
  test('ac dec 200 1 100meg',**params,load=rl,pf=pf,spread=sp);hz=vec('frequency').real;g=abs(vec('lo'));b=abs(vec('ro'));assert len(g)==1601 and np.all(np.diff(hz)>0) and np.isfinite(g+b).all() and np.allclose(g,b,rtol=1e-4,atol=1e-6)
  db=20*np.log10(g/g[600]);imb=abs(vec('o1')-vec('o2'))*50/rb;at=lambda v:np.interp(20,hz,v);r=[tag,rl,pf,sp,g[600],at(db),max(db),at(imb),dc,iq,circ,nv,min(db[(hz>=20)&(hz<=20000)].min(),at(db)),max(db[(hz>=20)&(hz<=20000)].max(),at(db)),hz[np.argmax(db)]];rows.append(r);print(tag,*[round(float(x),5) for x in r[1:]])
  if sp:ax[0].semilogx(hz,imb,label=tag,linestyle='--' if tag=='R05' else '-')
with (root/'comparison.csv').open('w',newline='') as stream:
 out=csv.writer(stream);out.writerow('design ohm pF spread gain1k relative20_dB peak_dB circulating20_mA_at100mVpeak dc_mV_32 idlePositive_mA offset2mV_mA noise_uVrms_32 low_dB high_dB peak_Hz'.split());out.writerows(rows)
ax[0].set(xlim=(10,1000),xlabel='Hz',ylabel='mA peak',title='Circulating current • ±20% branch stress');ax[0].legend();ax[1].bar(['R01','R04','R05'],noise,color=['#aa5740','#787f94','#007873']);ax[1].set(title='Output noise • 20 Hz – 20 kHz',ylabel='µV RMS');fig.suptitle('NS-01   /   TI macro screen   •   R01/R04 ±5 V · R05 RC ±9 V   •   32 Ω   •   100 pF   •   27 °C');fig.savefig(root/'comparison.png',dpi=150)
for row in rows:
 assert np.isfinite(row[1:]).all()
 if row[0]=='R05':assert 1.90<=row[4]<=2.10 and row[12]>=-1 and row[13]<=1 and row[6]<1
print('Noise reduction %',100*(1-noise[-1]/noise[0]))
with (root/'rejection.csv').open('w',newline='') as stream:
 out=csv.writer(stream);out.writerow(['rail','Hz','output_V_per_V','rejection_dB'])
 for rail in ('Vp rawp 0 9','Vn rawn 0 -9'):
  stim=deck(rf='4.7k',cf='10u',rb=2.2,raw=9).replace('Vsig src 0 AC 1','Vsig src 0 DC 0 AC 0').replace(rail,rail+' AC 1')
  run('ac dec 100 1 10meg',deck=stim)
  for i in [200,300,400,500,np.argmin(abs(vec("frequency").real-220000)),600]:
   v=abs(vec('lo')[i]);assert 0<v<1;out.writerow([rail[:2],round(vec('frequency')[i].real),v,-20*np.log10(v)])

with (root/'sine.csv').open('w',newline='') as stream:
 out=csv.writer(stream);out.writerow('raw cap_uF R Hz step_us L_rms R_rms IpkP_mA IpkN_mA IavgP_mA IavgN_mA Vmin peak_total_W avg_W max_R_avg_mW source_ohm min_mA'.split())
 fig,ax=plt.subplots(2,1,figsize=(9,5),layout='constrained',sharex=True)
 for raw,cap,rs,h,step in [(9,22,15,1000,2),(9,22,15,1000,1),(6.92,4,15.15,1000,2),(11.08,4,14.85,1000,2),(6.92,4,15.15,20,60),(11.08,4,14.85,20,60),(6.92,4,15.15,20000,.15),(8.535,4,15.15,20,60),(8.535,4,15.15,1000,1.5)]:
  base=deck(rf='4.7k',cf='10u',rb=2.2,raw=raw,cap=cap,rs=rs)
  rout=6.76 if raw==8.535 else 0
  if rout:base=base.replace('Vp rawp','Rp srcp rawp 6.76\nVp srcp').replace('Vn rawn','Rn srcn rawn 6.76\nVn srcn')
  run(f'ac lin 2 {h} {h+1}',deck=base);amp=np.sqrt(2)/abs(vec('lo')[0]);end=max(6/h,.001)
  run(f'tran {step}u {end} 0 {step}u',deck=base.replace('Vsig src 0 AC 1',f'Vsig src 0 SIN(0 {amp} {h})'))
  t=vec('time');assert t[-1]>=end*.99999;grid=np.linspace(end-1/h,end,4000,endpoint=False)
  sample=lambda n:np.interp(grid,t,vec(n));P=-sample('vp#branch');N=sample('vn#branch');L=sample('lo');R=sample('ro');power=raw*(P+N)
  vals=[raw,cap,rs,h,step,np.std(L),np.std(R),max(P)*1000,max(N)*1000,np.mean(P)*1000,np.mean(N)*1000,min(min(sample('vp')),min(-sample('vn'))),max(power),np.mean(power),1000/rs*max(np.mean((sample("rawp")-sample("vp"))**2),np.mean((sample("rawn")-sample("vn"))**2)),rout,1000*min(min(P),min(N))];print('drive',np.round(vals,5),flush=True);out.writerow(vals);stream.flush()
  assert all(.99<v<1.01 for v in vals[5:7]) and max(vals[7:9])<111 and vals[11]>5 and vals[12]<2 and vals[14]<125 and vals[-1]>=11
  if h==1000 and step==1:
   x=(grid-grid[0])*1000;ax[0].plot(x,L,label='Left');ax[0].plot(x,R,'--',label='Right');ax[0].set_ylabel('Output (V)');ax[1].plot(x,P*1000,label='+ rail');ax[1].plot(x,N*1000,label='− rail');ax[1].axhline(111,color='red',ls=':',label='U4 maximum / rail');ax[1].set(xlabel='Time (ms)',ylabel='U4 current (mA)')
   for panel in ax:panel.legend(loc='upper right');panel.grid(alpha=.2)
   fig.suptitle('NS-01 R05  /  1 kHz stereo · 32 Ω per channel · fixed ±9 V before RC');fig.savefig(root/'drive.png',dpi=150)

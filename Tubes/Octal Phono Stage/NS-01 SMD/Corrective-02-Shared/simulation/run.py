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
for tag,params in [('R01',dict(shared=False)),('Shared only',{}),('R02',dict(rf='4.7k',cf='10u',rb=2.2))]:
 rb=params.get('rb',1)
 test('noise v(lo) vsig dec 100 20 20k',**params);nv=vec('onoise_total')[0]*1e6;noise.append(nv)
 test('op',**params);dc=vec('lo')[0]*1000;iq=-vec('vp#branch')[0]*1e3
 test('op',offset=.002,**params);circ=abs(vec('o1')[0]-vec('o2')[0])*500/rb
 for rl,pf,sp in [(32,100,0),(32,100,.2),(32,1000,0),(300,1000,0),(1e6,1000,0),(1e6,2000,0)]:
  test('ac dec 200 1 100meg',**params,load=rl,pf=pf,spread=sp);hz=vec('frequency').real;g=abs(vec('lo'));b=abs(vec('ro'));assert len(g)==1601 and np.all(np.diff(hz)>0) and np.isfinite(g+b).all() and np.allclose(g,b,rtol=1e-4,atol=1e-6)
  db=20*np.log10(g/g[600]);imb=abs(vec('o1')-vec('o2'))*50/rb;at=lambda v:np.interp(20,hz,v);r=[tag,rl,pf,sp,g[600],at(db),max(db),at(imb),dc,iq,circ,nv,min(db[(hz>=20)&(hz<=20000)].min(),at(db)),max(db[(hz>=20)&(hz<=20000)].max(),at(db)),hz[np.argmax(db)]];rows.append(r);print(tag,*[round(float(x),5) for x in r[1:]])
  if sp:ax[0].semilogx(hz,imb,label=tag,linestyle='--' if tag=='R02' else '-')
with (root/'comparison.csv').open('w',newline='') as stream:
 out=csv.writer(stream);out.writerow('design ohm pF spread gain1k relative20_dB peak_dB circulating20_mA_at100mVpeak dc_mV_32 idlePositive_mA offset2mV_mA noise_uVrms_32 low_dB high_dB peak_Hz'.split());out.writerows(rows)
ax[0].set(xlim=(10,1000),xlabel='Hz',ylabel='mA peak',title='Circulating current • ±20% branch stress');ax[0].legend();ax[1].bar(['R01','Shared only','R02'],noise,color=['#aa5740','#787f94','#007873']);ax[1].set(title='Output noise • 20 Hz – 20 kHz',ylabel='µV RMS');fig.suptitle('NS-01   /   TI macro screen   •   ±5 V   •   32 Ω   •   100 pF   •   27 °C');fig.savefig(root/'comparison.png',dpi=150)
# Average current screen, not peak, converter dynamics or a power rating.
with (root/'budget.csv').open('w',newline='') as stream:
 out=csv.writer(stream);out.writerow(['ohm','Vrms_each','mW_each','mA_rail_estimate','mW_reg_estimate','mA_to_42'])
 for rl in (32,300):
  for rms in (0,.25,.5,1):
   load_mA=iq+.5+2000*np.sqrt(2)*rms/(np.pi*rl)
   out.writerow([rl,rms,1000*rms**2/rl,load_mA+6,7*load_mA+12*6,42-load_mA-6])
for row in rows:
 assert np.isfinite(row[1:]).all()
 if row[0]=='R02':assert 1.90<=row[4]<=2.10 and row[12]>=-1 and row[13]<=1 and row[6]<1
print('Noise reduction %',100*(1-noise[-1]/noise[0]))

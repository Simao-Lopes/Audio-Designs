from engine import *
import hashlib,re,csv,engine
lib=Path(sys.argv[2]).read_bytes()
assert hashlib.sha256(lib).hexdigest()=='132e2cce71f8528d5c090632badad903f78f99834b0b654662b5117be34aff9a'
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
# Approximate directly heated stereo triode plus TI macromodel.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def deck(load=32,cap=1500,pf=1000,raw=12,gain=1,heat=1.8,cfb=100,drive=0,fr=1000,side=1,ballast=2.2,plate=68,par=15):
 s=f"""JAN V3 R04  /  audio model; zero is simulation datum only
Vret g 0 -6
Vboost raw g {raw}
Rcoil raw g 1315
Vsys vin g 3.7
Vh hot g {heat}
R11 raw av 4.7
C10 av g 220u

R7 av mid 10k
R8 mid g 10k
C9 mid g 220u
.include desktop.inc
"""
 for i in ['l','r']:
  stim=1 if i=='l' else side
  s+=f"""Vi{i} in{i} g dc 0 ac {stim} sin(0 {stim*drive} {fr})
Rs{i} in{i} tip{i} 100
Cin{i} tip{i} w{i} 4.7u
Rv{i} w{i} g 10k
Rg{i} w{i} grid{i} 10k
Rneg{i} {i}o grid{i} 68k
Cg{i} grid{i} g 10p
Csh{i} p{i} g 22p
Rh{i} hot k{i} 125
Rk{i} k{i} g 56
Rf{i} raw b{i} 1k
Cf{i} b{i} g 100u
Ra{i} b{i} p{i} {plate}k
Bt{i} p{i} k{i} I={{2.85u*{gain}*max(0,V(p{i},k{i})+7*V(grid{i},k{i})-2)^1.8}}
Cp{i} p{i} g {par}p
Cc{i} p{i} sig{i} 1u
Rb{i} sig{i} mid 330k
Cb{i} av g 100n
"""
  for k in 'ab':s+=f'X{i}{k} sig{i} fb{i}{k} av g {i}{k} OPA168x\nCfb{i}{k} {i}{k} fb{i}{k} {cfb}p\nRfb{i}{k} {i}{k} fb{i}{k} 2k\nRlow{i}{k} fb{i}{k} fl{i}{k} 1k\nClow{i}{k} fl{i}{k} g 100u\nR{i}{k} {i}{k} {i} {ballast}\n'
  s+=f'C{i} {i} {i}o {cap}u\nRpick{i} {i}o sns{i} 1Meg\nRbias{i} vin sns{i} 1Meg\nCdet{i} sns{i} g 220n\nRcontact{i} {i}o hp{i} 0.1\nR{i} hp{i} g {load}\nClead{i} hp{i} g {pf}p\nRbleed{i} {i}o g 10k\n'
 return s+'.end\n'
def ac(**kw):
 run('ac dec 100 1 100meg',deck=deck(**kw));hz=vec('frequency').real;g=abs(vec('hpl')-vec('g'));db=20*np.log10(g/g[300]);assert len(g)==801 and np.isfinite(g).all();return hz,db,g[300],np.interp(20,hz,db),np.interp(20000,hz,db),max(db)

(root/'audio.cir').write_text(deck())
def record(name,headers,rows):
 with (root/name).open('w',newline='') as f:
  w=csv.writer(f);w.writerow(headers.split());w.writerows(rows)
rows=[];fig,ax=plt.subplots(1,2,figsize=(11,4),layout='constrained')
for load in (16,32,80,300):
 for cap in (220,1200,1500):
  for gain in (.65,1,1.35):
   kw=dict(load=load,cap=cap,gain=gain);run('op',deck=deck(**kw));dc=lambda node:vec(node)[0]-vec('g')[0];op=[dc('kl'),dc('pl'),dc('sigl'),dc('hpl'),-1000*vec('vboost#branch')[0]];hz,db,g,low,hi,peak=ac(**kw)
   rows.append([load,cap,gain,g,low,hi,peak]+op)
   if gain==1 and load==32:ax[0].semilogx(hz,db,label=f'{cap} µF')
   if cap==1200 and gain==1:print('AC',np.round(rows[-1],5))
record('response.csv','ohm uF tube_scale gain_1k dB20 dB20k peak_dB Fneg_V plate_V bias_V out_DC_V boost_idle_mA',rows)
rows=[]
for load in (16,32,80,300,1e6):
 for pf in (100,500,1000,2000):
  for rz in (0.001,90,100,110):
   ds=deck(load=load,pf=pf,cfb=rz).replace('gridl 68k','gridl 1e12').replace('gridr 68k','gridr 1e12').replace('ac 1 sin','ac 0 sin').replace('.include desktop.inc','Vtest force sigl 0 ac 1\n.include desktop.inc').replace(' sigl fbla av',' force fbla av').replace(' sigl fblb av',' force fblb av');run('ac dec 100 1 100meg',deck=ds);hz=vec('frequency').real;g=abs(vec('hpl')-vec('g'));db=20*np.log10(g/g[300]);rows.append([load,pf,rz,max(db),hz[np.argmax(db)]])
for rz in (0.001,90,100,110):print('peak',rz,max(k[3] for k in rows if k[2]==rz))
record('cables.csv','ohm pf feedback_pF peak_dB peak_Hz',rows)
rows=[]
for load,fr,step in [(32,1000,2),(32,1000,1),(32,20,60),(16,1000,2),(80,1000,2),(300,1000,2)]:
 target=.5 if load==16 else 1;peak=target*np.sqrt(2)/ac(load=load,cap=1200)[2];end=8/fr
 run(f'tran {step}u {end} 0 {step}u',deck=deck(load=load,cap=1200,drive=peak,fr=fr));t=vec('time');assert t[-1]>=end*.9999;grid=np.linspace(end-2/fr,end,4096,endpoint=False)
 q=lambda n:np.interp(grid,t,vec(n));y=q('hpl')-q('g');I=-1000*q('vboost#branch');spec=abs(np.fft.rfft(y-y.mean()))[2:21:2];thd=np.linalg.norm(spec[1:])/spec[0];vals=[load,fr,step,peak,np.std(y),np.std(q('hpr')-q('g')),100*thd,max(q('gridl')-q('kl')),np.mean(I),max(I),min(q('av')-q('g'))];print('tran',np.round(vals,5));assert np.isfinite(vals).all();rows.append(vals)
 if step==1:ax[1].plot(1000*(grid-grid[0]),y,label='Output');ax[1].plot(1000*(grid-grid[0]),q('inl')-q('g'),label='Input')
record('tone.csv','ohm Hz maxstep_us peak_in_V rms_L rms_R proxy_THD_pct max_grid_Fneg_V avg_mA peak_mA min_AV',rows)
ax[0].set(xlim=(10,20000),ylim=(-6,1),xlabel='Hz',ylabel='dB re 1 kHz',title='Bass response / 32 Ω');ax[1].set(xlabel='ms',ylabel='V',title='1 kHz / 32 Ω / both channels driven');fig.suptitle('JAN 6418    •    R04    |    estimated tube curve + TI OPA168x    |    modeled rails')
for z in ax:z.legend();z.grid(alpha=.22)
fig.savefig(root/'response.png',dpi=150)
rows=[]
for load in (16,32,80,300):
 run('noise v(hpl,g) vil dec 100 20 20k',deck=deck(load=load));nv=vec('onoise_total')[0]
 run('ac dec 100 1 1meg',deck=deck(load=load,side=0));sep=20*np.log10(abs((vec('hpl')-vec('g'))/(vec('hpr')-vec('g'))));hz=vec('frequency').real
 rows.append([load,nv*1e6,20*np.log10(1/nv),np.interp(20,hz,sep),sep[300],np.interp(20000,hz,sep)]);print('noise',rows[-1])
record('quality.csv','ohm model_noise_uV SNR_1V_dB separation20 separation1000 separation20k',rows)
# Effective filament, common-mode, one-channel gain and AC load corners.
rows=[]
for hot,raw in [(1.764,11.65),(1.8,12),(1.836,12.35)]:
 for rh in [100,125,150]:
  for emission in [.65,1,1.35]:
   ds=deck(raw=raw,heat=hot,gain=emission).replace('hot kl 125',f'hot kl {rh}');run('op',deck=ds);dd=lambda t:vec(t)[0]-vec('g')[0];row=[hot,raw,rh,emission,dd('hot')-dd('kl'),dd('kl'),dd('pl'),dd('pr')];run('ac lin 2 1000 1001',deck=ds);rows.append(row+[abs(vec('hpl')[0]-vec('g')[0])])
record('bias.csv','HEAT RAW Rhot_L scale_both filament_L Fneg_L plate_L plate_R gain_L',rows)
rows=[]
for mismatch in [0,.001,.01]:
 for os in [0,.002]:
  ds=deck(drive=1.414/ac()[2]).replace('Xlb sigl','Vskew skew sigl '+str(os)+'\nXlb skew').replace('la fbla 2k',f'la fbla {2000*(1+mismatch)}').replace('lb fblb 2k',f'lb fblb {2000*(1-mismatch)}').replace('fbla flla 1k',f'fbla flla {1000*(1-mismatch)}').replace('fblb fllb 1k',f'fblb fllb {1000*(1+mismatch)}')
  run('tran 2u 8m 0 2u',deck=ds);t=vec('time');assert t[-1]>=.0079999;d=(vec('la')-vec('lb'))/4.4;rows.append([mismatch,os,1000*max(abs(d[t>.007]))])
record('sharing.csv','opposing_fraction offset_V peak_imbalance_mA',rows)
rows=[]
for load in [16,32,300,1e6]:
 for cp in [5,15,40]:
  for gm in [.65,1.35]:
   ds=deck(load=load,gain=gm,par=cp,pf=2000).replace('ac 1 sin','ac 0 sin').replace('Rnegl lo gridl','Vtest force lo dc 0 ac 1\nRnegl force gridl');run('ac dec 100 0.001 100meg',deck=ds);hz=vec('frequency').real;L=-(vec('lo')-vec('g'))/(vec('force')-vec('g'));ids=np.where(np.diff(np.sign(np.abs(L)-1)))[0];rows.extend([[load,cp,gm,hz[j],180-abs(np.angle(L[j],deg=True)),max(abs(L/(1+L)))] for j in ids])
record('loop.csv','ohm stray_pF scale crossing_Hz angular_distance_deg peak_T',rows)
print('minimum angle',min(x[4] for x in rows))
rows=[]
for feedback in (False,True):
 ds=deck(cap=1200,drive=1)
 if not feedback:ds=ds.replace('gridl 68k','gridl 1e12').replace('gridr 68k','gridr 1e12').replace('gridl 10k','gridl 1k').replace('gridr 10k','gridr 1k')
 run('ac lin 2 1000 1001',deck=ds);ga=abs(vec('hpl')[0]-vec('g')[0]);ds=ds.replace('sin(0 1 1000)',f'sin(0 {np.sqrt(2)/ga} 1000)');run('tran 1u 8m 0 1u',deck=ds);t=vec('time');assert t[-1]>=.0079999;y=np.interp(np.linspace(.006,.008,4096,endpoint=False),t,vec('hpl')-vec('g'));spec=abs(np.fft.rfft(y-y.mean()))[2:21:2];rows.append([feedback,ga,np.std(y),100*np.linalg.norm(spec[1:])/spec[0]])
print(rows);record('feedback.csv','feedback gain rms proxy_THD_pct',rows)

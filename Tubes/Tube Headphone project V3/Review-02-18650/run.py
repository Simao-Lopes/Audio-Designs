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
# Standalone stereo follower test, NOT a JAN6418 or power converter model.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,2,figsize=(10,4),layout='constrained')
def deck(load,cap,v,amp,fr):
 s=f"""JAN V3 - post-tube stereo follower experiment, DC coupled to ideal midpoint stimulus
Vrail rail 0 {v/2}
Vreturn ret 0 -{v/2}
Vsig sig 0 dc 0 AC 1 SIN(0 {amp} {fr})
.include desktop.inc
"""
 for i in 'lr':
  for k in 'ab':s+=f'X{i}{k} sig {i}{k} rail ret {i}{k} OPA167x\nR{i}{k} {i}{k} {i} 2.2\n'
  s+=f'C{i} {i} {i}o {cap}u\nR{i} {i}o ret {load}\nRz{i} {i}o z{i} 10\nCz{i} z{i} ret 22n\nClead{i} {i}o ret 1n\n'
 return s+'.end\n'
(root/'stage.cir').write_text(deck(32,1500,9,1.465,1000))
with (root/'loads.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('ohm uF rail_V Hz gain_1k bass20_dB peak_dB Vrms_L Vrms_R avg_mA peak_mA'.split())
 for rl in (16,32,80,300):
  for cap in (220,800,1000,1200,1500):
   for v in (8,9):
    run('ac dec 100 1 100meg',deck=deck(rl,cap,v,0,1000));hz=vec('frequency').real;g=abs(vec('lo'));db=20*np.log10(g/g[300]);bass=np.interp(20,hz,db);gain=g[300]
    if v==9 and rl==32:ax[0].semilogx(hz,db,label=f'{cap} µF')
    for fr in ([20,1000] if cap in (800,1200) else [1000]):
     target=.5 if rl==16 else 1;step=1/(fr*500);end=6/fr
     run(f'tran {step} {end} 0 {step}',deck=deck(rl,cap,v,target*np.sqrt(2)/gain,fr));t=vec('time');assert t[-1]>=end*.9999;grid=np.linspace(end-1/fr,end,2000,endpoint=False)
     sample=lambda n:np.interp(grid,t,vec(n));i=-sample('vrail#branch')*1000
     row=[rl,cap,v,fr,gain,bass,max(db),np.std(sample('lo')),np.std(sample('ro')),np.mean(i),max(i)];assert np.isfinite(row).all();w.writerow(row);f.flush()
     if cap==800 and v==9:print(np.round(row,4))
     if cap==1200 and fr==1000 and v==9:ax[1].bar(str(rl),max(i),color='#007970')
ax[0].set(xlim=(10,1000),ylim=(-8,.2),xlabel='Hz',ylabel='dB re 1 kHz',title='32 Ω · coupling sensitivity');ax[0].legend();ax[0].grid(alpha=.25);ax[1].set(xlabel='Load per channel (Ω)',ylabel='Peak current (mA)',title='Stereo · 1 kHz · 0.5 V at 16 Ω, 1 V otherwise');fig.suptitle('JAN V3  /  output stage only · TI OPA167x · ideal 9 V');fig.savefig(root/'loads.png',dpi=150)

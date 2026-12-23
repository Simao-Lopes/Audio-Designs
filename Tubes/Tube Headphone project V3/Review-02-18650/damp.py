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
  s+=f'C{i} {i} {i}o {cap}u\nR{i} {i}o ret {load}\nRz{i} {i}o z{i} {rz}\nCz{i} z{i} ret 22n\nClead{i} {i}o ret 1n\n'
 return s+'.end\n'
with (root/'snubber.csv').open('w',newline='') as stream:
 w=csv.writer(stream);w.writerow('Rz load pf peak_dB Hz gain'.split())
 for rz in (4.7,10,15,22,33,47):
  rb=2.2
  peaks=[]
  for rl in (32,80,300,1e6):
   for pf in (100,500,1000,2000):
    ds=deck(rl,1000,9,0,1000).replace(' 2.2\n',f' {rb}\n').replace('ret 1n',f'ret {pf}p');run('ac dec 100 1 100meg',deck=ds);hz=vec('frequency').real;g=abs(vec('lo'));db=20*np.log10(g/g[300]);peaks.append(max(db));w.writerow([rz,rl,pf,max(db),hz[np.argmax(db)],g[300]])
  print(rz,max(peaks[:12]),max(peaks))

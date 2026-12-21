import ctypes as c,sys,numpy as np
from pathlib import Path
ng=c.CDLL(sys.argv[1]); log=[]
cb=c.CFUNCTYPE(c.c_int,c.c_char_p,c.c_int,c.c_void_p)(lambda s,*a:log.append(s.decode(errors='replace')) or 0)
if ng.ngSpice_Init(cb,None,None,None,None,None,None):raise RuntimeError('init failed')
print(log);log.clear()
class Vector(c.Structure):
    _fields_=[('name',c.c_char_p),('type',c.c_int),('flags',c.c_short),('real',c.POINTER(c.c_double)),('comp',c.POINTER(c.c_double)),('size',c.c_int)]
ng.ngGet_Vec_Info.restype=c.POINTER(Vector)
def vec(n):
    v=ng.ngGet_Vec_Info(n.encode())
    if not v:raise RuntimeError(log[-20:])
    v=v.contents
    if v.real:return np.ctypeslib.as_array(v.real,(v.size,)).copy()
    return np.ctypeslib.as_array(v.comp,(2*v.size,)).view(complex).copy()
deck=Path('lynx.cir').read_text().replace('.include cards.inc',Path(sys.argv[2]).read_text()).replace('1N4148','Dproxy')
def run(cmd,tracking=0,hot=0,temp=27,area=1,amp=0.15,**kw):
    log.clear();ng.ngSpice_Command(b'destroy all');ng.ngSpice_Command(b'remcirc')
    a=[]
    for l in deck.splitlines():
        if not l.strip():continue
        k=l.split()[0]
        if k.startswith('D'):l+=' area='+str(area)
        if k in ('D4','D5'):l+=' dtemp='+str(tracking)
        if k=='Vin':l=l.replace('0.15',str(amp))
        if k in kw:l=l.rsplit(' ',1)[0]+' '+str(kw[k])
        if k in ('Q8','Q9'):l+=' dtemp='+str(hot)
        if k=='.temp':l='.temp '+str(temp)
        a.append(l.encode())
    if ng.ngSpice_Circ((c.c_char_p*(len(a)+1))(*a,None)):raise RuntimeError(log)
    ng.ngSpice_Command(cmd.encode())
    if any('error' in l.lower() or 'aborted' in l.lower() for l in log):raise RuntimeError(log[-20:])
def dc(**kw):
    run('op',**kw);o=vec('out')[0];return np.array([o,(vec('n26')[0]-o)/.33,(o-vec('n27')[0])/.33,-vec('vpos#branch')[0],vec('n5')[0]])*1000
def ac(**kw):
    run('ac dec 200 1 10meg',**kw);return vec('frequency').real,20*np.log10(abs(vec('out')))
import csv,itertools
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
original=deck
cfg=dict(C1='150n',C5='100n',R2=43000)
rows=[]
def record(test,scenario,*values):
    rows.append([test,scenario,*values]);print(rows[-1],flush=True)
fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained')
for label,opts,col in [('Legacy',{},'#be4c31'),('Corrective 01',cfg,'#006c66')]:
 f,g=ac(**opts);ref=g[600];axes[0].semilogx(f,g-ref,label=label,color=col);record('gain dB,20/38/20k re 1k',label,ref,*list(np.interp([20,38,20000],f,g)-ref));record('DC mV,R16 mA,R17 mA',label,*dc(**opts)[:3]);record('R16 mA outputs +40C;max trim cold',label,dc(**opts,hot=40)[1],dc(**opts,RV2=1000 if not opts else 100)[1]);powers=[];dist=[]
 for watts in [1,5,10,14]:
  for step in ([1,.5] if watts==10 else [1]):
   drive=np.sqrt(16*watts)/10**(ref/20);run(f'tran {step}u 100m 80m {step}u',amp=drive,**opts);t=vec('time');y=vec('out');assert t[-1]>=.09999999 and np.all(np.diff(t)>0) and np.isfinite(y).all();a=np.interp(.081+np.arange(18000)*1e-6,t,y);h=abs(np.fft.rfft(a*np.hanning(len(a))))[18:181:18]*4/(len(a)-1);power=h[0]**2/16;thd=100*np.linalg.norm(h[1:])/h[0];record('1kHz max step us,W,THD %',label,step,power,thd)
   if step==1:powers.append(power);dist.append(thd)
 axes[1].plot(powers,dist,'o-',label=label,color=col)
axes[0].set(xlim=(10,20000),ylim=(-14,8),xlabel='Frequency (Hz)',ylabel='dB re 1 kHz');axes[1].set(xlabel='1 kHz fundamental (W)',ylabel='THD (%)')
for a in axes:a.legend();a.grid(alpha=.22)
fig.suptitle('LYNX AMP   /   TO-264 only    •    assumed ±18 V, 8 ohm    •    simulation, not hardware',weight='bold');fig.savefig('comparison.png',dpi=145)
with open('results.csv','w',newline='') as stream:csv.writer(stream,lineterminator='\n').writerows(rows)

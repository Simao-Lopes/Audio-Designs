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
fig,axes=plt.subplots(1,3,figsize=(14,4),layout='constrained')
for name,opts,color in [('Legacy',{},'#b04d30'),('Correction',cfg,'#006d69')]:
    f,g=ac(**opts);ref=g[600];axes[0].semilogx(f,g-ref,color=color,label=name)
    record('gain dB 1k, relative 20/38/20k',name,ref,*list(np.interp([20,38,20000],f,g)-ref))
    record('offset mV / R16 mA / R17 mA',name,*dc(**opts)[:3])
for ratio in (0,.5,1):
    temps=np.arange(0,51,5);curr=[dc(**cfg,hot=t,tracking=t*ratio)[1] for t in temps]
    axes[1].plot(temps,curr,label=f'{ratio:.0%} tracking');record('R16 mA at +40C',str(ratio),curr[8])
for r in [1,80,100,1000,1e10]:record('RV2 ohm / R16 mA cold,hot',str(r),dc(**cfg,RV2=r)[1],dc(**cfg,RV2=r,hot=40)[1])
for a,b,d in itertools.product([.95,1.05],[.95,1.05],[.8,1.2]):
    f,g=ac(C1=150e-9*a,C5=100e-9*b,C2=10e-6*d,R2=43000);z=g[(f>=19.9)&(f<=20100)]-g[600];record('relative dB min,max',f'{a}/{b}/{d}',z.min(),z.max())
for cap in ['1p','1n','10n','100n']:
    deck=original.replace('.options','Ctest out 0 '+cap+'\n.options');f,g=ac(**cfg);record('HF peak dB re 1k,Hz',cap,g.max()-g[600],f[g.argmax()]);axes[2].semilogx(f,g-g[600],label=cap+'F')
for ax,title,lim,ylab,xlab in zip(axes,['Bass response','D4/D5 temperature tracking','Added output capacitance'],[(10,1000),(0,50),(1e4,1e7)],['dB re 1 kHz','R16 idle current (mA)','dB re 1 kHz'],['Hz','Q8/Q9 rise (deg C)','Hz']):
    ax.set(title=title,xlim=lim,xlabel=xlab,ylabel=ylab);ax.legend(fontsize=8);ax.grid(alpha=.22)
axes[0].set_ylim(-14,8);fig.suptitle('LYNX MINI   /   Corrective revision 01     •     ngspice 46   /   8 ohm   /   diode proxy',weight='bold');fig.savefig('corrective.png',dpi=135)
for rail in ('Vpos','Vneg'):
    deck=original.replace('ac 1','ac 0').replace(rail+(' vp 0 18' if rail=='Vpos' else ' vn 0 -18'),rail+(' vp 0 18' if rail=='Vpos' else ' vn 0 -18')+' ac 1');f,g=ac(**cfg);record('rail attenuation dB 100Hz,1k,10k',rail,*(-g[[400,600,800]]))
deck=original.replace('ac 1','ac 0').replace('Rload out 0 8','Itest 0 out ac 1');run('ac lin 1 1k 1k',**cfg);z=abs(vec('out')[0]);record('Zout ohm,DF','1k',z,8/z)
for rl in (8,4):
    deck=original;f,g=ac(**cfg,Rload=rl)
    for hz,watts in [(100,1),(1000,1),(10000,1),(1000,10),(1000,14),(1000,18)]:
        gain=10**(np.interp(hz,f,g)/20);amp=np.sqrt(2*rl*watts)/gain
        deck=original.replace('0.15 1k)',f'0.15 {hz})');step=1/(hz*800);end=40/hz
        run(f'tran {step} {end} {end/2} {step}',amp=amp,Rload=rl,**cfg);t=vec('time');assert t[-1]>=end*.999999
        tt=(21+np.arange(18000)/1000)/hz
        def grab(n):return np.interp(tt,t,vec(n))
        y=grab('out');h=abs(np.fft.rfft(y*np.hanning(len(y))))[18:181:18]*4/(len(y)-1)
        pin=18*np.mean(grab('vneg#branch')-grab('vpos#branch'));p=h[0]**2/(2*rl)
        record('fundamental W, THD %, DC W, efficiency %, C2 min V',f'{rl}ohm {hz}Hz {watts}W request',p,100*np.linalg.norm(h[1:])/h[0],pin,100*p/pin,min(grab('n5')))
with open('corrective.csv','w',newline='') as stream:csv.writer(stream,lineterminator='\n').writerows(rows)

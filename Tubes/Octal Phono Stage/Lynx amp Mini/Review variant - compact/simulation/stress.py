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
for comp in ['47p','100p','270p','330p']:
 for load in ('1p','10n','100n'):
    deck=original.replace('.options','Ctest out 0 '+load+'\n.options');f,g=ac(C3=comp,**cfg)
    deck=deck.replace('ac 1','ac 0').replace('C5 n6 out','C5 n6 sense').replace('R10 n5 out','R10 n5 sense').replace('.options','Vinj sense out 0 ac 1\n.options')
    run('ac dec 200 1 100meg',C3=comp,**cfg);loop=-vec('out')/vec('sense');freq=vec('frequency').real
    ph=np.unwrap(np.angle(loop))*180/np.pi;ph-=360*round(ph[800]/360)
    cr=np.where(np.diff(np.sign(abs(loop)-1)))[0];pc=np.where(np.diff(np.sign(ph+180)))[0]
    record('peak dB, crossover Hz, approximate PM deg, GM dB',comp+' '+load,g.max()-g[600],freq[cr[-1]],ph[cr[-1]]+180,-20*np.log10(abs(loop[pc[0]])))
 deck=original.replace('sin(0 0.15 1k)','pulse(-0.45 0.45 1m 10n 10n 50u 100u)');run('tran 5n 1.12m 0.99m 50n',C3=comp,**cfg);t=vec('time');y=vec('out');record('max rise, fall V/us',comp,max(np.diff(y)/np.diff(t))/1e6,min(np.diff(y)/np.diff(t))/1e6)
 deck=original.replace('sin(0 0.15 1k)','sin(0 0.15 10k)');run('tran 100n 5m 2m 100n',C3=comp,amp=.505,**cfg);t=vec('time');y=np.interp(.0021+np.arange(28000)*1e-7,t,vec('out'));h=abs(np.fft.rfft(y*np.hanning(len(y))))[28:281:28]*4/(len(y)-1);record('10kHz W,THD %',comp,h[0]**2/16,100*np.linalg.norm(h[1:])/h[0])
deck=original.replace('Vpos vp 0 18','Vpos vp 0 PWL(0 0 10m 18 250m 18 260m 0)').replace('Vneg vn 0 -18','Vneg vn 0 PWL(0 0 10m -18 250m -18 260m 0)')
run('tran 10u 500m 0 5u',amp=0,**cfg);t=vec('time');y=vec('out');record('on peak abs V,off peak abs V,min C2 V','10ms symmetric ramps',max(abs(y[t<.25])),max(abs(y[t>=.25])),min(vec('n5')))
deck=original.replace('Vin src 0 dc 0 ac 1 sin(0 0.15 1k)','Bmix src 0 V=0.08*(sin(2*pi*19000*time)+sin(2*pi*20000*time))')
run('tran 100n 12m 1m 100n',**cfg);t=vec('time');y=np.interp(.0015+np.arange(100000)*1e-7,t,vec('out'));h=abs(np.fft.rfft(y*np.hanning(len(y))))*4/(len(y)-1);record('19k,20k Vpk,1k difference dBc re 19k','two-tone',h[190],h[200],20*np.log10(h[10]/h[190]))
deck=original;run('noise v(out) vin dec 100 20 20k',**cfg);noise=vec('onoise_total')[0];record('output noise Vrms, SNR dB re 10W','20Hz-20kHz',noise,20*np.log10(np.sqrt(80)/noise))
with open('stress.csv','w',newline='') as stream:csv.writer(stream,lineterminator='\n').writerows(rows)
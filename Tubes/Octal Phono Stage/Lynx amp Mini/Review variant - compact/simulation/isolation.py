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
for inductance in ('0','0.5u','1u','2u'):
 comp='47p'
 for load in ('1p','10n','100n'):
    deck=original.replace('.options','Ctest load 0 '+load+'\n.options').replace('Rload out 0 8','Rload load 0 8\n'+('Vlink out load 0' if inductance=='0' else 'Liso out mid '+inductance+'\nRwire mid load 0.04\nRdamp out load 4.7'));f,g=ac(C3=comp,**cfg);g=20*np.log10(abs(vec('load')))
    deck=deck.replace('ac 1','ac 0').replace('C5 n6 out','C5 n6 sense').replace('R10 n5 out','R10 n5 sense').replace('.options','Vinj sense out 0 ac 1\n.options')
    run('ac dec 200 1 100meg',C3=comp,**cfg);loop=-vec('out')/vec('sense');freq=vec('frequency').real
    ph=np.unwrap(np.angle(loop))*180/np.pi;ph-=360*round(ph[800]/360)
    cr=np.where(np.diff(np.sign(abs(loop)-1)))[0];pc=np.where(np.diff(np.sign(ph+180)))[0]
    record('peak dB, crossover Hz, approximate PM deg, GM dB',inductance+' '+load,g.max()-g[600],freq[cr[-1]],ph[cr[-1]]+180,-20*np.log10(abs(loop[pc[0]])))
deck=original
for bad in ['100','1e10']:
 for shunt in [1e10,150,100]:
    deck=original.replace('.options','Rlimit n10 n11 '+str(shunt)+'\n.options');record('R16 mA at 27C,outputs +40C',bad+' parallel '+str(shunt),dc(**cfg,RV2=bad)[1],dc(**cfg,RV2=bad,hot=40)[1])
for bypass in ['1p','100n','10u','100u']:
 deck=original.replace('Vpos vp 0 18','Vpos supply 0 18 ac 1\nRh supply wire 0.1\nLh wire vp 1u\nRb vp cap 0.08\nCb cap 0 '+bypass).replace('dc 0 ac 1','dc 0 ac 0');f,g=ac(**cfg);r=20*np.log10(abs(vec('vp')));record('rail peak dB,Hz,output feedthrough dB at 100k',bypass,r.max(),f[r.argmax()],g[1000])
with open('isolation.csv','w',newline='') as stream:csv.writer(stream,lineterminator='\n').writerows(rows)

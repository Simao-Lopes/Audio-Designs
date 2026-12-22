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
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
ng.ngSpice_Command(b'version');print(log);log.clear()
deck=(root/'fault.cir').read_text()
a=[l.encode() for l in deck.splitlines() if l.strip()]
if ng.ngSpice_Circ((c.c_char_p*(len(a)+1))(*a,None)) or ng.ngSpice_Command(b'run'):raise RuntimeError(log)
print(log)
x=vec('shared');i=-vec('vplus#branch');j=-vec('vminus#branch')
p=(vec('pos')-x)*i;q=(vec('neg')-x)*j
rows=np.column_stack([x,i,j,p,q,p+q])
assert rows.shape==(481,6) and np.isfinite(rows).all() and np.allclose(x,np.linspace(-24,24,481))
assert np.allclose(p,(24-x)**2/82) and np.allclose(q,(-24-x)**2/82)
print(rows[[0,240,-1]],np.maximum(p,q).min(),(p+q).min())
np.savetxt(root/'sweep.csv',rows,delimiter=',',header='shared_V,R24_A,R25_A,R24_W,R25_W,total_W',comments='',fmt='%.9f')
fig,ax=plt.subplots(figsize=(9,4.4),layout='constrained');ax.plot(x,p,label='R24   +24 V',color='#b34318');ax.plot(x,q,label='R25   −24 V',color='#00768c');ax.plot(x,p+q,'--',color='#243048',label='Combined');ax.legend(ncol=3,loc='upper center');ax.set(xlabel='Forced shared node voltage (V)',ylabel='Dissipation (W)',ylim=(0,32),xlim=(-24,24));ax.grid(alpha=.18);ax.set_title('LynxZ   /   Even the lowest combined loss is 14.05 W',loc='left',weight='bold');ax.scatter([0,0],[p[240],p[240]+q[240]],color='#243048');ax.annotate('7.02 W each at 0 V',(0,7.02),xytext=(0,2),ha='center',arrowprops=dict(arrowstyle='->'));fig.savefig(root/'power.png',dpi=155)

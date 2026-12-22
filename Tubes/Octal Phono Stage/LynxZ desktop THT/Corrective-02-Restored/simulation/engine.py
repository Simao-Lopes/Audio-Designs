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
root=Path(__file__).resolve().parent
cards=Path(sys.argv[2]).read_text().replace('1N4148','Dproxy')
ng.ngSpice_Command(b'version');print(log[:3]);loaded=False
def run(cmd,**params):
 global loaded
 if loaded:ng.ngSpice_Command(b'destroy all');ng.ngSpice_Command(b'remcirc')
 log.clear();a=[]
 for line in (root/params.get('source','stereo.cir')).read_text().replace('.include desktop.inc',cards).splitlines():
  if not line.strip():continue
  k=line.split()[0]
  if k in params:line=line.split(' ',1)[0]+' '+str(params[k])
  if k in ['Q11','Q12','Q13','Q14']:line+=' dtemp='+str(params.get('rise',0))
  a.extend(part.encode() for part in line.splitlines() if part.strip())
 if ng.ngSpice_Circ((c.c_char_p*(len(a)+1))(*a,None)) or ng.ngSpice_Command(cmd.encode()):raise RuntimeError(log[-10:])
 loaded=True
 if any('aborted' in l.lower() or 'error:' in l.lower() for l in log):raise RuntimeError(log[-10:])
def dc(**kw):
 run('op',**kw);v=lambda n:vec(n)[0];return np.array([v('fp'),v('fn'),v('z'),v('ol')*1000,v('orr')*1000,(v('el')-v('ol'))/.47*1000,(v('vp')-v('fp'))**2/82,(v('fn')-v('vn'))**2/82,(v('ol')-v('ml'))/.47*1000,(v('er')-v('orr'))/.47*1000,(v('orr')-v('mr'))/.47*1000])

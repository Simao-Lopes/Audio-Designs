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
def run(cmd,hot=0,temp=27,area=1,amp=0.15,**kw):
    log.clear();ng.ngSpice_Command(b'destroy all');ng.ngSpice_Command(b'remcirc')
    a=[]
    for l in deck.splitlines():
        if not l.strip():continue
        k=l.split()[0]
        if k.startswith('D'):l+=' area='+str(area)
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
def tone(amp,step,**kw):
    run(f'tran {step}u 100m 80m {step}u',amp=amp,**kw)
    t=vec('time');y=vec('out');assert t[-1]>=.09999999
    a=np.interp(.081+np.arange(18000)*1e-6,t,y)
    h=abs(np.fft.rfft(a*np.hanning(len(a))))[18:181:18]*4/(len(a)-1)
    return h[0]**2/16,100*np.linalg.norm(h[1:])/h[0],max(abs(y))
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,(ax,bx)=plt.subplots(1,2,figsize=(12,4.5),layout='constrained',width_ratios=[1.6,1])
rows=[];tones=[];curves={}
for label,color,opt in [('As drawn','#ad4829',{}),('Trial','#00756d',dict(C1='470n',C5='470n',C2='47u',R2=43000))]:
    cfg=dict(RV2=80,**opt)
    f,g=ac(**cfg);curves[label]=g
    ref=np.interp(1000,f,g);band=g[(f>=20)&(f<=20000)]-ref
    print(label,ref,band.min(),band.max(),np.interp(20,f,g)-ref,f[(f<20000)&(f>20)][band.argmax()])
    ax.semilogx(f,g-ref,label=label,color=color,lw=2.3)
    for key,extra in [('nominal',{}),('hot outputs',dict(hot=40)),('all warm',dict(temp=60)),('4 ohm DC',dict(Rload=4)),('15V',dict(Vpos=15,Vneg=-15)),('24V',dict(Vpos=24,Vneg=-24)),('half diode area',dict(area=.5)),('double diode area',dict(area=2)),('low R9',dict(R9=2700)),('high R9',dict(R9=3700))]:
        rows.append([label,key,*dc(**cfg,**extra)])
    settings=[1,30,50,60,70,80,90,100,125,150,175,200,300,500,700,1000]
    for hot in [0,40]:
        data=[dc(RV2=r,hot=hot,**opt) for r in settings]
        for r,v in zip(settings,data):rows.append([label,f'RV2={r} ohm deltaT={hot}',*v])
        if label=='Trial':bx.plot(settings,np.array(data)[:,1],'.-',label=['27 C','Q8/Q9 at 67 C'][bool(hot)],color=['#00756d','#ad4829'][bool(hot)])
    for watts,step in [(1,1),(1,.5),(5,1)]:
        drive=np.sqrt(16*watts)/10**(ref/20)
        tones.append([label,drive,step,*tone(drive,step,**cfg)])
        print(tones[-1])
for file,heads,records in [('bias','case,scenario,offset_mV,R16_mA,R17_mA,positive_supply_mA,C2_mV',rows),('tones','case,source_Vpk,max_step_us,fundamental_W,THD_percent,peak_abs_V',tones),('response','Hz,baseline_dB,trial_dB',zip(f,*curves.values()))]:
    with open(file+'.csv','w',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n');writer.writerow(heads.split(','));writer.writerows(records)
ax.set(xlim=(10,20000),ylim=(-14,8),xlabel='Frequency (Hz)',ylabel='Gain relative to 1 kHz (dB)',title='Bass response  /  8 ohm load')
ax.axhspan(-.5,.5,color='#00756d',alpha=.09);ax.axvline(20,color='gray',ls=':')
bx.set(xlabel='RV2 effective resistance (ohm)',ylabel='R16 idle current (mA)',title='Trial bias  /  sensitivity only')
for a in (ax,bx):a.legend();a.grid(alpha=.22);a.spines[['top','right']].set_visible(False)
fig.suptitle('LYNX MINI   /   ngspice 46     +/−18 V   •   diode proxy   •   not bench data',fontsize=14,weight='bold')
fig.savefig('comparison.png',dpi=145)
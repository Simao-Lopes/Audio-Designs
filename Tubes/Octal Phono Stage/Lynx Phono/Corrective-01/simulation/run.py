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
import csv,json,zipfile,hashlib,re,itertools
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
z=Path(sys.argv[2]);assert hashlib.sha256(z.read_bytes()).hexdigest()=='15924fc7473e70321cea819630034c6f1e53975760acf9fc9495350598aa5b8f'
# Expand only the two linear POLY sources into standard linear sources.
model=[]
for l in zipfile.ZipFile(z).read('RC4558.301').decode().splitlines():
    p=l.split()
    if 'POLY(2)' in p:
        assert p[6]=='0';model.extend([f'EGND 99 avg 3 0 {p[7]}',f'Eavg avg 0 4 0 {p[8]}'])
    elif 'POLY(5)' in p:
        assert p[9]=='0';model.extend(f'Fsum{i} 7 99 {src} {a}' for i,(src,a) in enumerate(zip(p[4:9],p[10:])))
    else:model.append(l)
assert not any('POLY' in l for l in model)

def solve(tag,mm=False,pot=100,cable=100,cmd='ac dec 200 10 100k',change=None):
    log.clear();ng.ngSpice_Command(b'destroy all');ng.ngSpice_Command(b'remcirc')
    vals=json.loads(Path(tag+'.json').read_text());pins=vals['pins'];v=vals['values'];v.update(change or {})
    def n(ref,p):return pins[ref+'.'+str(p)]
    deck=['Lynx Phono '+tag,*model,'Vcc vp 0 15','Vee vn 0 -15']
    for ref,value in v.items():
        if ref[0] in 'RC' and ref!='RV1':
            value=value.strip('´').split('/')[0].split()[0].lower();value=value[:-1] if value.endswith(('uf','nf','pf')) else value;deck.append(f'{ref} {n(ref,1)} {n(ref,2)} {value}')
    for ch,ip,im,op,potpin in [('l',3,2,1,1),('r',5,6,7,4)]:
        deck.extend([f'X{ch} {n("U1",ip)} {n("U1",im)} vp vn {n("U1",op)} RC4558',f'Rpot{ch} {n("RV1",potpin)} {n("RV1",potpin+2)} {max(.001,pot)}',f'V{ch} src{ch} 0 dc 0 ac 1 sin(0 7.07106781m 1k)',f'Rsrc{ch} src{ch} cart{ch} {500 if mm else 10}',f'L{ch} cart{ch} in{ch} {"450m" if mm else "1n"}',f'Ccable{ch} in{ch} 0 {cable}p',f'Rload{ch} out{ch} 0 47k'])
    deck+=['.temp 27','.options reltol=1e-6 vntol=1e-9 abstol=1e-12','.end'];a=[l.encode() for l in deck if l.strip()];
    if ng.ngSpice_Circ((c.c_char_p*(len(a)+1))(*a,None)) or ng.ngSpice_Command(cmd.encode()) or any('error' in l.lower() or 'aborted' in l.lower() for l in log):raise RuntimeError(log[-15:])
    if cmd.startswith('ac'):
        f=vec('frequency').real;assert len(f)>700 and np.all(np.diff(f)>0);h=np.array([20*np.log10(abs(vec('out'+k))) for k in 'lr']);assert np.isfinite(h).all();s=2j*np.pi*f;ref=20*np.log10(abs((1+s*318e-6)/(1+s*3180e-6)/(1+s*75e-6)));e=h-ref;e-=e[:,400,None];return f,h,e
rows=[];curves=[];quality=[];fig,ax=plt.subplots(1,2,figsize=(12,4),layout='constrained')
for tag,col in [('before','#b94325'),('after','#006d68')]:
    for mm in [False,True]:
        for pot in [0,100,200]:
            f,h,e=solve(tag,mm,pot);band=(f>=20)&(f<=20000);vals=np.interp([20,100,1000,10000,20000],f,e[0]);row=[tag,'MM' if mm else 'generator',pot,h[0,400],*vals,max(max(abs(e[0,band])),abs(vals[0]),abs(vals[-1])),max(abs(h[0]-h[1]))];rows.append(row);print(row[:4],np.round(row[4:],4))
            if pot==100:
                ax[int(mm)].semilogx(f,e[0],label=tag,color=col,lw=2);curves.append(e[0])
    solve(tag,True,cmd='op');dc=vec('ampl')[0]
    solve(tag,True,cmd='noise v(outl) vl dec 100 20 20k');noise=vec('onoise_total')[0]
    for step in (1,.5):
        solve(tag,True,cmd=f'tran {step}u 50m 30m {step}u');t=vec('time');assert t[-1]>=.0499999 and np.all(np.diff(t)>0);v=np.interp(.031+np.arange(18000)*1e-6,t,vec('outl'));h=abs(np.fft.rfft(v*np.hanning(len(v))))[18:181:18]*4/(len(v)-1);level=h[0]/np.sqrt(2);quality.append([tag,step,dc,level,noise,20*np.log10(level/noise),100*np.linalg.norm(h[1:])/h[0]])
for a,name in zip(ax,['10 ohm generator','Illustrative MM: 500 ohm + 450 mH']):
    a.set(xlim=(20,20000),xlabel='Frequency (Hz)',ylabel='Error vs RIAA (dB)',title=name);a.axhspan(-1,1,color='#006d68',alpha=.09);a.legend();a.grid(alpha=.22)
fig.suptitle('LYNX PHONO    /    normalized at 1 kHz   •   RV1 100 ohm   •   TI RC4558 model');fig.savefig('response.png',dpi=150)
for file,header,data in [('sweep','case,source,pot_ohm,gain1k_dB,error20,error100,error1k,error10k,error20k,max_abs_dB,channel_delta_dB',rows),('curves','Hz,legacy_gen,legacy_mm,candidate_gen,candidate_mm',zip(f,*curves))]:
    with open(file+'.csv','w',newline='') as stream:writer=csv.writer(stream,lineterminator='\n');writer.writerow(header.split(','));writer.writerows(data)
cases=[]
for cap in ['0.001p','10p','47p','1n']:
    for cable in (50,100,150,200):
        f,h,e=solve('after',True,cable=cable,change={'C6':cap,'C7':cap});a=np.interp(np.geomspace(20,20000,1001),f,e[0]);cases.append([cap,cable,min(a),max(a)])
spread=[]
for a,b,c1,c2 in itertools.product([.99,1.01],[.99,1.01],[.98,1.02],[.98,1.02]):
    f,h,e=solve('after',change={'R7':str(200000*a),'R9':str(15000*b),'C8':str(18*c1)+'n','C10':str(4.7*c2)+'n'});z=np.interp(np.geomspace(20,20000,1001),f,e[0]);spread.append([a,b,c1,c2,min(z),max(z),max(abs((h[0]-h[1])[(f>=20)&(f<=20000)]))])
for file,header,data in [('loading','C6_C7,cable_pF,min_error_dB,max_error_dB',cases),('quality','case,max_step_us,internal_out_dc_V,output_Vrms,noise_Vrms,model_SNR_dB,THD_percent',quality),('corners','R7_factor,R9_factor,C8_factor,C10_factor,min_error_dB,max_error_dB,delta_to_nominal_R_dB',spread)]:
    with open(file+'.csv','w',newline='') as stream:writer=csv.writer(stream,lineterminator='\n');writer.writerow(header.split(','));writer.writerows(data)
print('corners',np.min(spread,axis=0)[4:],np.max(spread,axis=0)[4:])

from audio import *
import csv
out=root/'results';out.mkdir(exist_ok=True)
def save(name,labels,rows):
 with (out/(name+'.csv')).open('w',newline='') as stream:
  w=csv.writer(stream);w.writerow(labels.split());w.writerows(rows)
rows=[]
for damp in ['none','6.8']:
 for load in ('4','8','100meg'):
  for extra in (0,1,3):
   for cable in (1,2000,10000):
    run('ac dec 200 1 1gig',C24='zl 0 100n' if damp=='6.8' else 'zl 0 1e-18',Rload=f'ol 0 {load}',C22=f'fl kl {3.3+extra}p',Ccable=f'ol 0 {cable}p',Vin='src 0 ac 0',Vfb='sense ol ac 1');f=vec('frequency').real;t=-vec('ol')/vec('sense');ix=np.where(np.diff(np.sign(abs(t)-1)))[0];pm=180+np.unwrap(np.angle(t))*180/np.pi;assert len(ix) and np.isfinite(t).all()
    for i in ix:rows.append([damp,load,extra,cable,f[i],pm[i]])
save('parasitics','damping_ohm load_ohm extra_pF cable_pF crossing_Hz PM_deg',rows);print('worst',min(rows,key=lambda a:a[-1]),flush=True)
rows=[]
for scale in (.7,1,1.3):
 for area in (.8,1,1.2):
  params={l.split()[0]:l.split(' ',1)[1]+f' area={area}' for l in (root/'stereo.cir').read_text().splitlines() if l.startswith('D') and 'Dproxy' in l};params['Q1']=f'cl bl tl BC556AP area={scale}';rows.append([scale,area,*dc(**params)[3:6]])
save('spread','Q1_area diode_area L_mV R_mV I28_mA',rows);print('spread',np.round(rows,3),flush=True)
rows=[]
for rail in [21.6,24,26.4]:
 for ma in [0,5,10,15,20,25]:
  run('op',source='dummy.cir',Vpos=f'vp 0 {rail}',Vneg=f'vn 0 -{rail}',Ip=f'fp 0 {ma}m',In=f'0 fn {ma}m');rows.append([rail,ma,vec('fp')[0],vec('fn')[0]]);assert np.allclose(rows[-1][2:],[rail-.082*ma,-rail+.082*ma])
save('dummy','rail_V load_mA FP_V FN_V',rows)
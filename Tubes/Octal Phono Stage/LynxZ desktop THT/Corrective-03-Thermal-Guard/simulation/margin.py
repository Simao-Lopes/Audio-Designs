from engine import *
import csv
out=root/'results';out.mkdir(exist_ok=True);rows=[]
for case in ['rejected','fast','slow','short','hot','dc_fault','dc_minus','lowaux','highaux','stuck']:
 p=dict(source='rejected.cir' if case=='rejected' else 'guard.cir',Vaux='aux 0 PWL(0 0 .02 12)',Vpos='vp 0 PWL(0 0 .02 24)',Vneg='vn 0 PWL(0 0 .02 -24)',Vl='ol 0 SIN(0 20 20 5)')
 if case=='fast':p.update(C30='sl 0 37.6u',C32='timecap 0 26.4u',R41='aux sl 19.98k',R42='sl 0 20.02k',R46='aux hi 10.01k',R48='lo 0 8.30169k',S2='ok 0 sl hi OC8')
 if case=='slow':p.update(C30='sl 0 56.4u',C32='timecap 0 39.6u')
 if case=='hot':p.update(Rcoil='aux magnet 450',Lcoil='magnet drain 2')
 if case in ['lowaux','highaux']:p.update(Vaux='aux 0 PWL(0 0 .02 '+('11.4' if case=='lowaux' else '12.6')+')')
 if case=='short':p.update(Vl='ol 0 PWL(0 0 5 0 5.0001 24 5.04 24 5.0401 0)')
 if case=='stuck':p.update(Vl='ol 0 24')
 if case.startswith('dc_'):p.update(Vl='ol 0 PWL(0 0 5 0 5.0001 '+('24' if case=='dc_fault' else '-24')+')',Rcoil='aux magnet 450',Lcoil='magnet drain 2')
 if case=='fast':p['S2']='ok 0 sl hi OC8\n.model OC8 SW(Ron=45 Roff=1G Vt=-.008 Vh=.0001)'
 run('tran 200u 8 0 200u',**p);t=vec('time');i=vec('lcoil#branch');assert t[-1]>7.999 and np.isfinite(i).all();edges=np.diff((i>.02).astype(int));on=t[1:][edges==1];off=t[1:][edges==-1];row=[case,len(on),on[0] if len(on) else '',on[-1] if len(on)>1 else '',len(off),off[0] if len(off) else '',max(i)*1000];print(row);rows.append(row)
with (out/'margin.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('scenario energize_count first_s reclose_s drop_count first_drop_s peak_mA'.split());w.writerows(rows)

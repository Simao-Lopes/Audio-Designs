from engine import *
import csv
out=root/'results';out.mkdir(exist_ok=True);rows=[]
for rail in [21.6,24,26.4]:
 for scale in [.7,1,1.3]:
  for dt in [0,40]:
   for fault in ['none','one_open','one_cold']:
    kw={'rise':dt,'Vpos':f'vp 0 {rail}','Vneg':f'vn 0 -{rail}','Q15':f'ul ma dl BC546BP area={1e-10 if fault=="one_open" else scale} dtemp={0 if fault=="one_cold" else dt*.75}','Q16':f'ul mb dl BC546BP area={2-scale} dtemp={dt*.75}','Q7':f'vp ul hl BC546BP dtemp={dt*.3}','Q8':f'vn dl ll BC556AP dtemp={dt*.3}'}
    v=dc(**kw);assert np.isfinite(v).all();rows.append([rail,scale,dt,fault,v[3],v[5],v[8]])
for k in ('none','one_open','one_cold'):print(k,max([x for x in rows if x[3]==k],key=lambda x:x[5]))
with (out/'spread.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('rail_V Q15_area rise_C case L_mV I28_mA I29_mA'.split());w.writerows(rows)

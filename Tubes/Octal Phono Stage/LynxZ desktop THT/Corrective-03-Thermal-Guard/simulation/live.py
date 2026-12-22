from engine import *
import csv
out=root/'results';out.mkdir(exist_ok=True);rows=[]
for case,drive in [('bass',20/9.758),('tone',1.83325),('dc_pos',0),('dc_neg',0)]:
 kw={'source':'combined.cir','Vin':f'src 0 sin(0 {drive} {20 if case=="bass" else 1000})','Vr':f'sr 0 sin(0 {drive} {20 if case=="bass" else 1000})'}
 if case.startswith('dc'):
  kw.update(Sleft='fault spkl travel 0 CONTACT',R40='fault sl 100k',Sright='orr spkr travel 0 CONTACT',**{'.options':'method=gear reltol=1e-4\nVfault fault 0 PWL(0 0 .01 0 .0101 '+('24' if case=='dc_pos' else '-24')+')'})
 run('tran 10u .3 0 10u' if case!='tone' else 'tran .5u 24m 0 .5u',**kw);t=vec('time');v=vec('spkl');assert np.all(np.diff(t)>0) and np.isfinite(v).all() and t[-1]>=(.02399 if case=='tone' else .29999);tr=vec('travel');events=t[tr<.4];row=[case,min(tr),max(abs(v)),(events[0]-.01)*1000 if len(events) else '',np.sum(np.diff(t)*(v[1:]**2+v[:-1]**2)/16)];print(row);rows.append(row)
with (out/'live.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('scenario min_travel peak_abs_speaker_V release_ms energy_8ohm_J'.split());w.writerows(rows)

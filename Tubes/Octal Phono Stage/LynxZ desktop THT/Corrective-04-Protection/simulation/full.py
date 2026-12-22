from engine import *
import csv
with (root/'results/full.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('case seconds EN_V VP_V OK_V K1_travel speaker_V'.split())
 for tag,p in [('trip',{}),('early',dict(Vtemp='hot 0 PWL(0 1 1 1 1.0001 0 1.5 0 1.5001 1)')),('no_start',dict(Vstart='key 0 0')),('rail_loss',dict(Eneg='vn 0 ctrl 0 0'))]:
  run('tran 200u 7 0 200u',source='interlocked.cir',**p);t=vec('time');assert t[-1]>6.999
  z=np.arange(0,7,.001);m=np.column_stack([z]+[np.interp(z,t,vec(n)) for n in ('enb','vp','ok','travel','spkl')]);assert np.isfinite(m).all();w.writerows([[tag,*row] for row in m.round(6)]);print(tag,m[:,1].max(),m[:,4].max(),abs(m[:,5]).max(),m[-1],flush=True)

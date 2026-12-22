from engine import *
import csv
out=root/'results';out.mkdir(exist_ok=True);rows=[]
for case in ['both','VP_loss','VN_loss','aux_loss','VP_late','VN_late','fast_pos','fast_neg','fast_both']:
 p=dict(source='combined.cir',Vin='src 0 0')
 for ref,node,v in [('Vpos','vp',24),('Vneg','vn',-24),('Vaux','aux',12)]:
  delay=.01 if (case,node) in [('VP_late','vp'),('VN_late','vn')] else 0
  suffix=f' 5 {v} 5.02 0' if (case in ['both','VP_late','VN_late'] and node!='aux') or case.lower()==node+'_loss' else ''
  if case=='fast_both' and node!='aux' or (case,node) in [('fast_pos','vp'),('fast_neg','vn')]:suffix=f' 5 {v} 5.0001 0'
  p[ref]=f'{node} 0 PWL(0 0 {delay+.0001} 0 {delay+.0201} {v}{suffix})'
 run('tran 100u 5.15 0 100u',**p);t=vec('time');assert t[-1]>5.149 and np.all(np.diff(t)>0);v=vec('spkl');raw=vec('ol');tr=vec('travel');assert np.isfinite(v).all();start=t[tr>.6][0];stop=t[(t>5)&(tr<.4)][0];row=[case,start,(stop-5)*1000,max(abs(raw[t<4.9])),max(abs(v[t<4.9])),max(abs(raw[t>=5])),max(abs(v[t>=5])),max(abs(vec('spkr')))];print(row[0],np.round(row[1:],5),flush=True);rows.append(row)
 if case=='both':
  idx=np.arange(0,len(t),5);np.savetxt(out/'sequence.csv',np.column_stack([t,raw,v,tr])[idx],delimiter=',',header='s,raw_V,speaker_V,travel',comments='',fmt='%.8g')
with (out/'system.csv').open('w',newline='') as stream:
 w=csv.writer(stream);w.writerow('case close_s open_ms raw_start_V speaker_start_V raw_stop_V speaker_stop_V right_abs_V'.split());w.writerows(rows)

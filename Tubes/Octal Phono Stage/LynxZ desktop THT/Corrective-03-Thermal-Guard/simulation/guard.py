from engine import *
import csv
out=root/'results';out.mkdir(exist_ok=True)
rows=[]
for case in ['cold','aux_first','rails_first','pos','neg','slow','music','plus_loss','minus_loss','aux_loss','restart','DC_at_boot']:
 p={'source':'guard.cir'}
 for ref,node,volts in [('Vaux','aux',12),('Vpos','vp',24),('Vneg','vn',-24)]:
  delay=.4 if (case=='aux_first' and ref!='Vaux' or case=='rails_first' and ref=='Vaux') else 0
  suffix=''
  if (case,ref) in [('plus_loss','Vpos'),('minus_loss','Vneg'),('aux_loss','Vaux'),('restart','Vpos')]:suffix=f' 4 {volts} 4.02 0'+(f' 4.5 0 4.52 {volts}' if case=='restart' else '')
  p[ref]=f'{node} 0 PWL(0 0 {delay+.0001} 0 {delay+.0201} {volts}{suffix})'
 if case in ['pos','slow']:p['Vl']='ol 0 PWL(0 0 4 0 4.0001 '+('24' if case=='pos' else '2')+')'
 if case=='neg':p['Vr']='orr 0 PWL(0 0 4 0 4.0001 -24)'
 if case=='music':p['Vl']='ol 0 SIN(0 20 20 4)';p['Vr']='orr 0 SIN(0 -20 20 4)'
 if case=='DC_at_boot':p['Vr']='orr 0 5'
 run('tran 200u 8 0 200u',**p);t=vec('time');assert t[-1]>7.999 and np.all(np.diff(t)>0);i=vec('lcoil#branch');assert np.isfinite(i).all();high=i>.025;on=t[1:][np.diff(high.astype(int))==1];off=t[1:][np.diff(high.astype(int))==-1];low=t[(t>4)&(i<.0033)]
 row=[case,len(on),on[0] if len(on) else '',on[-1] if len(on)>1 else '',len(off),(low[0]-4)*1000 if len(low) else '',max(i)*1000,max(vec('drain')),min(vec('sl')[t>3]),max(vec('sl')[t>3])];print(row[:6],round(row[7],2));rows.append(row)
 if case in ['cold','music','pos','restart']:
  sel=np.arange(0,len(t),20);np.savetxt(out/(case+'.csv'),np.column_stack([t,vec('sl'),vec('timecap'),vec('ok'),i])[sel],delimiter=',',header='s,sense_V,timer_V,ok_V,coil_A',comments='',fmt='%.8g')
with (out/'guard.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('scenario energize_count first_s reclose_s drop_count coil_below_3m3_ms_after_4s peak_mA max_drain_V min_SL_V max_SL_V'.split());w.writerows(rows)

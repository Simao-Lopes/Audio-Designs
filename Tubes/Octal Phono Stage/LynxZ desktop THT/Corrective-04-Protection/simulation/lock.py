from engine import *
import csv
rows=[]
for tag in ['overheat','fault','cold_open','no_start','held_start','aux_loss','normal','stuck_ok','early']:
 p={'source':'lock.cir'}
 if tag not in ['overheat','cold_open','held_start','early']:p['Vtemp']='hot 0 1'
 if tag=='cold_open':p['Vtemp']='hot 0 0'
 if tag=='no_start':p['Vstart']='key 0 0'
 if tag in ['held_start','early']:p['Vstart']='key 0 PWL(0 0 .01 0 .0101 1)'
 if tag=='aux_loss':p['Vaux']='aux 0 PWL(0 12 .5 12 .51 0 .7 0 .71 12)'
 if tag=='fault':p['Vok']='ok 0 PWL(0 7.7 .5 7.7 .5001 0 .7 0 .7001 7.7)'
 if tag=='stuck_ok':p['Vok']='ok 0 0'
 if tag=='held_start':p['Vtemp']='hot 0 PWL(0 1 6 1 6.0001 0 7 0 7.0001 1)'
 run('tran 200u 9 0 200u',**p);t=vec('time');v=vec('enb');assert t[-1]>8.999;on=v>2.5;up=t[1:][np.diff(on.astype(int))==1];down=t[1:][np.diff(on.astype(int))==-1];row=[tag,len(up),len(down),np.interp(.4,t,v),np.interp(.6,t,v),v[-1],float(down[0]) if len(down) else ''];print(row);rows.append(row)
with (root/'results/lock.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('case rises falls EN400ms_V EN600ms_V ENend_V fall_s'.split());w.writerows(rows)

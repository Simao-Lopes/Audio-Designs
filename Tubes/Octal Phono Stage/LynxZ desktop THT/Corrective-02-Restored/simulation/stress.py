from engine import *
import csv
rows=[]
for load in (8,4):
 for amp in (.408393,1.82639):
  run('tran .5u 12m 0 .5u',Vin=f'src 0 sin(0 {amp} 1k)',Vr=f'sr 0 sin(0 {amp} 1k)',Rload=f'ol 0 {load}',Rright=f'orr 0 {load}',**{'.op':'\n.save all '+ ' '.join(f'@q{n}[ic]' for n in (5,7,8,11,12))});time=vec('time');assert time[-1]>=.011999 and np.all(np.diff(time)>0);grid=np.linspace(.006,.012,32768,endpoint=False);v=lambda n:np.interp(grid,time,vec(n))
  for n,c,e in [(5,'dl','fn'),(7,'vp','hl'),(8,'vn','ll'),(11,'vp','el'),(12,'vn','ml')]:
   ic=v(f'@q{n}[ic]');vce=v(c)-v(e);assert np.isfinite(ic).all();rows.append([load,amp,'Q'+str(n),max(abs(ic)),max(abs(vce)),np.mean(ic*vce),np.mean(v('ol')**2)/load]);print(load,amp,n,*np.round(rows[-1][3:],4))
with (root/'results/stress.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('R_ohm source_Vpk ref peak_abs_Ic_A peak_abs_Vce_V avg_IcVce_W load_total_W'.split());w.writerows(rows)

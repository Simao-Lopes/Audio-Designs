from engine import *
import csv
with (root/'results/heat.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('rail_V input_pk_V output_L_W Q11_W Q12_W Q13_W Q14_W sink_C max_junction_C'.split())
 for rail in (21.6,24,26.4):
  for amp in (0,.41,.8,1,1.2,1.4,1.6,1.835):
   sig=f' 0 sin(0 {amp} 1000)';run('tran 1u 20m 0 1u',Vin='src'+sig,Vr='sr'+sig,Vpos=f'vp 0 {rail}',Vneg=f'vn 0 -{rail}',**{'.op':'\n.save all @q11[ic] @q12[ic] @q13[ic] @q14[ic]'})
   t=vec('time');assert t[-1]>=.019999;g=np.arange(14000,20000)/1e6;v=lambda n:np.interp(g,t,vec(n));p=[np.mean(v(f'@q{i}[ic]')*(v(c)-v(e))) for i,c,e in [(11,'vp','el'),(12,'vn','ml'),(13,'vn','mr'),(14,'vp','er')]];assert np.isfinite(p).all();sink=40+.5*sum(p);w.writerow([rail,amp,np.mean(v('spkl')**2)/8,*p,sink,sink+1.5*max(p)])

from engine import *
import csv
rows=[]
for temp in [0,27,65]:
 for rail in [21.6,24,26.4]:
  for case,sig in [('AC','sin(0 1.84 1k)'),('plus','PWL(0 0 1m 0 1.01m 2)'),('minus','PWL(0 0 1m 0 1.01m -2)'),('live','sin(0 1.84 1k)')]:
   fault='\nSfault spkl 0 cmd 0 FLT\nVctl cmd 0 PWL(0 0 1.25m 0 1.251m 1)\n.model FLT SW(Ron=.01 Roff=1G Vt=.5)' if case=='live' else ''
   print(temp,rail,case,flush=True)
   run('tran .25u 4m 0 .25u',Vin='src 0 '+sig,Rload='spkl 0 '+('8' if fault else '.01'),Vpos=f'vp 0 {rail}',Vneg=f'vn 0 -{rail}',**{'Vfb':'sense 0 0','C12':'kl ol 10u','R17':'gl ol 10k','.options':'method=gear reltol=0.0003 cshunt=0.2p' , '.temp':temp,'.op':fault+'\n.save all '+ ' '.join(f'@q{n}[ic]' for n in (5,7,8,11,12,20,21))})
   t=vec('time');assert t[-1]>=.003999;ix=t>=(.001251 if fault else .00101);row=[case,temp,rail];
   for n,c,e in [(11,'vp','el'),(12,'vn','ml'),(5,'dl','ef0'),(7,'hc2','hl'),(8,'hc3','ll'),(20,'k0','ol'),(21,'k1','ol')]:
    i=vec(f'@q{n}[ic]')[ix];v=(vec(c)-vec(e))[ix];w=i*v;assert np.isfinite(w).all();row.extend([max(abs(i)),max(abs(v)),max(w),np.trapezoid(w,t[ix])/(t[ix][-1]-t[ix][0])])
   rows.append(row)
with (root/'results/fault.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['case','C','rail_V']+[f'Q{n}_{kind}' for n in [11,12,5,7,8,20,21] for kind in ['peak_A','peak_V','peak_W','mean_W']]);w.writerows(rows)
for case in ['AC','plus','minus','live']:
 print(case,np.round(np.max([i[3:] for i in rows if i[0]==case],axis=0),3))

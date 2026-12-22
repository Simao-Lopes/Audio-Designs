from engine import *
import csv
out=root/'results';out.mkdir(exist_ok=True)
lines={l.split()[0]:l.split(' ',1)[1] for l in (root/'r02.cir').read_text().splitlines() if l.strip() and ' ' in l}
def thermal(mode,rise,track,driver=0):
 k={'rise':rise,'source':'r02.cir'};k.update({q:lines[q]+f' dtemp={driver}' for q in ['Q7','Q8','Q9','Q10']})
 if mode=='multiplier':
  for n,b,top,bot in [(15,'a','ul','dl'),(16,'e','ur','dr')]:
   k['R'+str(n+7)]=f'{top} {b} 820\nR{n+19} {b} {bot} 330\nQ{n} {top} {b} {bot} BC546BP dtemp={rise*track}'
  for n in range(2,8):k[f'D{n}']=lines[f'D{n}']+' area=1e-10'
 else:
  for n in range(2,8):
   dt=rise*track if mode=='three' or n in (2,4,5,7) else driver
   k[f'D{n}']=lines[f'D{n}']+f' dtemp={dt}'
 return k
if __name__=='__main__':
 rows=[]
 for mode in ('two','three','multiplier'):
  for delta in [0,20,40,60]:
   for tracking in [0,.5,.75,1]:
    for driver in [0,delta*.3]:
     x=dc(**thermal(mode,delta,tracking,driver));rows.append([mode,delta,tracking,driver,*x]);
     if delta==40:print(mode,tracking,driver,round(x[5],2))
 with (out/'thermal.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow('case rise_C tracking driver_rise_C FP FN Z L_mV R_mV I28_mA P24_W P25_W I29_mA I31_mA I30_mA'.split());w.writerows(rows)

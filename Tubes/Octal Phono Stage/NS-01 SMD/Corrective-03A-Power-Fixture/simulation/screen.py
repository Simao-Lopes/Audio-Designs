"""NS03 fixture: explicit stress assumptions, not a component macromodel."""
from pathlib import Path
import math,csv,itertools
D=Path(__file__).parent
rows=[]
for vin,load,sign,corner in itertools.product((4.5,4.75,5,5.25,5.5),(390,120,68),('P','N'),('low','typ','high')):
    # Aimtec p6 Others: lower, typical and upper slopes vs fractional load.
    iq,required=(8,7) if sign=='P' else (3,8)
    i=5000/load+iq
    x=(i/111-.1)/.9
    deviation={'low':-.075*x,'typ':.05-.075*x,'high':.10-.075*x}[corner]
    raw=9*(1+deviation+1.2*(vin/5-1))
    loss=(raw-5)*5000/load+raw*iq
    rows.append([vin,load,sign,corner,i,raw,raw-required,loss,raw>=required and 11<=i<=111])
with (D/'corners.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow('Vin ohm side envelope mA_raw Vraw_abs margin_V loss_mW_if_regulated screened'.split());w.writerows(rows)
for v in (4.5,4.75,5,5.25,5.5):
    print(v,[(r,round(min(a[6] for a in rows if a[0]==v and a[1]==r and a[2]=='N'),3)) for r in [390,120,68]])
# First-order reservoir response to a hypothetical load-current step.
# Nominal-load slope 7.5% over 90% of 111 mA; no switching dynamics.
R=.075*9/(.9*.111)
traces=[]
for side,c,iq in [('P',4.7e-6,.008),('N',33e-6,.003)]:
    for scale in [.8,1,1.2]:
        start=5/390+iq;end=5/68+iq;v=9*1.05-R*(start-.0111)
        for k in range(1001):
            target=9*1.05-R*((start if k<50 or k>=750 else end)-.0111)
            v=target+(v-target)*math.exp(-2e-6/(R*c*scale))
            if k%5==0:traces.append([side,scale,2*k,v])
with (D/'reservoir.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['side','cap_factor','us','Vraw_abs_proxy']);w.writerows(traces)
for r in [390,120,68]:print('R, maximum dissipation each at 5.25 V and -1%, minimum load at 4.75 V and +1%',r,5.25**2/(.99*r),4750/(1.01*r))
for rms in [1,2]:
    peak=2*math.sqrt(2)*rms/32*1000
    print('stereo 32 ohm',rms,'avg and positive peak (mA)',12.53+8+peak/math.pi,12.53+8+peak)
print('test point minimum raw margin at 5 V',min(a[6] for a in rows if a[0]==5),'largest loss at 5 V',max(a[7] for a in rows if a[0]==5))
assert all(a[-1] for a in rows if a[0]==5) and any(not a[-1] for a in rows if a[0]==4.5)

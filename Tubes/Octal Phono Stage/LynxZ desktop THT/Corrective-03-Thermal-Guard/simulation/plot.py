import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import csv,numpy as np
from pathlib import Path
out=Path(__file__).parent/'results'
fig,axs=plt.subplots(2,2,figsize=(11,6.7),layout='constrained');fig.suptitle('LYNXZ    /    03      Thermal tracking and speaker disconnect   •   simulation',weight='bold',fontsize=15)
a,b,c,h=axs.flat
with (out/'bias.csv').open() as f:rows=list(csv.reader(f))[1:]
for frac,color in [(0,'#bc4a23'),(.5,'#67737e'),(.75,'#008477'),(1,'#33569a')]:
 data=sorted(set((float(i[1]),float(i[9])) for i in rows if i[0]=='normal' and float(i[2])==frac and float(i[3])==float(i[1])*.3));a.plot(*zip(*data),'-o',label=f'{frac:.0%}',color=color)
a.set(title='R28 idle current (mA) • sensor tracking',xlabel='Output rise (°C); drivers follow 30%');a.legend(ncol=2)
s,raw,sp,tr=np.loadtxt(out/'sequence.csv',delimiter=',',skiprows=1).T
b.plot(s,raw,label='Before contact',color='#bc4a23');b.plot(s,sp,label='8 Ω load',color='#008477');b.axvline(3.8053,color='gray',ls=':');b.set(title='Turn-on voltage (V)',xlim=(0,4.5),xlabel='Seconds');b.legend()
c.plot(s,sp*1000,color='#008477');c.set(title='Speaker voltage around closure (mV)',xlim=(3.72,4),xlabel='Seconds')
for name,color in [('music','#008477'),('pos','#bc4a23')]:
 t,sense,delay,ok,i=np.loadtxt(out/(name+'.csv'),delimiter=',',skiprows=1).T;h.plot((t-4)*1000,i*1000,label='20 Hz burst' if name=='music' else '+24 V DC fault',color=color)
h.set(title='Relay coil current (mA) • not contact position',xlabel='Milliseconds after stimulus',xlim=(-10,100));h.legend()
for ax in axs.flat:ax.grid(alpha=.2)
fig.savefig(out/'study.png',dpi=150)

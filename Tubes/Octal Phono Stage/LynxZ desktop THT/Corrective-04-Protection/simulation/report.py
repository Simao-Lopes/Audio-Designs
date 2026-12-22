import csv
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).parent
p=root/'results'
def rows(n):
 with (p/(n+'.csv')).open() as f:return list(csv.DictReader(f))
def vals(a,k):return [float(i[k]) for i in a]
fig,axs=plt.subplots(2,2,figsize=(11,6.6),layout='constrained');fig.suptitle('LYNXZ    /    R04      •      Simulation review     |     8 Ω stereo     |     HOLD',fontsize=16,color='#153653')
a,b,c,d=axs.flat
colors=['#157876','#284a82','#d7572b']
for ax in axs.flat:
 ax.grid(axis='y',color='#dbe4ea');ax.set_axisbelow(True);ax.spines[['top','right']].set_visible(False)
for i,t in enumerate(['nominal','warm']):
 data=[x for x in rows('thd') if x['case']==t and x['step_us']!='0.25'];a.bar([j+i*.36 for j in range(4)],vals(data,'left_pct'),.35,color=colors[i],label=t)
a.set_xticks([.18,1.18,2.18,3.18],['1 W / 1k','20 W / 1k','20 W / 10k','1 W / 10k']);a.legend();a.set_title('Harmonics 2–10  /  % of fundamental')
fault=rows('fault');peak=[max(vals(fault,q+'_peak_A'))*1000 for q in ['Q5','Q7','Q8','Q20','Q21']];assert max(peak)<100
b.bar(['Q5','Q7','Q8','Q20','Q21'],peak,color=colors[0]);b.axhline(100,ls='--',color=colors[2]);b.set_title('Short tests  /  peak collector current (mA)')
for i,rail in enumerate([21.6,24,26.4]):
 data=[x for x in rows('heat') if float(x['rail_V'])==rail];c.plot(vals(data,'output_L_W'),vals(data,'sink_C'),'o-',label=f'±{rail} V',color=colors[i]);print(rail,max(vals(data,'sink_C')),max(vals(data,'max_junction_C')))
c.set_title('Calculated sink °C  /  watts per channel');c.legend(ncol=3,fontsize=8)
tr=[x for x in rows('full') if x['case']=='trip'];assert max(vals(tr,'K1_travel'))>.6 and float(tr[-1]['EN_V'])<.01
for i,k in enumerate(['EN_V','K1_travel']):d.plot(vals(tr,'seconds'),vals(tr,k),label=['Enable (V)','K1 proxy (0–1)'][i],color=colors[i]);
d.axvspan(5,6,color=colors[2],alpha=.2,label='Thermal open');d.legend(loc='center left',fontsize=8);d.set_title('Shutdown and recovery  /  seconds');fig.savefig(p/'review.png',dpi=150)

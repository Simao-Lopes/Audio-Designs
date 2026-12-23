"""Compare a fresh KiCad XML with the reviewed circuit and the audio test deck. Python 3."""
from pathlib import Path
import sys,xml.etree.ElementTree as ET,collections,csv,math,itertools
p=Path(__file__).resolve().parent
xml=ET.parse(sys.argv[1] if len(sys.argv)>1 else p/'checks/net.xml');pins=collections.defaultdict(set)
for n in xml.findall('./nets/net'):
 for x in n:pins[x.get('ref'),x.get('pin')].add(n.get('name').lstrip('/'))
values={x.get('ref'):x.findtext('value') for x in xml.findall('./components/comp')};assert all(len(s)==1 for s in pins.values())
refs={};nets={}
for row in csv.DictReader((p/'circuit.csv').open()):
 ref=row['Ref'];refs[ref]=row['Value'];nets[ref]={}
 for field in row['Pin:net'].split():
  k,v=field.split(':');nets[ref][k]=v
  if v!='-':assert pins[ref,k]=={v},(ref,k,v,pins[ref,k])
  else:assert all(w.startswith('unconnected-') for w in pins.get((ref,k),set()))
assert values==refs
print(len(values),'symbols,',len(pins),'unique XML pins')
sp={a.split()[0].lower():a.split()[1:] for a in (p/'simulation/audio.cir').read_text().splitlines() if a.strip()}
def ck(ref,sn,a,b):
 v=values[ref].replace('2R2','2.2').replace('4R7','4.7');assert sp[sn.lower()]==[a,b,v],(ref,v,sp[sn.lower()]);assert nets[ref]=={'1':nodes[a],'2':nodes[b]},ref
nodes=dict(raw='RAW',av='AV',g='GND',mid='MID',hot='HEAT')
for ref,x,y in [('R11','raw','av'),('C10','av','g'),('R7','av','mid'),('R8','mid','g'),('C9','mid','g')]:ck(ref,ref,x,y)
for j,i in enumerate('lr'):
 c=i.upper();nodes.update({'tip'+i:c+'IN','w'+i:c+'TOP','grid'+i:c+'GRID','k'+i:c+'F','b'+i:c+'B','p'+i:c+'PL','sig'+i:c+'SIG',i:c+'SUM',i+'o':c+'AC'})
 assert nets['U'+str(1+j)]==dict(zip('12345',[c+'PL',c+'PL',c+'F',c+'GRID','HEAT']))
 assert [nets['RV1'][str(a+3*j)] for a in [1,2,3]]==[c+'TOP',c+'W','GND']
 assert [nets['K1'][str(10+10*j+t)] for t in (1,2,4)]==[c+'AC',c+'D',c+'HP']
 assert sp['rcontact'+i]==[i+'o','hp'+i,'0.1']
 assert nets['R'+str(74+2*j)]=={'1':c+'AC','2':c+'SNS'}
 assert nets['J1']['TR'[j]]==c+'IN' and nets['J2']['TR'[j]]==c+'HP'
 assert values['RV1']=='10k dual log' and sp['rv'+i]==['w'+i,'g','10k']
 for ref,k,x,y in [(f'C{3+3*j}','cin','tip'+i,'w'+i),(f'R{32+j}','rk','k'+i,'g'),(f'R{4+10*j}','rf','raw','b'+i),(f'C{5+10*j}','cf','b'+i,'g'),(f'R{2+j}','ra','b'+i,'p'+i),(f'C{8-j}','cc','p'+i,'sig'+i),(f'R{5+j}','rb','sig'+i,'mid'),(f'C{31+j}','cb','av','g'),(f'C{12-j}','c',i,i+'o'),(f'R{34+j}','rbleed',i+'o','g')]:ck(ref,k+i,x,y)
 ck(f'R{36+j}','rneg'+i,i+'o','grid'+i);ck(f'C{34+j}','csh'+i,'p'+i,'g')
 nodes['w'+i]=c+'W';ck(f'R{30+j}','rg'+i,'w'+i,'grid'+i)
 for h,t in enumerate('ab'):
  z=i+t;nodes.update({z:c+('A' if not h else 'B2'),'fb'+z:c+'F'+t.upper(),'fl'+z:c+'K'+t.upper()});num=40+4*j+2*h
  assert [nodes[k] for k in sp['x'+z][:-1]]==[nets[['U3','U5'][j]][k] for k in ['32841','56847'][h]]
  ck('R'+str(num),'rfb'+z,z,'fb'+z);ck('R'+str(num+1),'rlow'+z,'fb'+z,'fl'+z);ck('C'+str(40+2*j+h),'clow'+z,'fl'+z,'g');ck('C'+str(50+2*j+h),'cfb'+z,z,'fb'+z);ck('R'+str(15+2*j+h),'r'+z,z,i)
print('PASS: full-volume and energized K1 reductions, parallel drivers, tubes and passives')
assert [nets['U7'][str(i)] for i in range(1,18)]=='TS BAT BAT GND GND SYS - GND CHG SYS SYS LIM VBUS TMR - SET GND'.split()
assert [nets['U4'][str(i)] for i in range(1,9)]=='COMP FB VIN GND LX VIN VIN SS'.split()
assert [nets['U6'][str(i)] for i in range(1,6)]=='VIN GND VIN - HEAT'.split()
assert nets['U10']==dict(zip(map(str,range(1,15)),'PERMIT PERMIT VIN LSNS HIGH LOW LSNS RSNS HIGH LOW RSNS GND PERMIT PERMIT'.split()))
assert nets['K1']['A1']=='RAW' and nets['K1']['A2']=='COIL'
for mode,x in [('min',1.23*(1+158*.99/(18.2*1.01))),('typ',1.238*(1+158/18.2)),('max',1.246*(1+158*1.01/(18.2*.99)))]:print('Divider V',mode,x)
print('ISET A',797/2020,890/2000,975/1980,'nominal timer hours',10*48*68/3600)
print('MUTE precharge ideal time constant s',.0015/(1/220+1/10000),'MID tau s',5000*.00022)
rows=[]
for v,amps in itertools.product((3.0,3.2,3.7,4.2,4.4),(.017,.045,.11,.15)):
 eff=.75;out=12.35;duty=1-v*eff/out;di=v*duty/(.9e6*3.3e-6*.8);ip=amps/(1-duty)+di/2
 rows.append([v,amps,duty,ip,amps/(1-duty)+.022,(v-1.8)*.022]);assert ip<2
with (p/'simulation/power.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('VIN_V output_A duty_estimate switch_peak_A system_avg_A heater_LDO_W'.split());w.writerows(rows)
print('largest estimated peak A',max(x[3] for x in rows))
for rh in [0,25,100,125,150,180]:print('filament R,V,mA,tail W',rh,1.8*rh/(rh+56),1800/(rh+56),56*(1.8/(rh+56))**2)

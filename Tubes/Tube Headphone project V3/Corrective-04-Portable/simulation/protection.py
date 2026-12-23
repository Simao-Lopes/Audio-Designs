"""Behavioral time-domain screening, not vendor models. Run with Python 3."""
from pathlib import Path
import math,csv,itertools
p=Path(__file__).parent
v={r['Ref']:r['Value'] for r in csv.DictReader((p.parent/'circuit.csv').open())}
def val(ref):
 s=v[ref];return float(s.replace('k','.'))*1000 if 'k' in s else float(s.rstrip('Mnu'))*{'M':1e6,'n':1e-9,'u':1e-6}.get(s[-1],1)
uv,hv=[.405*(1+val(a)/val(b)) for a,b in [('R60','R61'),('R63','R64')]]
td=val('C62')*1e9/175+.0005;tc=val('C64')*val('R74')/2;ratio=val('R71')/(val('R70')+val('R71')+val('R72'));print(uv,hv,td,tc,ratio)
assert val('R74')==val('R73')==val('R75')==val('R76') and val('C64')==val('C65') and val('R70')==val('R72')
# The divider half-window is half the voltage across R71; the signal is also divided by two.
assert math.isclose(ratio, 2*((val('R71')+val('R72'))/(val('R70')+val('R71')+val('R72'))-.5))
with (p/'bass.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('R71_ohm vin cap_factor nominal_trip_V filtered_peak_V worst_margin_V'.split())
 for rr,vs,cf in itertools.product([6800,val('R71')],[uv,3.3,3.7,4.4],[.8,1,1.2]):
  # Low and high threshold extremes, independent 0.1% resistors, 5 mV comparator design allowance.
  th=(rr*.999+100000*.999)/(rr*.999+200000);k=.5005
  lim=(vs*(th-k)-.005)/(1-k);peak=math.sqrt(2)/math.hypot(1,2*math.pi*20*tc*cf*.999)
  w.writerow([rr,vs,cf,vs*rr/(200000+rr),peak,lim-peak]);
  if rr==val('R71'):assert lim>peak
rows=[]
for vin in [3.3,3.7,4.4]:
 for fault in [-6,-1,-.5,-.25,.25,.5,1,6]:
  lim=ratio*vin;t=-tc*math.log(1-lim/abs(fault)) if abs(fault)>lim else None
  for mech in [.003,.006]:
   off=t+mech if t else None;rows.append((vin,lim,fault,mech,off,1000*fault**2*off/32 if off else None))
with (p/'fault.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('VIN threshold_abs_V sustained_step_V release_assumed_s disconnect_s load_mJ_32R'.split());w.writerows(rows)
# Run one pole: charging through the NC contact; ideal exponential driver midpoint.
# Use a step on removal to bound the failure when driver collapses before contacts separate.
rows=[]
for factor,ct,release in itertools.product([.8,1,1.2],[.6,1,1.4],[.003,.006]):
 dt=.0001;vin=3.7;raw=12;cap=factor*val('C12');mid=factor*val('C9')*val('R7')/2;delay=td*ct
 filt=vc=hold=0.;on=None;maxjack=0.;fail=0.;drop=None
 for i in range(200000):
  t=i*dt;missing=on is not None and t-on>=.5;source=0 if missing else 6*(1-math.exp(-t/mid));supply=0 if missing else vin
  if missing and drop is None:drop=t
  connected=on is not None and (not missing or t-drop<release)
  r=1/(1/(32.1 if connected else val('R38'))+1/val('R34'));ac=(source-vc)*r/(r+1.1);vc+=dt*ac/r/cap
  filt+=(ac+supply-filt)*dt/tc
  ok=(supply>uv and raw>hv and abs(filt-supply)<ratio*supply and t>.02);hold=hold+dt if ok else 0
  if on is None and hold>=delay:on=t
  if connected and not missing:maxjack=max(maxjack,abs(ac)*32/32.1)
  if connected and missing:fail+=dt*(ac*32/32.1)**2/32
  if missing and not connected:break
 assert on is not None;rows.append((factor,ct,release,on,maxjack,1000*fail))
with (p/'startup.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('capacitor_factor delay_factor release_assumed_s make_s startup_peak_V abrupt_collapse_mJ_32R'.split());w.writerows(rows)
print('make s, startup peak V, abrupt collapse mJ',[(min(x[j] for x in rows),max(x[j] for x in rows)) for j in (3,4,5)])
for load in [.01618,.04488]:
 inp=12*load/.8+3.7*.023;print('illustrative hours',3.7*2.25*.8/inp)
print('20Hz sensed input equivalent V peak',math.sqrt(2)/math.hypot(1,2*math.pi*20*tc))

from engine import *
def tone(power,step=.5,hz=1000,**kw):
 run('ac lin 1 %g %g'%(hz,hz),**kw);amp=np.sqrt(16*power)/abs(vec('spkl')[0]);dt=step*1e-6;stop=24/hz
 for trial in range(2):
  run(f'tran {dt} {stop} 0 {dt}',Vin=f'src 0 sin(0 {amp} {hz})',Vr=f'sr 0 sin(0 {amp} {hz})',**kw);time=vec('time');assert np.all(np.diff(time)>0) and time[-1]>=stop*.999999
  grid=np.linspace(18/hz,stop,32768,endpoint=False);sample=lambda n:np.interp(grid,time,vec(n));result=[]
  for n in ('spkl','spkr'):
   y=sample(n);win=np.hanning(len(y)+1)[:-1];spec=abs(np.fft.rfft(y*win))*2/win.sum();v=spec[6];result.extend([v*v/16,np.linalg.norm(spec[12:61:6])/v*100]);assert np.isfinite(spec).all()
  pin=np.mean(-24*(sample('vpos#branch')-sample('vneg#branch')));peak=max(abs(sample('el')-sample('ol')))/.47
  if abs(result[0]/power-1)<.001:break
  if trial==0:amp*=np.sqrt(power/result[0])
 return [hz,power,step,amp,*result,pin,peak]
if __name__=='__main__':
 print(dc());print(tone(1));print(tone(20));run('noise v(spkl) vin dec 100 20 20k');print(vec('onoise_total'))

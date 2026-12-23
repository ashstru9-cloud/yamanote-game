from hroute import *
import subprocess;from concurrent.futures import ThreadPoolExecutor;from PIL import Image
z=17;N=2**z;S=set();L=np.r_[0,np.cumsum(np.hypot(*np.diff(B,axis=0).T))]
tl=lambda lo,la:(int((lo+180)/360*N),int((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*N))
for q in np.arange(0,L[-1]+60,30.):
  x,y=np.interp(q,L,B[:,0]),np.interp(q,L,B[:,1])
  for dx in(-210,0,210):
    for dy in(-210,0,210):S.add(tl(lon0+(x+dx)/KX,lat0+(y+dy)/KY))
def g(t):
  f=f'ph/{t[0]}_{t[1]}.jpg'
  return subprocess.run(['curl','-s','-o',f,'-w','%{http_code}',f'https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{t[0]}/{t[1]}.jpg'],capture_output=True,text=True).stdout
with ThreadPoolExecutor(6) as ex:r=list(ex.map(g,S))
from collections import Counter;print(len(S),Counter(r))
xs=[t[0] for t in S];ys=[t[1] for t in S];x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
im=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256,3),np.uint8)
for t in S:im[(t[1]-y0)*256:(t[1]-y0+1)*256,(t[0]-x0)*256:(t[0]-x0+1)*256]=np.array(Image.open(f'ph/{t[0]}_{t[1]}.jpg').convert('RGB'))
np.save('photo.npy',im);json.dump([x0,y0,z],open('photo.json','w'));print(im.shape)
from PIL import ImageDraw
v=Image.fromarray(im);D=ImageDraw.Draw(v)
def pp(P):
  P=np.atleast_2d(P);lo=lon0+P[:,0]/KX;la=lat0+P[:,1]/KY
  return np.c_[((lo+180)/360*N-x0)*256,((1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*N-y0)*256]
D.line([tuple(p) for p in pp(B)],fill=(255,60,0),width=3)
for q in range(0,int(L[-1]),500):
  p=pp([[np.interp(q,L,B[:,0]),np.interp(q,L,B[:,1])]])[0];D.ellipse([p[0]-8,p[1]-8,p[0]+8,p[1]+8],fill=(255,255,0));D.text((p[0]+12,p[1]-20),str(q),fill=(255,255,0),font_size=40)
v.resize((v.width*2//5,v.height*2//5)).save('ph_small.jpg')

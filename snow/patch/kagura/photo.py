import math,subprocess,numpy as np,json
from concurrent.futures import ThreadPoolExecutor
from route import *
from PIL import Image
z=17;N=2**z
P=np.array(geo(504305352)+geo(504305358)+geo(504305349)+geo(504305359)+geo(92592834))
lon=lon0+P[:,0]/KX;lat=lat0+P[:,1]/KY
S=set()
for i in (504305352,504305358,504305349,504305359,92592834):
  Q=np.array(geo(i));L=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];a=np.arange(0,L[-1],30.)
  for x,y in zip(np.interp(a,L,Q[:,0]),np.interp(a,L,Q[:,1])):
    for dx in(-170,0,170):
      for dy in(-170,0,170):
        lo=lon0+(x+dx)/KX;la=lat0+(y+dy)/KY
        S.add((int((lo+180)/360*N),int((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*N)))
print(len(S))
def g(t):
  f=f'ph/{t[0]}_{t[1]}.jpg'
  return subprocess.run(['curl','-s','-o',f,'-w','%{http_code}',f'https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{t[0]}/{t[1]}.jpg'],capture_output=True,text=True).stdout
with ThreadPoolExecutor(6) as ex: r=list(ex.map(g,S))
from collections import Counter;print(Counter(r))
xs=[t[0] for t in S];ys=[t[1] for t in S];x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
im=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256,3),np.uint8)
for t in S:
  try: im[(t[1]-y0)*256:(t[1]-y0+1)*256,(t[0]-x0)*256:(t[0]-x0+1)*256]=np.array(Image.open(f'ph/{t[0]}_{t[1]}.jpg').convert('RGB'))
  except Exception as e: print(t,e)
np.save('photo.npy',im);json.dump([x0,y0,z],open('photo.json','w'));Image.fromarray(im).resize((im.shape[1]//4,im.shape[0]//4)).save('photo_small.jpg');print(im.shape)

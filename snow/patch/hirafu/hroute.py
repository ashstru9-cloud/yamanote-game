import sys,os,json,math,numpy as np
_c=os.getcwd();os.chdir('/tmp/kdata/nis');sys.path.insert(0,'/tmp/kdata/nis')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
  import rt3;from rt3 import get,Pn,HR,H as H14,x0 as DX0,y0 as DY0,Y as YO,Yh,d as osm
os.chdir(_c)
from scipy.ndimage import gaussian_filter1d,gaussian_filter
lat0,lon0=42.862,140.685;KX=111320*math.cos(math.radians(lat0));KY=111080;nd=2**14
E=lambda la,lo:((lo-lon0)*KX,(la-lat0)*KY)
def hb(e,nn):
  e=np.asarray(e,float);nn=np.asarray(nn,float);lon=lon0+e/KX;lat=lat0+nn/KY
  c=((lon+180)/360*nd-DX0)*256-.5;r=((1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*nd-DY0)*256-.5
  r0=np.floor(r).astype(int);c0=np.floor(c).astype(int);fr=r-r0;fc=c-c0
  return H14[r0,c0]*(1-fr)*(1-fc)+H14[r0+1,c0]*fr*(1-fc)+H14[r0,c0+1]*(1-fr)*fc+H14[r0+1,c0+1]*fr*fc
P,M,T=get('B');B=np.array([E(*Pn[k]) for k in P])
seq=[]
for i,nm in enumerate(M):
  L=np.hypot(*(B[i+1]-B[i]))
  if seq and seq[-1][0]==nm:seq[-1][2]+=L
  else:seq.append([nm,i,L])
if __name__=='__main__':
  print(T,[(a,i,round(L)) for a,i,L in seq]);print(len(B),B[0],B[-1])
  L=np.r_[0,np.cumsum(np.hypot(*np.diff(B,axis=0).T))];a=np.arange(0,L[-1],50);x=np.interp(a,L,B[:,0]);y=np.interp(a,L,B[:,1]);h=gaussian_filter1d(hb(x,y),1);print(np.round(h[::2]).astype(int).tolist())
  print('heading',np.round(np.degrees(np.unwrap(np.arctan2(np.gradient(x),np.gradient(y))))[::2]).astype(int).tolist())

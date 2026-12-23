import json,math,numpy as np
from scipy.ndimage import gaussian_filter1d
d=json.load(open('/home/claude/yamanote-game/snow/data/kagura_osm.json'))
W={e['id']:e for e in d['elements'] if e['type']=='way'}
H=np.load('w/big.npy');X0,Y0=json.load(open('w/o.json'));n=2**15
from scipy.ndimage import distance_transform_edt
m=np.isnan(H)
if m.any(): i=distance_transform_edt(m,return_distances=False,return_indices=True);H=H[tuple(i)]
lat0,lon0=36.87,138.73;KX=111320*math.cos(math.radians(lat0));KY=110940
E=lambda lat,lon:((lon-lon0)*KX,(lat-lat0)*KY)
def hb(e,nn):
  e=np.asarray(e,float);nn=np.asarray(nn,float)
  lon=lon0+e/KX;lat=lat0+nn/KY;c=((lon+180)/360*n-X0)*256-.5;r=((1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*n-Y0)*256-.5
  r0=np.floor(r).astype(int);c0=np.floor(c).astype(int);fr=r-r0;fc=c-c0
  return H[r0,c0]*(1-fr)*(1-fc)+H[r0+1,c0]*fr*(1-fc)+H[r0,c0+1]*(1-fr)*fc+H[r0+1,c0+1]*fr*fc
def geo(i): return [(E(p['lat'],p['lon'])) for p in W[i]['geometry']]
def nodes(i): return W[i]['nodes']
if __name__=='__main__':
  nb=nodes(504305352);print('I1 end node on:',[ (i,W[i]['tags'].get('name')) for i in W if nb[-1] in W[i]['nodes']])
  print('F1 nodes',[ (nn,[W[i]['tags'].get('name') or i for i in W if nn in W[i]['nodes'] and i!=504305358]) for nn in nodes(504305358)])
  for i in (504305352,504305358,504305349):
    P=np.array(geo(i));L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];a=np.arange(0,L[-1],2.);x=np.interp(a,L,P[:,0]);y=np.interp(a,L,P[:,1])
    h=hb(x,y);hs=gaussian_filter1d(h,8,mode='nearest');g=-np.gradient(hs,2)
    print(W[i]['tags']['name'],round(L[-1]),'uphill share',(g<0).mean().round(3),'<3%',(g<.03).mean().round(3),'max deg',np.degrees(np.arctan(g.max())).round(1))
    print(' h/100m',np.round(hs[::50]).astype(int).tolist())

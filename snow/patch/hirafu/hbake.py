from hroute import *
from hmask import pp,im as PH
from scipy.ndimage import median_filter
import base64,sys
val=PH.sum(2)>0
F=np.load('forest.npy').astype(np.float32);F=np.where(val,F,1.);Fs=gaussian_filter(F,3)
src=open('/tmp/kdata/bake.py').read();src=src[src.index('def samp('):src.index('F1=geo(')];exec(src)
inv_px=lambda x,y:E(*[ (lambda X,Y:(math.degrees(math.atan(math.sinh(math.pi*(1-2*Y/N17)))),X/N17*360-180))(x/256+PX0,y/256+PY0) ][0])
PX0,PY0,_z=json.load(open('photo.json'));N17=2**17
b2=lambda x,y:inv_px(x*2052/1539+2300,y*1910/1432+650)
Ld=np.r_[0,np.cumsum(np.hypot(*np.diff(B,axis=0).T))]
cut=lambda a,b:[tuple(np.array([np.interp(a,Ld,B[:,0]),np.interp(a,Ld,B[:,1])]))]+[tuple(p) for p,l in zip(B,Ld) if a<l<b]+[tuple(np.array([np.interp(b,Ld,B[:,0]),np.interp(b,Ld,B[:,1])]))]
fam=[E(*Pn[k]) for k in P[79:]]
i85=[i for i,(a,i_,l) in enumerate(seq)][-1]
s_=[Ld[i_] for a,i_,l in seq]
parts=[(cut(s_[0],s_[1]),18,48),                 # Dynamic
 (cut(s_[1],s_[2])[1:],16,42),                   # Jumbo
 (cut(s_[2],s_[3])[1:],12,26),                   # the way past King Bell to Green
 (cut(s_[3],2935)[1:],11,34),                    # Green
 ([b2(765,705),b2(800,770),b2(862,832),b2(925,876)],18,46),   # the open slope, the hairpin of せんの木 cut straight
 ([p for p,l in zip(map(tuple,B),Ld) if l>s_[-1]+15][:],13,22)]    # Family
HI=bake('hirafu',parts,0)
W={e['id']:e for e in osm['elements'] if e['type']=='way'}
def geo(i):return [E(p['lat'],p['lon']) for p in W[i]['geometry']]
wid=lambda sfx:[i for i in W if str(i).endswith(sfx) and 'aerialway' in W[i]['tags']][0]
# where Yotei stands, seen from each place on the way: turn from the axis (+ right), distance
yo=E(*YO);ax_=None
if __name__=='__main__':
  R=HI;print('L',R['L'],'marks',np.round(R['marks']),'top',R['top'])
  print('hw',np.round(R['hw'][20::12]).tolist());print('cx',np.round(R['cx'][20::12]).tolist());print('deg',np.round(np.degrees(np.arctan(R['grade'][20::12]))).tolist())
  import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
  fig,ax=plt.subplots(2,1,figsize=(18,8));ax[0].imshow(R['forest'].T[::-1],aspect='auto',extent=[R['sg'][0],R['sg'][-1],-168,168],cmap='Greens');ax[0].plot(R['sg'],R['hw'],'r');ax[0].plot(R['sg'],-R['hw'],'r')
  ax[1].imshow(R['rel'].T[::-1],aspect='auto',extent=[R['sg'][0],R['sg'][-1],-168,168],cmap='terrain');ax[1].contour(R['sg'],R['v'],R['rel'].T,20,colors='k',linewidths=.4);plt.tight_layout();plt.savefig('hbake.png',dpi=60)

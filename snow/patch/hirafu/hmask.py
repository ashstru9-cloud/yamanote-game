from hroute import *
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as G,uniform_filter as U
im=np.load('photo.npy').astype(np.float32);x0,y0,z=json.load(open('photo.json'));N=2**z
def pp(P):
  P=np.atleast_2d(P);lo=lon0+P[:,0]/KX;la=lat0+P[:,1]/KY
  return np.c_[((lo+180)/360*N-x0)*256,((1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*N-y0)*256]
L=im@np.array([.3,.59,.11],np.float32);val=im.sum(2)>0
hp=L-G(L,4);tex=np.sqrt(U(hp*hp,11));mL=G(L,3.5)
F=((mL<88)|((tex>17)&(mL<100))).astype(np.float32)
F=(G(F,4)>.5)*val
np.save('forest.npy',F.astype(np.uint8))
if __name__=='__main__':
  v=im.copy();k=F>0;v[k]=v[k]*.5+np.array([255,0,120])*.5
  v=Image.fromarray(v.astype(np.uint8));D=ImageDraw.Draw(v);D.line([tuple(p) for p in pp(B)],fill=(255,240,0),width=5)
  for e in osm['elements']:
    t=e.get('tags',{})
    if e.get('geometry') and (t.get('piste:type')=='downhill' or t.get('aerialway')):
      q=[tuple(p) for p in pp([E(p['lat'],p['lon']) for p in e['geometry']])];D.line(q,fill=(0,220,255) if 'aerialway' in t else (255,255,255),width=2)
      m=q[len(q)//2]
      if 0<m[0]<v.width and 0<m[1]<v.height:D.text(m,str(e['id'])[-5:]+' '+(t.get('name:en') or t.get('name') or ''),fill=(255,255,255),font_size=24)
  v.save('mk.png');v.crop((400,300,2600,1100)).resize((1650,600)).save('mkA.jpg');v.crop((2300,650,4352,2560)).resize((1539,1432)).save('mkB.jpg')

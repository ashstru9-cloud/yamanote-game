from route import *
from PIL import Image
from scipy.ndimage import gaussian_filter as G, uniform_filter as U, median_filter
im=np.load('photo.npy').astype(np.float32);x0,y0,z=json.load(open('photo.json'));N=2**z
L=im@np.array([.3,.59,.11],np.float32);val=im.sum(2)>0
hp=L-G(L,4);tex=np.sqrt(U(hp*hp,9));mL=G(L,3)
grn=G(im[...,1]-im[...,0],3)   # green summer photo >0
# summer (green) part: trees dark; else autumn/snow: open = smooth or bright snow
summer=G((im[...,1]>im[...,0]+4).astype(np.float32),40)>.5
snow=G((L>170).astype(np.float32),5)
openA=(tex<13)&(mL>95)|(snow>.55)|((tex<17)&(mL>140))
openS=(mL>118)
op=np.where(summer,openS,openA)
op=G(op.astype(np.float32),4)>.5
F=(1-op.astype(np.float32))*val
np.save('forest.npy',F.astype(np.uint8))
v=im.copy();v[op&val]=v[op&val]*.5+np.array([0,120,255])*.5
def pp(P):
  P=np.atleast_2d(P);lon=lon0+P[:,0]/KX;lat=lat0+P[:,1]/KY
  return np.c_[((lon+180)/360*N-x0)*256,((1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*N-y0)*256]
if __name__=='__main__':
  Image.fromarray(v.astype(np.uint8)).crop((800,2050,1900,3400)).save('mk1.jpg')
  Image.fromarray(v.astype(np.uint8)).crop((1600,0,4352,2300)).resize((1376,1150)).save('mk2.jpg')

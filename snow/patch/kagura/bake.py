from route import *
from PIL import Image,ImageDraw
from scipy.ndimage import median_filter,gaussian_filter
from scipy.interpolate import interp1d
import base64
x0,y0,z=json.load(open('photo.json'));N=2**z
def pp(P):
  P=np.atleast_2d(P);lon=lon0+P[:,0]/KX;lat=lat0+P[:,1]/KY
  return np.c_[((lon+180)/360*N-x0)*256,((1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*N-y0)*256]
F=np.load('forest.npy').astype(np.float32);val=np.load('photo.npy').sum(2)>0
# the ski runs round F1, outlined by eye on the GSI air photo (z17 pixels, crop offset 800,2050)
PO=[[(275,1245),(330,1215),(395,1150),(455,1085),(490,1020),(520,985),(530,920),(545,860),(545,800),(540,740),(555,640),(572,590),(578,520),(625,455),(670,390),(735,320),(790,285),(820,262),(865,200),(910,150),(950,105),(1000,50),(1060,0),(1100,0),(1040,55),(1000,110),(985,140),(940,190),(900,235),(870,260),(835,290),(855,330),(845,370),(850,400),(800,410),(735,440),(728,470),(735,515),(690,570),(655,620),(648,700),(655,730),(635,800),(615,850),(605,900),(600,960),(560,1050),(530,1110),(505,1165),(465,1195),(435,1260),(290,1285)],
 [(440,1255),(500,1170),(600,1215),(760,1180),(900,1170),(990,1080),(990,1170),(900,1230),(740,1260),(600,1265)],
 [(660,740),(720,650),(800,590),(900,560),(1000,520),(1090,500),(1090,560),(960,560),(850,610),(760,670),(660,800)]]
im=Image.new('L',(F.shape[1],F.shape[0]),0);D=ImageDraw.Draw(im)
for q in PO: D.polygon([(a+800,b+2050) for a,b in q],fill=1)
run=np.array(im)>0
F[run]=0
F=np.where(val,F,1.);Fs=gaussian_filter(F,3)
def samp(A,x,y):
  s=np.shape(x);q=pp(np.c_[np.ravel(x),np.ravel(y)]);r=np.clip(q[:,1].astype(int),0,A.shape[0]-1);c=np.clip(q[:,0].astype(int),0,A.shape[1]-1);return A[r,c].reshape(s)
def resample(P,step=1.):
  P=np.array(P);L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];k=np.r_[True,np.diff(L)>0.01];L=L[k];P=P[k];a=np.arange(0,L[-1],step);return np.c_[np.interp(a,L,P[:,0]),np.interp(a,L,P[:,1])]
def smoothp(Q,s):
  # keep the ends
  a=np.arange(len(Q));e=np.c_[np.interp(a,[0,len(Q)-1],Q[[0,-1],0]),np.interp(a,[0,len(Q)-1],Q[[0,-1],1])];d=Q-e
  pad=np.vstack([-d[::-1],d,-d[::-1]]);return e+gaussian_filter1d(pad,s,axis=0)[len(Q):2*len(Q)]
def bake(name,parts,ends):
  # parts: [(points, half-width lo, hi)]
  pts=[];lo=[];hi=[]
  marks=[]
  for P,l,h in parts:
    Q=resample(P);marks.append(len(np.vstack(pts)) if pts else 0);pts.append(Q);lo+= [l]*len(Q);hi+=[h]*len(Q)
  Q=np.vstack(pts);lo=np.array(lo,float);hi=np.array(hi,float);lo=gaussian_filter1d(lo,25,mode='nearest');hi=gaussian_filter1d(hi,25,mode='nearest')
  Q=smoothp(Q,16)
  # widths on the photo, and the line moved to the middle of the open strip
  def normal(Q,s=6):
    g=np.gradient(gaussian_filter1d(Q,s,axis=0,mode='nearest'),axis=0);g/=np.hypot(*g.T)[:,None];return g,np.c_[g[:,1],-g[:,0]]     # forward, right
  g,r=normal(Q);w=np.arange(1,90)
  W=[]
  for sg in(-1,1):
    f=samp(Fs,Q[:,:1]+sg*r[:,:1]*w,Q[:,1:]+sg*r[:,1:]*w)>.5
    # five metres of wood in a row is the edge
    c=np.cumsum(f,1);c5=np.concatenate([c[:,4:]-np.c_[np.zeros(len(c)),c[:,:-5]]],1)>=5
    d=np.where(c5.any(1),c5.argmax(1)+1,89.);W.append(d)
  wl,wr=[gaussian_filter1d(median_filter(v,31),12,mode='nearest') for v in W]
  tot=np.clip((wl+wr)/2,lo,hi);sh=np.clip((wr-wl)/2,-(hi-lo),(hi-lo));sh=gaussian_filter1d(sh,40,mode='nearest')*np.clip(np.arange(len(Q))/60,0,1)*np.clip((len(Q)-np.arange(len(Q)))/60,0,1)
  Q=resample(Q+r*sh[:,None]);tot=np.interp(np.linspace(0,1,len(Q)),np.linspace(0,1,len(tot)),tot);tot=gaussian_filter1d(tot,20,mode='nearest')
  M0=len(sh);marks=[int(m*len(Q)/M0) for m in marks]
  n0=len(Q)
  # 500 m more, straight on, so there is land past the finish
  g,_=normal(Q,20);Q=np.vstack([Q,Q[-1]+g[-1]*np.arange(1,501)[:,None]]);tot=np.r_[tot,np.full(500,tot[-1])]
  # 200 m behind the start
  Q=np.vstack([Q[0]-g[0]*np.arange(200,0,-1)[:,None],Q]);tot=np.r_[np.full(200,tot[0]),tot];B=200
  g,r=normal(Q,10);th=np.unwrap(np.arctan2(g[:,1],g[:,0]));ax=gaussian_filter1d(th,190,mode='nearest')
  h=np.clip(-(th-ax),-.75,.75)          # + to the right of the axis
  print(name,'length',n0,'heading off axis max',np.degrees(abs(h)).max().round(),'axis turns',np.degrees(ax.max()-ax.min()).round(),'min axis radius',round(1/abs(np.gradient(ax)).max()))
  S=np.r_[0,np.cumsum(np.cos(h))[:-1]];U=np.r_[0,np.cumsum(np.sin(h))[:-1]];S-=S[B];U-=U[B]
  yc=gaussian_filter1d(hb(Q[:,0],Q[:,1]),9,mode='nearest')
  sg=np.arange(-160,S[-1]-10,8.);I=lambda v:np.interp(sg,S,v)
  qx,qy,qa,qU,qw,qy0=I(Q[:,0]),I(Q[:,1]),I(ax),I(U),I(tot),I(yc)
  # least fall of the piste: 4.6% (a skier cannot pole in the game); what is added there is taken from the steeper parts
  Lr=S[B+n0-1];gr=-np.gradient(qy0,8.);k=(sg>=0)&(sg<=Lr);g2=gr.copy();mn=.046
  low=k&(gr<mn);ex=((mn-gr)[low]).sum();g2[low]=mn;big=k&(gr>.09);g2[big]-=ex*(gr[big]-.09)/((gr[big]-.09).sum());g2=gaussian_filter1d(g2,1.2,mode='nearest')
  print('  <4.6%% share %.3f, metres moved %.1f; real drop %.0f, game %.0f; max slope real %.1f game %.1f'%(low.sum()/k.sum(),ex*8,qy0[k][0]-qy0[k][-1],(g2[k].sum()*8),np.degrees(np.arctan(gr[k].max())),np.degrees(np.arctan(g2[k].max()))))
  i0=int(np.argmin(abs(sg)));base=np.zeros(len(sg));c=np.cumsum((g2[:-1]+g2[1:])/2*8);base[1:]=-c;base-=base[i0]
  v=np.arange(-168,169,8.);rx,ry=np.sin(qa),-np.cos(qa)
  X=qx[:,None]+rx[:,None]*v;Y=qy[:,None]+ry[:,None]*v
  Z=hb(X,Y);rel=Z-qy0[:,None]
  # groomed inside the run: a machine takes out what is shorter than some 15 m; the lean and the rolls stay. Outside: the land as it is
  sm=gaussian_filter(rel,(1.5,2.0),mode='nearest');lig=gaussian_filter(rel,(.6,.6),mode='nearest');kk=np.clip((qw[:,None]+14-abs(v))/14,0,1);kk=kk*kk*(3-2*kk);rel=lig*(1-kk)+sm*kk
  # the lean across the piste no more than 9 degrees
  # last columns ease into their own average along the run (the land beyond is the game's)
  far=gaussian_filter(rel,(6,1),mode='nearest');e=np.clip((abs(v)-120)/40,0,1);e=e*e*(3-2*e);rel=rel*(1-e)+far*e
  c0=len(v)//2;rel-=rel[:,c0:c0+1]
  hwI=qw;lean=(np.array([np.interp(w_,v,row) for w_,row in zip(hwI,rel)])-np.array([np.interp(-w_,v,row) for w_,row in zip(hwI,rel)]))/(2*hwI)
  lim=np.clip(lean,-.10,.10);fix=(lim-lean)[:,None]*np.clip(v,-hwI[:,None],hwI[:,None]);fix=gaussian_filter1d(fix,1.5,axis=0,mode='nearest');rel+=fix
  print('  lean real max %.1f deg, kept %.1f; half width min %.0f median %.0f max %.0f'%(np.degrees(np.arctan(abs(lean[k]).max())),np.degrees(np.arctan(.10)),qw[k].min(),np.median(qw[k]),qw[k].max()))
  # forest
  fo=np.zeros_like(rel)
  for dx in(-3,0,3):
    for dy in(-3,0,3): fo+=samp(F,X+dx,Y+dy)/9
  # inverse: a real point -> (x, s)
  def inv(p):
    d=np.hypot(qx-p[0],qy-p[1]);i=int(np.argmin(d));best=None
    for t in np.linspace(max(0,i-3),min(len(sg)-1,i+3),121):
      a=np.interp(t,np.arange(len(sg)),qa);px,py=np.interp(t,np.arange(len(sg)),qx),np.interp(t,np.arange(len(sg)),qy)
      al=(p[0]-px)*np.cos(a)+(p[1]-py)*np.sin(a);la=(p[0]-px)*np.sin(a)-(p[1]-py)*np.cos(a)
      if best is None or abs(al)<best[0]: best=(abs(al),np.interp(t,np.arange(len(sg)),sg),np.interp(t,np.arange(len(sg)),qU)+la,la,al)
    return best
  mk=[float(np.interp(m+B,np.arange(len(S)),S)) for m in marks]
  return dict(name=name,L=float(Lr),s0=float(sg[0]),sg=sg,base=base,cx=qU,hw=qw,rel=rel,forest=fo,inv=inv,marks=mk,v=v,qx=qx,qy=qy,top=float(qy0[i0]),grade=g2,real=qy0,n0=n0)
F1=geo(504305358);E1=geo(504305349);Fl=geo(92592834);I1=geo(504305352);F2=geo(504305357)
n1=nodes(504305357).index(nodes(504305352)[-1]);n2=nodes(504305358).index(nodes(504305357)[-1])
A=bake('f1',[([Fl[-1]]+F1,16,58),([F1[-1]]+E1[2:],12,19)],0)
T=bake('top',[(I1,11,15),(F2[n1:],11,18),(F1[n2:],16,58),([F1[-1]]+E1[2:],12,19)],0)
CN=geo(504305359);c0_=nodes(504305359).index(nodes(504305358)[-1])
C=bake('full',[([Fl[-1]]+F1,16,58),(CN[c0_:],14,30)],0)
if __name__=='__main__':
  import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
  fig,ax=plt.subplots(2,2,figsize=(20,9))
  for j,R in enumerate((A,C)):
    print(R['name'],'L',R['L'],'marks',np.round(R['marks']))
    print(' grade deg /100m',np.round(np.degrees(np.arctan(R['grade'][20::12])),1).tolist())
    print(' hw',np.round(R['hw'][20::12]).tolist());print(' cx',np.round(R['cx'][20::12]).tolist())
    ax[0,j].imshow(R['forest'].T[::-1],aspect='auto',extent=[R['sg'][0],R['sg'][-1],-168,168],cmap='Greens');ax[0,j].plot(R['sg'],R['hw'],'r');ax[0,j].plot(R['sg'],-R['hw'],'r')
    ax[1,j].imshow(R['rel'].T[::-1],aspect='auto',extent=[R['sg'][0],R['sg'][-1],-168,168],cmap='terrain');ax[1,j].contour(R['sg'],R['v'],R['rel'].T,20,colors='k',linewidths=.4)
  plt.tight_layout();plt.savefig('bake.png',dpi=60)

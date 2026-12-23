import json,math,subprocess,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
z=14;n=2**z
T=lambda la,lo:((lo+180)/360*n,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n)
x0,y0=map(int,T(42.905,140.60));x1,y1=map(int,T(42.80,140.83))
def g(t):
  f=f'd_{t[0]}_{t[1]}.png'
  if not os.path.exists(f):subprocess.run(['curl','-s','-o',f,f'https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{t[0]}/{t[1]}.png'])
with ThreadPoolExecutor(8) as e:list(e.map(g,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]))
rows=[]
for y in range(y0,y1+1):
  r=[]
  for x in range(x0,x1+1):
    a=np.array(Image.open(f'd_{x}_{y}.png').convert('RGB')).astype(int);v=a[...,0]*65536+a[...,1]*256+a[...,2];h=np.where(v<2**23,v*.01,(v-2**24)*.01).astype(float);h[v==2**23]=0;r.append(h)
  rows.append(np.hstack(r))
H=np.vstack(rows)
def h(la,lo):
  la=np.asarray(la,float);lo=np.asarray(lo,float);c=((lo+180)/360*n-x0)*256;r=((1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n-y0)*256
  return H[np.clip(r.astype(int),0,H.shape[0]-1),np.clip(c.astype(int),0,H.shape[1]-1)]
Y=(42.8267,140.8114);s=[(h(Y[0]+a,Y[1]+b),Y[0]+a,Y[1]+b) for a in np.arange(-.01,.01,.0002) for b in np.arange(-.01,.01,.0002)];s=max(s);Y=s[1:];Yh=s[0];print('Yotei',Yh,Y)
KX=111320*math.cos(math.radians(42.86));KY=111080
d=json.load(open('/home/claude/yamanote-game/snow/data/niseko_osm.json'))
R={'Hirafu':['Ace','King','Wonderland','Swinging'],'Hanazono':['Hanazono'],'Village':['Niseko Gondola','Country','Mori','Community','Banzai','Village'],'Annupuri':['Jumbo','Niseko Annupuri','Dream'],'Moiwa':['Quad Lift','No1','No2']}
L=[]
for e in d['elements']:
  t=e.get('tags',{});nm=t.get('name:en') or ''
  if t.get('aerialway') in('chair_lift','gondola','mixed_lift') and e.get('geometry'):
    for k,v in R.items():
      if any(nm.startswith(w) for w in v):
        a,b=e['geometry'][0],e['geometry'][-1]
        for q in np.linspace(0,1,30):L.append((k,(a['lon']+(b['lon']-a['lon'])*q)*KX,(a['lat']+(b['lat']-a['lat'])*q)*KY));
        break
LK=[l[0] for l in L];LP=np.array([l[1:] for l in L]);res={};runs={}
for e in d['elements']:
  t=e.get('tags',{});G=e.get('geometry')
  if t.get('piste:type')!='downhill' or not G or t.get('area')=='yes' or e.get('nodes',[0])[0]==e.get('nodes',[1])[-1]:continue
  P=np.array([(p['lon']*KX,p['lat']*KY) for p in G]);S=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
  if S[-1]<150:continue
  a=np.arange(0,S[-1],25.);X=np.interp(a,S,P[:,0]);V=np.interp(a,S,P[:,1]);z_=h(V/KY,X/KX)
  if z_[-1]>z_[0]:X,V,z_=X[::-1],V[::-1],z_[::-1]
  for i in range(len(a)):
    j0,j1=max(0,i-2),min(len(a)-1,i+3);hd=math.atan2(X[j1]-X[j0],V[j1]-V[j0]);dx,dy=Y[1]*KX-X[i],Y[0]*KY-V[i];D=math.hypot(dx,dy);ang=abs((math.degrees(math.atan2(dx,dy)-hd)+180)%360-180)
    q=np.linspace(0.004,.97,400);los=h((V[i]+dy*q)/KY,(X[i]+dx*q)/KX);eye=z_[i]+2
    # share of the cone above 1000 m that is seen
    tops=[z0 for z0 in range(900,1900,100) if np.all(los-(D*q)**2*0+0<=eye+(z0-eye)*q)]
    vis=np.all((los<=eye+(Yh-eye)*q)[q<.88]);share=len([1 for z0 in range(900,1900,100) if np.all((los<=eye+(z0-eye)*q)[q<.80])])/10
    k=LK[int(np.argmin(np.hypot(LP[:,0]-X[i],LP[:,1]-V[i])))]
    nm=t.get('name') or t.get('name:en') or '-'
    res.setdefault(k,[]).append((vis,ang,share,z_[i],D));runs.setdefault((k,nm),[]).append((vis,ang,share))
for k,v in res.items():
  v=np.array(v,float);print(k,'km %.1f'%(len(v)*.025),'summit seen %.0f%%'%(v[:,0].mean()*100),'within 30deg ahead %.0f%%'%((v[:,0]*(v[:,1]<30)).mean()*100),'within 60 %.0f%%'%((v[:,0]*(v[:,1]<60)).mean()*100),'median angle %.0f'%np.median(v[v[:,0]>0,1]),'upper cone %.0f%%'%(v[:,2].mean()*100),'dist %.1f km'%(np.median(v[:,4])/1000))
print([ (k[1],len(v)*25,round(np.mean([a[0] for a in v]),2),round(float(np.median([a[1] for a in v])))) for k,v in runs.items() if k[0]=='Annupuri' and k[1]!='-'])

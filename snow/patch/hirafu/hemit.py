from hbake import *
import subprocess;from concurrent.futures import ThreadPoolExecutor;from PIL import Image
b64=lambda a:base64.b64encode(a.tobytes()).decode()
R=HI
# ---- Yotei: 国土地理院 10 m DEM at zoom 12, turned to face the run
z=12;n=2**z;lac,loc=YO
tx=lambda la,lo:((lo+180)/360*n,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n)
a0,b0=map(int,tx(lac+.075,loc-.1));a1,b1=map(int,tx(lac-.075,loc+.1))
def g(t):
  f=f'yt/{t[0]}_{t[1]}.png'
  if not os.path.exists(f):subprocess.run(['curl','-s','-o',f,f'https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{t[0]}/{t[1]}.png'])
with ThreadPoolExecutor(6) as ex:list(ex.map(g,[(x,y) for x in range(a0,a1+1) for y in range(b0,b1+1)]))
rows=[]
for y in range(b0,b1+1):
  r=[]
  for x in range(a0,a1+1):
    a=np.array(Image.open(f'yt/{x}_{y}.png').convert('RGB')).astype(int);v=a[...,0]*65536+a[...,1]*256+a[...,2];r.append(np.where(v==2**23,0,np.where(v<2**23,v*.01,(v-2**24)*.01)))
  rows.append(np.hstack(r))
HY=gaussian_filter(np.vstack(rows),.7);print('yotei max',HY.max())
def hy(e,nn):
  lo=loc+e/(111320*math.cos(math.radians(lac)));la=lac+nn/111080
  c=((lo+180)/360*n-a0)*256-.5;r=((1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n-b0)*256-.5
  r0=np.clip(np.floor(r).astype(int),0,HY.shape[0]-2);c0=np.clip(np.floor(c).astype(int),0,HY.shape[1]-2);fr=r-r0;fc=c-c0
  return HY[r0,c0]*(1-fr)*(1-fc)+HY[r0+1,c0]*fr*(1-fc)+HY[r0,c0+1]*(1-fr)*fc+HY[r0+1,c0+1]*fr*fc
yo=E(*YO);mid=(np.interp(1500,R['sg'],R['qx']),np.interp(1500,R['sg'],R['qy']))
ref=math.atan2(yo[0]-mid[0],yo[1]-mid[1])      # bearing (clockwise from north) from the run to the summit
f=np.array([math.sin(ref),math.cos(ref)]);rt=np.array([f[1],-f[0]])
ST=100.;tt=np.arange(-6200,1301,ST);uu=np.arange(-6000,6001,ST);TT,UU=np.meshgrid(tt,uu,indexing='ij')
hh=hy(f[0]*TT+rt[0]*UU,f[1]*TT+rt[1]*UU)
# the viewer, every 40 m of the way: bearing of the axis (deg), and where the summit stands from there (m east, north)
qa=None
# axis bearing out of the baked middle line: heading of the line less its lean off the axis
dx=np.gradient(R['qx'],8.);dy=np.gradient(R['qy'],8.);hd=np.unwrap(np.arctan2(dx,dy));off=np.arctan(np.gradient(R['cx'],8.));A=gaussian_filter1d(hd-off,4,mode='nearest')
k=np.arange(0,len(R['sg']),5)
vw=[[round(math.degrees(A[i]),1),round(yo[0]-R['qx'][i]),round(yo[1]-R['qy'][i])] for i in k]
rel_=[(int(R['sg'][i]),round(math.degrees(math.atan2(yo[0]-R['qx'][i],yo[1]-R['qy'][i])-A[i])),round(math.hypot(yo[0]-R['qx'][i],yo[1]-R['qy'][i]))) for i in k[::8]];print('yotei off axis',rel_)
lines={'King4':('50086','chair'),'King3':('50153','chair'),'Monkey':('50190','chair'),'AceG':('50058','gondola'),'KingG':('02318','gondola'),'Family':('50015','chair')}
L_={}
for n_,(w,kind) in lines.items():
  G_=np.array(geo(wid(w)));a_,b_=G_[0],G_[-1]
  if hb(*a_)>hb(*b_):a_,b_=b_,a_
  P_=[];m=max(2,int(round(np.hypot(*(b_-a_))/80)))
  for t in np.linspace(0,1,m+1):
    _,s,xe,la,al=R['inv'](a_+(b_-a_)*t)
    if abs(al)<25 and abs(la)<330:P_.append([round(float(xe),1),round(float(s),1),t])
  # longest piece without a jump
  runs=[[P_[0]]] if P_ else []
  for p,q in zip(P_,P_[1:]):
    if math.hypot(p[0]-q[0],p[1]-q[1])<170:runs[-1].append(q)
    else:runs.append([q])
  if runs:
    p=max(runs,key=len);print(n_,len(P_),len(p),p[0],p[-1])
    if len(p)>3:L_[n_]={'kind':kind,'p':[q[:2] for q in p],'ends':[int(p[0][2]==0),int(p[-1][2]==1)]}
J={}
halls=[]
px=lambda x,y:inv_px(x*2200/1650+400,y*800/600+300)
for nm,q,w,l,h_ in [('kingbell',px(1290,282),8,16,8),('hirafu1',b2(1080,730),12,28,30),('hirafu2',b2(1010,690),9,30,24),('v1',b2(1280,790),8,20,14),('v2',b2(1345,1060),7,14,9),('v3',b2(1290,1030),8,16,12),('v4',b2(1370,1080),6,12,9),('v5',b2(1220,960),8,18,14),('v6',b2(1430,1165),7,14,9),('v7',b2(1450,1230),7,14,9)]:
  _,s,xe,la,al=R['inv'](q);print(nm,round(xe),round(s),round(la),round(al))
  if abs(al)<30 and 45<abs(la)<290:halls.append([round(float(xe),1),round(float(s),1),w,l,h_])
k_=R['sg']>R['L'];g_=R['grade'].copy();g_[k_]=np.clip(g_[k_],-.03,.045);g_=gaussian_filter1d(g_,1.5,mode='nearest');c=np.cumsum((g_[:-1]+g_[1:])/2*8);b=np.r_[0,-c];b-=b[int(np.argmin(abs(R['sg'])))]
rel=np.clip(np.round(R['rel']/.02),-32000,32000).astype('<i2');fo=np.round(R['forest']*15).astype(np.uint8);fl=fo.ravel();fl=np.r_[fl,np.zeros(fl.size%2,np.uint8)]
out=f"""// (yamanote) グラン・ヒラフ (Niseko), from the top of キング第4リフト to the foot of エース第1ファミリークワッド: ダイナミック, ジャンボ, グリーン, せんの木, ファミリー.
// Lines: (c) OpenStreetMap contributors, ODbL. Heights: 国土地理院 10 m DEM. Open ground and woods: 国土地理院 air photograph. One hairpin of
// せんの木 is cut straight over the open slope beside it. Laid out as 神乐 is. view: every 40 m of the way, the bearing of the axis (deg) and the
// summit of 羊蹄山 from there (m east, m north). Made by snow/patch/hirafu/*.py
KAGURA.hirafu = {{ L: {R['L']:.1f}, s0: {int(R['s0'])}, n: {len(R['sg'])}, top: {R['top']:.0f}, marks: {[round(m) for m in R['marks']]},
    y: {json.dumps([round(float(v),2) for v in b])},
    x: {json.dumps([round(float(v),1) for v in R['cx']])},
    w: {json.dumps([round(float(v),1) for v in R['hw']])},
    lifts: {json.dumps(L_)}, at: {{}}, halls: {json.dumps(halls)}, view: {json.dumps(vw)},
    rel: '{b64(rel)}',
    wood: '{b64((fl[::2]<<4|fl[1::2]).astype(np.uint8))}' }};
// 羊蹄山 (1898 m), its side toward Hirafu: heights (m) every {ST:.0f} m, rows from nearest (t) to behind the summit, columns left to right as seen; ref: the bearing it is seen on
KAGURA.hirafu.peak = {{ ref: {ref:.4f}, st: {ST:.0f}, t0: {tt[0]:.0f}, nt: {len(tt)}, u0: {uu[0]:.0f}, nu: {len(uu)}, h: '{b64(np.round(hh).astype('<i2'))}' }};
"""
open('02z_l_hirafu.js','w').write(out);print(len(out),hh.shape,hh.max())
for i in (0,8,17,25,66,85):
  pass
for e in osm['elements']:
  if str(e['id'])[-5:] in('56364','56372','56370','23301','42145'):t=e['tags'];print(t.get('name'),t.get('piste:difficulty'))

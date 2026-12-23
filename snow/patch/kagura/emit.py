from bake import *
def b64(a): return base64.b64encode(a.tobytes()).decode()
g4=geo(337580964)
lines={'F':(92592834,'chair'),'G':(504305350,'chair'),'E':(92592826,'gondola')}
out="""// ---------------------------------------------------------------- (yamanote) 神乐: two real ways down the Kagura ski resort (Yuzawa, Niigata)
// f1: かぐらメインゲレンデ from the top of 第1高速リフト, then the whole of ゴンドラコース to the foot of かぐらゴンドラ. top: 林間エキスパートコース
// from the top of 第5ロマンスリフト, the F2 迂回, the foot of F1, then the same ゴンドラコース.
// Lines: (c) OpenStreetMap contributors, ODbL. Heights: 国土地理院 5 m DEM. Width of the runs and where the woods stand: read off 国土地理院 air
// photographs. The real way turns through some 70 degrees; here it is laid out along the game's one axis, its length, its own bends and its
// pitch kept. Rows every 8 m of s from s0, columns every 8 m across (-168..168 from the middle of the run): rel = height over the middle
// (2 cm), wood = share of trees (0..15). Made by snow/patch/kagura/*.py
const KAGURA = {\n"""
for R in (A,T,C):
  k=R['sg']>R['L'];g=R['grade'].copy();g[k]=np.clip(g[k],-.2,.045);g=gaussian_filter1d(g,1.5,mode='nearest');c=np.cumsum((g[:-1]+g[1:])/2*8);b=np.r_[0,-c];b-=b[int(np.argmin(abs(R['sg'])))]
  L_={}
  for n_,(w,kind) in lines.items():
    if R is C and n_=='E': continue
    P=[]
    for p in geo(w):
      _,s,xe,la,al=R['inv'](p)
      if abs(al)<30 and abs(la)<400: P.append([round(float(xe),1),round(float(s),1)])
    if R is C:          # the real line leaves the turned way for a while: towers put back in the long gap
      D=[P[0]]
      for q in P[1:]:
        m=max(1,int(np.ceil(np.hypot(q[0]-D[-1][0],q[1]-D[-1][1])/85)));o=D[-1]
        D+=[[round(o[0]+(q[0]-o[0])*j/m,1),round(o[1]+(q[1]-o[1])*j/m,1)] for j in range(1,m+1)]
      P=D
    L_[n_]={'kind':kind,'p':P}
    if R is not T: print(R['name'],n_,P,len(geo(w)))
  if R is T:
    a_,b_=np.array(E(36.8617676,138.7181807)),np.array(I1[0]);P=[]
    for t in np.linspace(0,1,10):
      _,s,xe,la,al=R['inv'](a_+(b_-a_)*t);P.append([round(float(xe),1),round(float(s),1)])
    L_['I']={'kind':'chair','p':P};print('I',P)
  J={}
  for nm,q in {'gst':E1[0],'wada':E(36.87035,138.72905),'f2':F2[0],'f2end':F2[-1],'ftop':Fl[-1],'e1foot':E1[-1]}.items():
    _,s,xe,la,al=R['inv'](q);J[nm]=[round(float(xe),1),round(float(s),1)]
  print(R['name'],J)
  rel=np.clip(np.round(R['rel']/.02),-32000,32000).astype('<i2');fo=np.round(R['forest']*15).astype(np.uint8)
  out+=f"  {R['name']}: {{ L: {R['L']:.1f}, s0: {int(R['s0'])}, n: {len(R['sg'])}, top: {R['top']:.0f}, marks: {[round(m) for m in R['marks']]},\n    y: {json.dumps([round(float(v),2) for v in b])},\n    x: {json.dumps([round(float(v),1) for v in R['cx']])},\n    w: {json.dumps([round(float(v),1) for v in R['hw']])},\n    lifts: {json.dumps(L_)}, at: {json.dumps(J)},\n    rel: '{b64(rel)}',\n    wood: '{b64((fo.ravel()[::2][:fo.size//2]<<4|fo.ravel()[1::2][:fo.size//2]).astype(np.uint8))}' }},\n"
out+="};\n"
open('02z_head.js','w').write(out);print(len(out))

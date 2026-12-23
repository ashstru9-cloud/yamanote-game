from hl import *
import heapq
def build():
  A={};Pn={}
  for e in d['elements']:
    t=e.get('tags',{})
    if t.get('piste:type')!='downhill' or 'geometry' not in e or t.get('area')=='yes' or e['nodes'][0]==e['nodes'][-1]:continue
    if t.get('piste:grooming')=='backcountry':continue
    N=e['nodes'];G=e['geometry']
    for i,q in enumerate(G):Pn[N[i]]=(q['lat'],q['lon'])
    for i in range(len(N)-1):
      a,b=G[i],G[i+1];L=math.hypot((a['lon']-b['lon'])*KX,(a['lat']-b['lat'])*KY)
      A.setdefault(N[i],[]).append((N[i+1],L,t.get('name') or '(无名)',e['id']))
  return A,Pn
A,Pn=build()
def short(s,g):
  D={s:0};B={};Q=[(0,s)]
  while Q:
    c,u=heapq.heappop(Q)
    if u==g:break
    if c>D[u]:continue
    for v,L,nm,i in A.get(u,[]):
      if c+L<D.get(v,1e18):D[v]=c+L;B[v]=(u,nm);heapq.heappush(Q,(c+L,v))
  if g not in D:return None
  p=[g];nm=[]
  while p[-1]!=s:
    u,n_=B[p[-1]];p.append(u);nm.append(n_)
  return p[::-1],nm[::-1],D[g]
def via(*w):
  P=[w[0]];M=[];T=0
  for a,b in zip(w,w[1:]):
    r=short(a,b)
    if not r:print('no link',a%10**6,b%10**6,Pn[a],Pn[b]);return None
    P+=r[0][1:];M+=r[1];T+=r[2]
  return P,M,T
def full(m):
  c=[k for k in Pn if k%10**6==m];return c[0]
def stat(P,M,T):
  la=np.array([Pn[k][0] for k in P]);lo=np.array([Pn[k][1] for k in P]);X=lo*KX;V=la*KY
  S=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(V)))];s=np.arange(0,S[-1],25.);x=np.interp(s,S,X);v=np.interp(s,S,V);z_=h(v/KY,x/KX)
  seen=[];an=[]
  for i in range(len(s)):
    j0,j1=max(0,i-2),min(len(s)-1,i+3);dx,dy=Y[1]*KX-x[i],Y[0]*KY-v[i];D=math.hypot(dx,dy)
    an.append(abs((math.degrees(math.atan2(dx,dy)-math.atan2(x[j1]-x[j0],v[j1]-v[j0]))+180)%360-180))
    q=np.linspace(.004,.88,400);e_=z_[i]+2;seen.append(np.all(h((v[i]+dy*q)/KY,(x[i]+dx*q)/KX)<=e_+(Yh-e_)*q))
  seq=[];
  for k,nm in enumerate(M):
    L=math.hypot(X[k+1]-X[k],V[k+1]-V[k])
    if seq and seq[-1][0]==nm:seq[-1][1]+=L
    else:seq.append([nm,L])
  g=np.degrees(np.arctan(-(z_[4:]-z_[:-4])/100));seen=np.array(seen);an=np.array(an)
  return dict(len=round(T),z=(round(float(z_[0])),round(float(z_[-1]))),max100=round(float(g.max())),min100=round(float(g.min()),1),seen=round(seen.mean(),2),ahead=round((seen&(an<30)).mean(),2),seq=[(a,round(b)) for a,b in seq]),x,v
if __name__=='__main__':
  top=full(920660);print([ (k,len([q for q in Pn if q%10**6==k])) for k in(920660,849847,849858,305720,767674,305564,305609,305571,258)])
  # reachable low ends
  R={top};st=[top]
  while st:
    for v,*_ in A.get(st.pop(),[]):
      if v not in R:R.add(v);st.append(v)
  E_=[k for k in R if k not in A];print([(k%10**6,round(float(h(*Pn[k]))),Pn[k]) for k in E_])
  for g in E_:
    r=short(top,g)
    if r:print(g%10**6,stat(*r)[0])

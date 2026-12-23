from rt import *
import rt
ks=list(Pn);XY=np.array([(Pn[k][1]*KX,Pn[k][0]*KY) for k in ks]);Z=np.array([float(h(*Pn[k])) for k in ks])
inn={v for u in A for v,*_ in A[u]}
for i,k in enumerate(ks):
  if k in A and k in inn:continue
  dd=np.hypot(*(XY-XY[i]).T)
  for j in np.where((dd<90)&(dd>0))[0]:
    if k not in A and Z[j]<=Z[i]+3:A.setdefault(k,[]).append((ks[j],dd[j]*2.5,'(接)',0))
    if k not in inn and Z[j]>=Z[i]-3:A.setdefault(ks[j],[]).append((k,dd[j]*2.5,'(接)',0))
F=lambda m,z0:min([k for k in Pn if k%10**6==m],key=lambda k:abs(float(h(*Pn[k]))-z0))
top=F(920660,1148);cen=F(849858,980);sup=F(305720,809);sb=F(767674,365);bot=F(305564,329);shi=F(920490,979);gr=F(54582,754);grE=F(305609,429);hol=F(922168,894);holE=F(305671,374)
C={'Center+Super':(top,cen,sup,sb,bot),'Shirakaba+Super':(top,shi,sup,sb,bot),'Center+Green':(top,cen,sup,gr,grE),'Holiday':(top,hol,holE)}
if __name__=='__main__':
  for n_,w in C.items():
    r=via(*w)
    if r:print(n_,stat(*r)[0])
  low=[(k%10**6,round(float(h(*Pn[k])))) for k in ks if Pn[k][1]>140.695 and Pn[k][0]<42.866 and float(h(*Pn[k]))<330]
  print(low[:40])

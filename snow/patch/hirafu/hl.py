exec(open('yotei.py').read().split("res={};runs={}")[0].replace("print(","(lambda *a:None)("))
HR=[]
for e in d['elements']:
  t=e.get('tags',{});G=e.get('geometry')
  if t.get('piste:type')!='downhill' or not G:continue
  P=np.array([(p['lon']*KX,p['lat']*KY) for p in G]);m=P.mean(0);k=LK[int(np.argmin(np.hypot(*(LP-m).T)))]
  cl=e['nodes'][0]==e['nodes'][-1] or t.get('area')=='yes'
  S=np.hypot(*np.diff(P,axis=0).T).sum();a,b=float(h(G[0]['lat'],G[0]['lon'])),float(h(G[-1]['lat'],G[-1]['lon']))
  HR.append((k,e,P,cl,S,a,b))
if __name__=='__main__':
  for k,e,P,cl,S,a,b in HR:
    if k=='Hirafu':
      t=e['tags'];print(e['id'],t.get('name'),'|',t.get('name:en'),t.get('piste:difficulty'),t.get('piste:grooming'),'AREA' if cl else '',round(S),round(a),round(b),e['nodes'][0]%10**6,e['nodes'][-1]%10**6)

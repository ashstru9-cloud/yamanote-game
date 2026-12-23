from rt2 import *
G=lambda m:[k for k in Pn if k%10**6==m][0]
CA={'A':[921753,849856,849858,305720,767674,305564,920053],'B':[920762,305946,165446,305828,305797,305609,305564,920053]}
CA={k:[G(m) for m in v] for k,v in CA.items()}
def get(k):
  w=CA[k];
  return via(*w)
if __name__=='__main__':
  for k in CA:
    r=get(k)
    if r:print(k,stat(*r)[0])

from measure import *
def rect_hit(t,a,b,c,d):
 t=t[(t[:,:,0].max(1)>a)&(t[:,:,0].min(1)<b)&(t[:,:,2].max(1)>c)&(t[:,:,2].min(1)<d)]
 for i in range(3):
  x,y,z=t[:,i].T
  dx,dy,dz=(t[:,i-1]-t[:,i]).T
  p=(t[:,i-2,0]-x)*dz-(t[:,i-2,2]-z)*dx
  q=np.stack([(u-x)*dz-(v-z)*dx for u in [a,b] for v in [c,d]])
  t=t[~((q*p<0).all(0))]
 return len(t)
def obstructions():
 return np.concatenate([t for n,m,t in geom('PDR-Step9-','S9_RING_') if not 'SOFFIT' in n])
if __name__=='__main__':
 t=obstructions()
 for lat,lo,hi,side in [(16.63,-43.9,-.1,1),(15.23,-43.9,-.1,1),(-46.65,-14,14,0),(2.62,-14,14,0),(-45.3,-14,14,0),(1.32,-14,14,0)]:
  v=[]
  for s in np.arange(lo,hi,.025):
   x,z=(lat,s) if side else (s,lat)
   if not rect_hit(t,x-.308,x+.308,z-.308,z+.308):v.append(s)
  print(lat,[round(g[len(g)//2],3) for g in np.split(v,np.where(np.diff(v)>.03)[0]+1) if len(g)>1][:24])

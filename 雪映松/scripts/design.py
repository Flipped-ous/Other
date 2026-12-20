import sys,os,math,random,zipfile
from pathlib import Path
os.chdir(Path(__file__).parent)
from shapely import *
from shapely.affinity import scale,translate,rotate
from shapely.ops import unary_union as U
from math import cos,sin,pi
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
out=Path('../build');out.mkdir(exist_ok=True)
fab=out/'gerber';fab.mkdir(exist_ok=True)
src=out/'art';src.mkdir(exist_ok=True)
def line(pts,w):return LineString(pts).buffer(w/2,quad_segs=8)
def circ(x,y,r):return Point(x,y).buffer(r,quad_segs=16)
def ring(x,y,r,w):return circ(x,y,r+w/2)-circ(x,y,r-w/2)
def polys(g):
 if g.is_empty:return
 if g.geom_type=='Polygon':yield g
 elif hasattr(g,'geoms'):
  for sub in g.geoms:yield from polys(sub)
def loops(g):
 for p in polys(g):
  yield p.exterior
  yield from p.interiors
def roundoff(g,r):return g.buffer(-r).buffer(2*r).buffer(-r)
class Pen(BasePen):
 def __init__(self,gs):
  super().__init__(gs);self.rings=[]
 def _moveTo(self,p):self.ps=[p]
 def _lineTo(self,p):self.ps.append(p)
 def _qCurveToOne(self,p,q):
  a=self.ps[-1]
  for i in range(1,9):
   t=i/8;self.ps.append(tuple((1-t)**2*x+2*t*(1-t)*y+t*t*z for x,y,z in zip(a,p,q)))
 def _closePath(self):
  if len(self.ps)>=3:self.rings.append(Polygon(self.ps).buffer(0))
def letters(s,width,height,y):
 f=TTFont('C:/Windows/Fonts/MTCORSVA.TTF');gs=f.getGlyphSet();x=0;g=[]
 for c in s:
  k=f.getBestCmap()[ord(c)];pen=Pen(gs);gs[k].draw(pen);p=Polygon()
  for r in pen.rings:p=p.symmetric_difference(r)
  g.append(translate(p,xoff=x));x+=gs[k].width
 p=U(g);a,b,c,d=p.bounds
 return translate(scale(translate(p,-(a+c)/2,-(b+d)/2),width/(c-a),-height/(d-b),origin=(0,0)),yoff=y).buffer(.07).simplify(.01)
half=[(0,-.8),(2.3,4.3),(8.2,4.8),(3.9,8.6),(5.2,14),(2.7,12.7),(6.9,20.4),(11.2,25.6),(15.6,29.3),(14.2,30.5),(9.4,31.5),(14,37.2),(22.8,44.3),(19.4,46),(15.7,46.5),(21.6,52.8),(30.7,59.8),(26.6,61.7),(21.9,62.2),(28.7,69.4),(38.6,76.3),(34.7,78.4),(27.8,79.4),(29,81.7),(37.9,80.5),(34.9,85.1),(38.1,90.6),(27,91.9),(27,98)]
edge=Polygon(half+[(-x,y) for x,y in reversed(half[1:])])
edge=edge.buffer(-.74).buffer(1.81).buffer(-1.07)
a,b,c,d=edge.bounds
edge=scale(translate(edge,yoff=-b),38/c,98/(d-b),origin=(0,0)).simplify(.005)
edge=scale(edge,1,98/edge.bounds[3],origin=(0,0))
slot=line([(-12.325,94),(12.325,94)],2.35)
board=edge-slot
print('outline',board.bounds,'slot',slot.bounds,'widths',[(i,round((edge&LineString([(-50,i),(50,i)])).length,2)) for i in [5,10,20,24,25,26,27,28]])
def flake(x,y,r,theta):
 parts=[circ(0,0,r*.218)]
 for k in range(6):
  w=max(.55,.143*r)
  ray=[line([(0,0),(0,-r+.3)],w)]
  for z,size in [(.51,.30)]:
   for s in [-1,1]:
    ray.append(line([(0,-r*z),(s*size*r,-(z+size*.71)*r)],w*.91))
  parts.append(rotate(U(ray),k*60+theta,origin=(0,0)))
 return translate(U(parts).buffer(.115).buffer(-.115),x,y)
stars=[(0,21.6,4.2,0),(-6.2,37.45,4.0,12),(6.2,37.45,4.0,-12),(-13.35,53.55,4.3,-10),(0,51.7,4.7,0),(13.35,53.55,4.3,10),(-20.5,70.9,4.6,0),(-7.15,69.35,4.85,12),(7.15,69.35,4.85,-12),(20.5,70.9,4.6,0)]
snow=U([flake(*s) for s in stars]).simplify(.008)
assert snow.distance(edge.boundary)>2.3
cu=board.buffer(-.45)
cuf=cu-snow;cub=cu-snow.buffer(.14)
# Where artwork exposes copper, the finish supplies the metallic colour.
metal=[line(list(edge.buffer(-1.06).exterior.coords),.4)]
white=[]
def star(x,y,r,inner=.46,N=5):
 return Polygon([(x+sin(i*pi/N)*r*(inner if i%2 else 1),y-cos(i*pi/N)*r*(inner if i%2 else 1)) for i in range(2*N)])
metal.append(roundoff(star(0,7.4,5.88,.5),.24))
white.append(roundoff(star(0,7.4,1.45,.38,4),.11))
def bow(X,Y,D):
 return [(X*t,Y+D*(1-t*t)) for t in [i/64 for i in range(-64,65)]]
for idx,(X,Y,D) in enumerate([(10.9,27.2,3.55),(18.2,42.25,3.3),(25.4,58.2,2.7),(32.6,74.3,2.3)]):
 metal.append(line(bow(X,Y,D),.42))
 for i in range(-int(X/2),int(X/2)+1):
  x=1.91*i;y=Y+D*(1-(x/X)**2)-1.12
  white.append(circ(x,y,.29 if i%2 else .42))
 for x in ([0] if idx==0 else [-10.35,10.35] if idx==1 else [-17.45,0,17.45] if idx==2 else [-25,-13,0,13,25]):
  y=Y+D*(1-(x/X)**2)
  r=1.6 if idx!=3 else 1.43
  metal.extend([line([(x,y),(x,y+1.15)],.48),circ(x,y+1.09+r,r)])
  white.append(ring(x,y+1.09+r,r+.57,.26))
  # Each bauble has a small masked highlight.
for s in (-1,1):
 for x,y,l in [(5,24.9,2.4),(12.8,40,4.2),(18.8,55.5,4.8),(27.4,73.4,2.5),(5.84,56.2,4.15),(13.1,71.81,4.85)]:
  def pine(t,h):return (s*(x+.6*t-h*.8),y-.8*t-h*.6)
  white.append(line([pine(0,0),pine(l,0)],.31))
  for k in range(int(l/.91)):
   for m in (-1,1):white.append(line([pine(.91*k,0),pine(.91*k+.75,m*.83)],.3))
# Ribbon with a solid flat foot
label=box(-25.6,82.1,25.6,91.0).buffer(.55)
metal.append(label.boundary.buffer(.24))
greeting=letters('Merry Christmas',47,6.90,86.55)
white.append(greeting)
for s in [-1,1]:
 metal.append(line([(s*27.8,82.95),(s*27.8,90.45),(s*31.7,89.8)],.39))
 metal.append(roundoff(star(s*31.2,86.3,2.54,.38,4),.135))
 for j in range(4):white.append(circ(s*(16.15+2.17*j),94.05,.42 if j in [0,3] else .26))
 white.append(line([(s*7,96.2),(s*20,96.2)],.27))
metal=U(metal)&cu.buffer(-.24)-snow.buffer(.65)
def clean(g,r):
 p=g.buffer(r).buffer(-r*2).buffer(r)
 return U([q for q in polys(p) if q.area>.042]).simplify(.009)
metal=clean(metal-roundoff(star(0,7.4,2.75,.38,4),.16),.106)
silk=clean(U(white)&board.buffer(-.57)-metal.buffer(.25)-snow.buffer(.58),.10)
rng=random.Random(2412)
dots=[]
room=(edge.buffer(-1.9)&box(-36,14,36,80.4))-snow.buffer(1)-silk.buffer(.54)-metal.buffer(.58)
for i in range(2800):
 x=rng.uniform(-35,35);y=rng.uniform(14,80);r=rng.choice([.18,.21,.25,.31,.38])
 if room.contains(circ(x,y,r)) and all((x-a)**2+(y-b)**2>(r+t+1.06)**2 for a,b,t in dots):dots.append((x,y,r))
silk=U([silk]+[circ(*d) for d in dots]).simplify(.009)
mf=metal|snow.buffer(.34)
mb=snow.buffer(.34)
layers={'GTL':cuf,'GBL':cub,'GTS':mf,'GBS':mb,'GTO':silk,'GKO':board}
print('snow:',len(list(polys(snow))),snow.area/board.area,'silk gap',silk.distance(mf),'metal gap',metal.distance(cuf.boundary))
def render(k=12,lit=False):
 size=(80*k,102*k)
 im=Image.new('RGBA',size)
 def paint(g,color):
  m=Image.new('L',size);d=ImageDraw.Draw(m)
  for p in sorted(polys(g),key=lambda p:-p.area):
   for j,r in enumerate(loops(p)):d.polygon([((x+40)*k,(y+2)*k) for x,y in r.coords],fill=0 if j else 255)
  im.paste(color,(0,0,*size),m)
  return m
 paint(board,'#a19e5b' if not lit else '#cfb670')
 paint(board&cu,'#075440' if not lit else '#06382e')
 paint(mf&cuf,'#e9b95f' if not lit else '#c29150')
 paint(silk,'#fffef1' if not lit else '#98b8a8')
 nm=paint(snow,'#ddd4a5' if not lit else '#fffcd4')
 if lit:
  for r,f in [(1.6,.50),(.42,.64)]:
   m=nm.filter(ImageFilter.GaussianBlur(r*k)).point(lambda x:x*f)
   im.paste('#ffda71',(0,0,*size),ImageChops.subtract(m,nm))
 return im
if __name__=='__main__':
 render(20).resize((720,918),Image.Resampling.LANCZOS).save(out/'review.png')

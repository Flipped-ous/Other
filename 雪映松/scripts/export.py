from design import *
from gerbonara import GerberFile
def xy(x,y):
 return f'X{round((x+40)*1000000)}Y{round((100-y)*1000000)}'
def contour(c):
 return [xy(x,y)+('D01*' if i else 'D02*') for i,(x,y) in enumerate(c.coords)]
def gerber(k,g):
 res=['G04 Snowglow R1 / single board / mm*','%FSLAX46Y46*%','%MOMM*%','%ADD10C,0.100*%','%LPD*%','G01*','D10*']
 if k=='GKO':
  for c in loops(g):res+=contour(c)
 else:
  for p in sorted(polys(g),key=lambda p:-p.area):
   res+=['%LPD*%','G36*']+contour(p.exterior)+['G37*']
   if len(p.interiors):
    res+=['%LPC*%']
    for r in p.interiors:res+=['G36*']+contour(r)+['G37*']
 res+=['M02*']
 dest=fab/('Snowglow.'+k)
 dest.write_text('\n'.join(res)+'\n',encoding='ascii')
 parsed=GerberFile.open(dest)
 def reverse(pt):return pt[0]-40,100-pt[1]
 if k=='GKO':
  segments=[LineString([reverse((r.x1,r.y1)),reverse((r.x2,r.y2))]) for r in parsed.objects]
  gg=build_area(U(segments))
  assert len(gg.interiors)==1 and gg.is_valid
 else:
  gg=Polygon();last=True;batch=[]
  for r in parsed.objects:
   assert r.outline[0]==r.outline[-1]
   if r.polarity_dark!=last:
    gg=gg.union(U(batch)) if last else gg.difference(U(batch));last=r.polarity_dark;batch=[]
   p=Polygon([reverse(v) for v in r.outline])
   assert p.is_valid
   batch.append(p)
  gg=gg.union(U(batch)) if last else gg.difference(U(batch))
 delta=g.symmetric_difference(gg).area
 print(k,len(parsed.objects),'readback delta mm2',round(delta,6))
 assert delta<.004
def path(g):
 return ' '.join('M'+' L'.join(f'{x+40:.4f},{y+2:.4f}' for x,y in list(r.coords)[:-1])+' Z' for r in loops(g))
def svg(name,groups):
 h='<svg xmlns="http://www.w3.org/2000/svg" width="80mm" height="102mm" viewBox="0 0 80 102">\n'
 for label,g,fill in groups:
  attr='stroke="#222" stroke-width="0.1"' if fill=='none' else ''
  h+=f'<g id="{label}"><path fill="{fill}" {attr} fill-rule="evenodd" d="{path(g)}"/></g>\n'
 (src/(name+'.svg')).write_text(h+'</svg>',encoding='utf8')
for k,g in layers.items():
 gerber(k,g)
 svg(k,[(k,g,'none' if k=='GKO' else 'black')])
svg('Snowglow',[('Substrate',board,'#aaa268'),('Green',cu,'#08523d'),('Finish',metal,'#edc066'),('Silk',silk,'#fffdf1'),('Light',snow,'#ffe9af')])
dxf=['0','SECTION','2','HEADER','9','$ACADVER','1','AC1015','9','$INSUNITS','70','4','0','ENDSEC','0','SECTION','2','ENTITIES']
for r in loops(board):
 dxf+=['0','LWPOLYLINE','100','AcDbEntity','8','0','100','AcDbPolyline','90',str(len(r.coords)-1),'70','1']
 for x,y in list(r.coords)[:-1]:dxf+=['10',f'{x+40:.5f}','20',f'{100-y:.5f}']
(src/'Edge_mm.dxf').write_text('\n'.join(dxf+['0','ENDSEC','0','EOF'])+'\n')
(src/'图层说明.txt').write_text('''雪映松 R1  |  图形编辑用，制造请用独立 Gerber 包
Snowglow.svg 是彩色分组示意图。GKO 是外形与内槽中心线。Edge_mm.dxf 单位为毫米，导入后核对宽 76、高 98，内槽总长 27、宽 2.35，端部为半圆。
GTL / GBL 为正反面保留的铜，GTS / GBS 黑色表示对应面阻焊开窗，GTO 是白色正面丝印。所有层均为从正面看，底层导入时不要重复镜像。
单层 SVG 同用 80 × 102 mm 画布，板外各留 2 mm。请按画布对齐，不要按每一层的图形边界自动居中。
本版借光显示雪花，雪花无铜、无绿油、无文字，不要挖穿 FR-4。背面避铜比正面每边多 0.14 mm，双面阻焊相对正面避铜图案每边多开 0.34 mm，故雪花细边会显露少量金属。其余空白面有遮光铜。无器件、无钻孔、无电路。
''',encoding='utf-8-sig')
for folder,name in [(fab,'Snowglow_R1_Gerber.zip'),(src,'Snowglow_R1_SVG_DXF.zip')]:
 with zipfile.ZipFile(out/name,'w',zipfile.ZIP_DEFLATED) as z:
  for p in sorted(folder.iterdir()):
   if p.is_file() and p.suffix in ('.GKO','.GBL','.GTL','.GBS','.GTS','.GTO','.svg','.dxf','.txt'):z.write(p,p.name)
 with zipfile.ZipFile(out/name) as z:assert z.testzip() is None;print(z.namelist())
# Check the swept profile during a centered 24 mm insertion, allowing 1.5 mm for crossing the slot.
print('max width through slot',2*(edge&box(-40,-1,40,25.5)).bounds[2])
assert 2*(edge&box(-40,-1,40,25.5)).bounds[2]<24.65
assert 1.6*(1/cos(math.radians(10))+math.tan(math.radians(10)))<2.35
assert len(list(polys(cuf)))==len(list(polys(cub)))==1
assert min(cuf.distance(board.boundary),cub.distance(board.boundary))>.44
assert snow.difference(mf|mb).area==0 and silk.distance(mf)>.20
assert (snow&cub).area<1e-5 and (snow&cuf).area<1e-5
print('OK')

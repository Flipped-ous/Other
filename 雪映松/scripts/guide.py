from design import *
import pymupdf as pdf
from io import BytesIO
dark='#103d34';green='#056352';red='#ac343e';ink='#24443f';grey='#506963'
fonts=['C:/Windows/Fonts/msyh.ttc','C:/Windows/Fonts/msyhbd.ttc','C:/Windows/Fonts/georgia.ttf']
def font(i,size):return ImageFont.truetype(fonts[i],size)
def png(im):
 f=BytesIO();im.save(f,format='PNG');return f.getvalue()
day=render(25,False);night=render(25,True)
pic=Image.new('RGB',(1600,1110),'#f6f2e7');dr=ImageDraw.Draw(pic)
dr.rectangle((800,0,1600,1110),fill='#092824')
for i,im in enumerate([day,night]):
 tile=im.resize((712,908),Image.Resampling.LANCZOS);x=44+800*i
 pic.paste('#00140e',(x+3,120,x+715,1028),tile.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda v:v*.30))
 pic.paste(tile,(x,105),tile)
 col=['#175e51','#f2d89c'][i]
 dr.text((400+i*800,67),['正面  /  沉金示意','背光  /  透光示意'][i],font=font(1,32),fill=col,anchor='mm')
 dr.text((400+i*800,1053),['绿油 · 白色丝印 · 76 × 98 mm','外部光源照向背面 · 无需通电'][i],font=font(0,25),fill=col,anchor='mm')
pic.resize((1200,833),Image.Resampling.LANCZOS).save(out/'Snowglow_R1.png')

mm=72/25.4
doc=pdf.open()
def R(x,y,w,h):return pdf.Rect(x*mm,y*mm,(x+w)*mm,(y+h)*mm)
def C(s):return tuple(v/255 for v in bytes.fromhex(s[1:]))
def pt(x,y):return (x*mm,y*mm)
def rect(x,y,w,h,c):p.draw_rect(R(x,y,w,h),color=None,fill=C(c))
def t(x,y,s,size=10,c=ink,b=0):
 p.insert_text(pt(x,y),s,fontsize=size,fontname='ms'+str(b),fontfile=fonts[b],color=C(c))
def ln(a,b,c=ink,w=.28):p.draw_line(pt(*a),pt(*b),color=C(c),width=mm*w)
def tag(x,y,s):t(x,y,s,12.2,dark,1)
def first(title,n):
 global p
 p=doc.new_page(width=210*mm,height=297*mm)
 t(14,14,'雪映松    /    SNOWGLOW    R1                          免焊透光 PCB    ·    手机支架',9,green,1)
 t(181,14,'0'+str(n)+'  /  02',9,green,1)
 t(13.6,27,title,21,dark,1)
 ln((14,280),(196,280),'#b7c9bf')
 t(14,287,'结构参考  ·  抖音 @半度  /  作品 7720956844861486330     ｜     独立绘制，首版待实物验证',8.5,grey)
 p.insert_link({'kind':pdf.LINK_URI,'from':R(14,281,112,9),'uri':'https://www.douyin.com/note/7720956844861486330'})
def shape(x,y,g,color,fill=False,w=.15):
 sh=p.new_shape()
 for r in loops(g): sh.draw_polyline([pt(x+a,y+b) for a,b in r.coords])
 sh.finish(width=w*mm,color=None if fill else C(color),fill=C(color) if fill else None,even_odd=True)
 sh.commit()
first('先剪两片，试装手机支架',1)
t(14,36,'A4 纵向打印，选择「实际大小 / 100%」。用直尺核对下方标尺，再沿深色实线裁切。',10)
for i,x in enumerate([57,153]):
 y=46
 shape(x,y,board,'#fbf9f2',True);shape(x,y,metal,'#cba052',True)
 shape(x,y,snow,'#ceded5',True);shape(x,y,greeting,green,True)
 shape(x,y,board,'#102925',False,.18)
 t(x-16,151,['A    立板  /  树尖朝上','B    底板  /  树尖朝前'][i],9.5,green,1)
ln((14,162),(64,162))
for i in range(11):ln((14+5*i,162),(14+5*i,159 if i%2==0 else 160.5))
t(68,163,'50 mm',9,ink,1)
t(100,163,'只切外轮廓和底部横槽。雪花保留板材。',9.5,red,1)
ln((14,170),(196,170),'#aec6bb')
tag(14,180,'装配侧视图')
def poly(pts,c):
 sh=p.new_shape();sh.draw_polyline([pt(*q) for q in pts]);sh.finish(fill=C(c),color=None,closePath=True);sh.commit()
ln((13,256),(94,256),'#7e9990',.45)
# Draw front at the left, with the back board reclining to the right.
def stick(x,y,L,h,deg,c):
 a=math.radians(deg);dx,dy=cos(a),sin(a)
 poly([(x+dx*b-dy*f,y+dy*b+dx*f) for b,f in [(0,-h/2),(L,-h/2),(L,h/2),(0,h/2)]],c)
stick(43,255.9,52,1.6,-80,dark)
stick(30.5,253.05,52,1.22,2.6,'#bd8030')
stick(40.4,252.6,67,5.05,-80,'#adc8be')
stick(35.3,252.3,2.3,2.2,2.6,red)
ln((36,251),(23,243),red)
t(14,240,'防滑挡条',8.6,red,1)
t(14,199,'手机',9,grey);ln((23,198),(48,202),grey)
t(62,213,'A  后仰约 10°',9,green,1);ln((60,212),(52.6,211),green)
t(62,249,'B  底板',9,'#966022',1);ln((69,250),(69,254),'#966022')
t(14,264,'前方',8.5,grey);t(77,264,'后方',8.5,grey)
t(14,272,'角度仅作试拼起点，侧视图不按比例。',8,grey)
for j,(s,a,b) in enumerate([
 ('01   先试纸样','把纸样贴在约 1.6 mm 厚的硬卡板上，','每片切出一个 27 × 2.35 mm 的圆头槽。'),
 ('02   从背后穿入','A 平底着桌。B 图案朝上，从 A 背面穿入','树尖，让它在正面露出约 24 mm。'),
 ('03   固定角度','让 B 的宽底边落桌，A 稍向后仰。先用','胶带固定背侧接缝，检查左右是否摇晃。'),
 ('04   防滑和承重','按手机带壳厚度定位挡条，留约 1 mm','余量。先用等重物试稳，勿直接放真机。')]):
 y=180+j*25
 t(103,y,s,11.1,green,1);t(103,y+7,a,9.3);t(103,y+13,b,9.3)
first('打样前，先看这三个位置',2)
p.insert_image(R(14,34,182,126.27),stream=png(pic))
t(14,166,'效果图仅示意。实际明暗、色偏和边缘漏光取决于板材、加工和光源。',8.7,grey)
for x,title,rows in [(14,'01    雪花透光',['10 片雪花正反面都去铜、','开阻焊窗，基材完整保留。','周围覆铜遮光，避免整片泛黄。']),(78,'02    金属装饰',['星星、描边和挂球露铜。','沉金呈金色，喷锡偏银色。','下方用绿色底配白字。']),(142,'03    平底横槽',['槽中心距底边 4 mm。','两端半圆，槽底余 2.825 mm。','不要把内槽做成电镀孔。'])]:
 t(x,177,title,10.3,green,1)
 for j,r in enumerate(rows):t(x,184+j*5.5,r,8.45)
ln((14,201),(196,201),'#b6c9bd')
tag(14,211,'嘉立创打样参数')
for i,(a,b) in enumerate([
 ('上传','只上传 Snowglow_R1_Gerber.zip。单款单板，76 × 98 mm，每套取两片相同的板。'),
 ('工艺','双层 FR-4，板厚 1.6 mm，外层铜厚 1 oz，双面绿油，正面白字。优先沉金，可选喷锡。'),
 ('审核','检查 GKO 的一条外框和一条内槽。无钻孔、无焊接、无需贴片。工艺编号尽量放背面边角。'),
 ('备注','请保留双面雪花无铜区及阻焊开窗，不补油、不加铜、不铣穿。底部横槽按外形层铣通。'),
 ('试装','手机接触处贴软垫和防滑挡条。按试拼角度在背侧点胶，完全固化后再测试防滑和承重。')]):
 y=220+i*8.1;t(14,y,a,9.05,green,1);t(30,y,b,8.95)
rect(14,259,182,17,'#f6f1e5')
t(17,265.5,'先向板厂确认基材是否透光，以及无铜区域能否保留阻焊开窗。普通 FR-4 可能透出黄绿色。',8.85,'#754920',1)
t(17,272,'对着窗光或冷光台灯测试。手机会遮住部分图案，取下手机后观赏效果更完整。',8.85,'#754920')
doc.set_metadata({'title':'雪映松 Snowglow R1 | 装配与打样指南','subject':'免焊透光 PCB 手机支架'})
doc.subset_fonts()
dest=out/'Snowglow_R1_A4.pdf'
doc.save(dest,garbage=4,deflate=True)
doc.close()
with pdf.open(dest) as doc:
 print([len(p.get_text()) for p in doc])
 for p in doc:
  print([l for b in p.get_text('dict')['blocks'] if b['type']==0 for l in b['lines'] if l['bbox'][2]>199*mm][:1])
  assert '雪花' in p.get_text()

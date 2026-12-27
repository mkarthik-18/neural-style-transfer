"""Create original procedural sample images for the demo; no external assets."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import random, math

ROOT=Path(__file__).resolve().parent.parent/"web"/"samples"
ROOT.mkdir(parents=True,exist_ok=True)
rng=random.Random(2026)
W,H=800,570
# Stylized mountain lake: intentionally an original illustration, not a photograph.
img=Image.new("RGB",(W,H))
d=ImageDraw.Draw(img)
for y in range(H):
    t=y/(H-1)
    a=(45,77,105); b=(240,185,135)
    d.line((0,y,W,y),fill=tuple(round(a[i]*(1-t)+b[i]*t) for i in range(3)))
d.ellipse((575,65,685,175),fill=(255,224,168))
d.polygon([(0,330),(135,150),(204,234),(282,106),(350,218),(408,135),(540,302),(655,178),(800,316),(800,430),(0,430)],fill=(69,94,117))
d.polygon([(191,224),(282,106),(341,203),(288,183),(261,195),(244,174)], fill=(230,229,215))
d.polygon([(0,356),(113,251),(208,328),(325,246),(425,352),(559,252),(690,342),(800,265),(800,570),(0,570)],fill=(40,78,86))
for y in range(370,H):
    t=(y-370)/(H-370)
    d.line((0,y,W,y),fill=tuple(int(x*(1-t)+z*t) for x,z in zip((75,132,134),(21,60,68))))
for i in range(240):
    y=rng.randrange(380,H); x=rng.randrange(W); length=rng.randrange(12,100)
    tint=rng.choice([(103,158,148),(69,119,124),(188,162,134),(36,87,94)])
    d.line((x,y,min(W,x+length),y),fill=tint,width=rng.randrange(1,3))
# silhouettes along foreground
for x,base in [(28,555),(79,570),(131,562),(735,566),(782,570)]:
    h=rng.randrange(85,150)
    d.rectangle((x-3,base-h,x+3,base),fill=(15,42,42))
    for k in range(5):
        y=base-h+k*(h//6)
        span=(k+1)*10
        d.polygon([(x,y-18),(x-span,y+26),(x+span,y+26)],fill=(16,43,42))
img.save(ROOT/"mountain-lake.jpg",quality=90,optimize=True)
# Painted color field: textured curved marks from a reproducible random seed.
img=Image.new("RGB",(640,570),(25,33,56)); d=ImageDraw.Draw(img)
palette=[(230,175,67),(236,112,91),(45,117,130),(75,84,152),(205,213,178),(133,60,112),(20,46,76)]
for i in range(900):
    x=rng.randrange(-50,690);y=rng.randrange(-50,620)
    color=palette[((x//95+y//81)+rng.randrange(3))%len(palette)]
    theta=0.7*math.sin(x/95)+0.9*math.cos(y/110)
    length=rng.randrange(25,105)
    pts=[(x,y),(x+length*.5,y+length*.5*math.sin(theta)),(x+length,y+length*math.sin(theta+0.3))]
    d.line(pts,fill=color,width=rng.randrange(4,14),joint="curve")
    d.line([(pts[0][0],pts[0][1]+2),(pts[2][0],pts[2][1]+2)],fill=tuple(max(0,q-25) for q in color),width=1)
img.save(ROOT/"painted-current.jpg",quality=88,optimize=True)

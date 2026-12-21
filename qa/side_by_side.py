"""Live crop above, our render below, same scale. usage: side_by_side.py <out.png> then rows of: ref.jpg x0 y0 x1 y1 scale  render.png X0 Y0   (scale = 1080-space px per reference px; X0,Y0 = same corner in the render)"""
import sys; from PIL import Image, ImageDraw
a=sys.argv[2:]; W=1000; ims=[]
for i in range(0,len(a),9):
    r,x0,y0,x1,y1,s,p,X,Y=a[i:i+9]; x0,y0,x1,y1,X,Y=map(int,(x0,y0,x1,y1,X,Y)); s=float(s); w,h=x1-x0,y1-y0
    A=Image.open(r).convert('RGB').crop((x0,y0,x1,y1)); B=Image.open(p).convert('RGB').crop((X,Y,X+int(w*s),Y+int(h*s))); k=W/w/1.0
    for im,t in ((A,'LIVE'),(B,'OURS')):
        im=im.resize((W,int(h*W/w))); ImageDraw.Draw(im).text((W-40,4),t,fill='red'); ims.append(im)
H=sum(i.height+4 for i in ims); o=Image.new('RGB',(W,H),'red'); y=0
for i in ims: o.paste(i,(0,y)); y+=i.height+4
o.save(sys.argv[1]); print(o.size)

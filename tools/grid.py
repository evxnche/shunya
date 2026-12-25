# numbered look at big pictures with a 10% ruler, so crop boxes can be read off. usage: grid.py out.jpg cols cell file...
import sys; from PIL import Image,ImageDraw; Image.MAX_IMAGE_PIXELS=None
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); F=sys.argv[4:]; T=[]
for f in F:
    im=Image.open(f); im.draft("RGB",(w*2,w*2)); im=im.convert("RGB"); im.thumbnail((w,w)); d=ImageDraw.Draw(im)
    for k in range(1,10):
        x,y=im.width*k//10,im.height*k//10; col=(255,0,120) if k==5 else (0,255,120)
        d.line([x,0,x,10],fill=col,width=2); d.line([0,y,10,y],fill=col,width=2); d.text((x+2,0),str(k),fill=(255,255,0)); d.text((2,y+1),str(k),fill=(255,255,0))
    T.append((f.split("/")[-1],im))
r=(len(T)+c-1)//c; hs=[max(i.height for _,i in T[k*c:k*c+c])+16 for k in range(r)]; S=Image.new("RGB",(c*w,sum(hs)),(20,20,26)); d=ImageDraw.Draw(S)
for i,(n,im) in enumerate(T): X,Y=(i%c)*w,sum(hs[:i//c]); S.paste(im,(X,Y+14)); d.text((X+4,Y+1),n,fill=(255,230,150))
S.save(o,quality=86); print(S.size)

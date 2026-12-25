# cut-outs on lime, to check their edges. usage: lookart.py out.jpg name ...
import sys; from PIL import Image,ImageDraw
N=sys.argv[2:]; C=7; w=280; R=(len(N)+C-1)//C; S=Image.new("RGB",(C*w,R*w),(198,255,46)); d=ImageDraw.Draw(S)
for i,n in enumerate(N): im=Image.open(f"art/{n}.webp").convert("RGBA"); im.thumbnail((w-10,w-20)); S.paste(im,((i%C)*w+5,(i//C)*w+14),im); d.text(((i%C)*w+4,(i//C)*w+1),n,fill=(255,0,100))
S.save(sys.argv[1],quality=88)

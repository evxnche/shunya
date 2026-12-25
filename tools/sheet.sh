#!/bin/bash
# contact sheet of a stills folder: sheet.sh folder out.jpg [cols] [cell width]
.venv/bin/python - "$@" <<'P'
import sys,glob; from PIL import Image,ImageDraw
d,o=sys.argv[1:3]; c=int(sys.argv[3]) if len(sys.argv)>3 else 3; w=int(sys.argv[4]) if len(sys.argv)>4 else 660; F=sorted(glob.glob(d+"/*.jpg")); h=w*9//16; S=Image.new("RGB",(c*w,((len(F)+c-1)//c)*h))
for i,f in enumerate(F): S.paste(Image.open(f).resize((w-4,h-4),Image.LANCZOS),((i%c)*w,(i//c)*h)); ImageDraw.Draw(S).text(((i%c)*w+w-60,(i//c)*h+4),f[-10:-4],fill=(255,255,255))
S.save(o,quality=86)
P

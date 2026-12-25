"""Pieces that need more than a plain cut-out: the rocket and its man apart, library floors, palm leaf, stone zero, landscapes, the garland."""
import sys,numpy as np,cv2,math,random; from PIL import Image,ImageDraw,ImageFilter; Image.MAX_IMAGE_PIXELS=None
big=lambda i:Image.open(f"originals/big/{i}.jpg").convert("RGB")
def crop(im,b): w,h=im.size; return im.crop((int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h)))
def poly(H,W,P): m=np.zeros((H*2,W*2),np.uint8); cv2.fillPoly(m,[np.array(P,np.float32).__mul__(2).astype(np.int32)],255); return cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def out(a,m,n):
    ys,xs=np.where(m>.05); x0,x1,y0,y1=max(xs.min()-6,0),xs.max()+7,max(ys.min()-6,0),ys.max()+7; Image.fromarray(np.dstack([a,(np.clip(m,0,1)*255).astype(np.uint8)])[y0:y1,x0:x1],"RGBA").save(f"art/{n}.webp",quality=94,method=3); print(n,x1-x0,y1-y0,"from",x0,y0)
def rocket():
    a=np.array(Image.open("originals/rm_full.png").convert("RGB")); m=np.load("originals/rm_mask.npy"); H,W=m.shape
    tur=poly(H,W,[(1284,50),(1300,46),(1346,60),(1402,108),(1438,160),(1448,262),(1412,287),(1380,270),(1330,240),(1316,150),(1298,105)])
    pole=poly(H,W,[(0,767),(160,762),(290,748),(500,730),(700,708),(920,686),(1100,672),(1100,706),(920,722),(700,742),(500,767),(290,783),(160,797),(0,801)]); tube=poly(H,W,[(1088,672),(1200,657),(1352,638),(1362,655),(1366,700),(1360,714),(1230,730),(1098,744),(1092,715)])
    rk=np.maximum(pole*(m>.3),tube); rk=cv2.GaussianBlur(rk,(0,0),.7); out(a,rk,"rocket")
    keep=np.maximum(m,tur); hole=cv2.dilate((np.maximum(pole,tube)>.2).astype(np.uint8),np.ones((9,9),np.uint8)); behind=np.maximum.reduce([poly(H,W,[(918,640),(1000,640),(986,760),(914,760)]),poly(H,W,[(110,735),(230,735),(330,800),(195,802),(190,760)]),poly(H,W,[(690,690),(764,690),(724,772),(664,772)])]); hand=poly(H,W,[(1354,600),(1395,600),(1395,722),(1366,722)])
    b=cv2.inpaint(a[:,:,::-1].copy(),hole*(behind>.3).astype(np.uint8),7,cv2.INPAINT_TELEA)[:,:,::-1]; k=keep*(1-hole); k=np.maximum(k,behind*keep*hole); k=np.maximum(k,hand*keep); out(b,cv2.GaussianBlur(k.astype(np.float32),(0,0),.8),"man")
def floors():
    F=[(137476,(.075,.94),.56),(137890,(.06,.93),.50),(314436,(.075,.925),.575),(137662,(.10,.93),.555),(314443,(.14,.85),.262),(137626,(.05,.77),.40),(314434,(.10,.95),.53),(137542,(.06,.97),.40),(314443,(.20,.76),.635)]
    for i,(n,(x0,x1),y) in enumerate(F): im=big(n); w,h=im.size; bw=(x1-x0)*w; im.crop((int(x0*w),int(y*h),int(x1*w),int(y*h+bw*.3))).resize((1200,360),Image.LANCZOS).save(f"art/floor{i}.jpg",quality=92)
    r=crop(big(137476),(.085,.335,.93,.545)); a=np.array(r); hsv=cv2.cvtColor(a,cv2.COLOR_RGB2HSV); H,W=a.shape[:2]; sky=((hsv[:,:,0]>98)&(hsv[:,:,0]<125)&(hsv[:,:,1]>95)&(hsv[:,:,2]<190)).astype(np.uint8); gold=np.zeros_like(sky); gold[:int(.13*H)]=1; s=cv2.morphologyEx(sky,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); s=cv2.morphologyEx(s,cv2.MORPH_OPEN,np.ones((7,7),np.uint8)); c,l,st,_=cv2.connectedComponentsWithStats(s); big_=np.isin(l,1+np.where(st[1:,4]>.01*H*W)[0]); m=1-big_.astype(np.float32); m*=poly(H,W,[(.155*W,H),(.155*W,.72*H),(.14*W,.55*H),(.15*W,.30*H),(.2*W,.02*H),(.27*W,.02*H),(.34*W,.3*H),(.42*W,.0),(.58*W,.0),(.66*W,.3*H),(.68*W,.02*H),(.76*W,.02*H),(.82*W,.3*H),(.83*W,.55*H),(.815*W,.72*H),(.815*W,H)])
    c,l,st,_=cv2.connectedComponentsWithStats((m>.5).astype(np.uint8)); m=(l==1+st[1:,4].argmax()).astype(np.float32); out(a,cv2.GaussianBlur(m,(0,0),1.2),"roof")
def lands():
    t=big(170864); w,h=t.size; t.crop((40,int(.176*h),w-40,int(.176*h)+int((w-80)*9/16))).resize((1920,1080),Image.LANCZOS).save("art/land.jpg",quality=93)
    p=big(107357); w,h=p.size; p.crop((int(.05*w),int(.105*h),int(.945*w),int(.105*h)+int(.895*w*9/16))).resize((1920,1080),Image.LANCZOS).save("art/monsoon.jpg",quality=93)
def stone():
    g=Image.open("originals/wm/gwalior.jpg").convert("RGB").crop((4010+384,0,5016,770)); a=np.array(g)[:,:,::-1]; a=cv2.resize(a,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); a=cv2.bilateralFilter(a,7,18,5); Image.fromarray(a[:,:,::-1]).save("art/stone.jpg",quality=92); print("stone",a.shape)
def leaf():
    L=crop(big(314480),(.008,.09,.985,.44)); a=np.array(L.resize((2400,int(2400*L.height/L.width)))).astype(np.float32); H,W=a.shape[:2]; base=np.percentile(a,62,axis=1,keepdims=True); base=cv2.GaussianBlur(base.repeat(W,1),(0,0),2); lum=a.mean(2,keepdims=True); hi=a-cv2.GaussianBlur(a,(0,0),18); hi=np.clip(hi,-10,16); wob=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(H,W)).astype(np.float32),(0,0),40); wob/=np.abs(wob).max(); r=base+hi*.55+wob[:,:,None]*16; yy=np.linspace(-1,1,H)[:,None,None]; r*=1-.22*np.abs(yy)**3; im=Image.fromarray(np.clip(r*1.12,0,255).astype(np.uint8)); im.save("originals/leaf_flat.png")
    m=Image.new("L",(W,H),0); d=ImageDraw.Draw(m); rnd=random.Random(4); top=[(x,6+3*math.sin(x*.004)+rnd.random()*3) for x in range(0,W+1,40)]; bot=[(x,H-7+3*math.sin(x*.005+1)-rnd.random()*3) for x in range(W,-1,-40)]; d.polygon(top+bot,fill=255); [d.ellipse([W*f-15,H/2-15,W*f+15,H/2+15],fill=0) for f in(.09,.91)]; im.putalpha(m); im.save("art/leaf.webp",quality=93); print("leaf",im.size)
def tidy():
    k=Image.open("art/monkey.webp"); a=np.array(k); m=np.zeros(a.shape[:2],np.uint8); cv2.circle(m,(104,414),44,1,-1); a[:,:,:3]=cv2.inpaint(a[:,:,:3].copy(),m,9,cv2.INPAINT_TELEA); Image.fromarray(a).save("art/monkey.webp",quality=93)
    d=np.array(Image.open("art/deer.webp")); al=d[:,:,3]; c,l,st,_=cv2.connectedComponentsWithStats((al<128).astype(np.uint8),connectivity=4)
    for i in range(1,c):
        if st[i,4]<900: al[cv2.dilate((l==i).astype(np.uint8),np.ones((3,3)))>0]=255
    Image.fromarray(d).save("art/deer.webp",quality=93); f=Image.open("art/falcon.webp"); f.crop((0,0,f.width,f.height-16)).save("art/falcon.webp",quality=93)
def garland():
    c=Image.open("art/calc_raw.png").convert("RGBA"); E=[[242.9,712.7],[168.7,411.9],[1183.8,268.4],[1303.7,544.1]]; F={k:Image.open(f"art/fl_{k}.webp").convert("RGBA") for k in("orange","pink","yellow")}; rnd=random.Random(7); pts=[]
    for i in range(3):
        (x0,y0),(x1,y1)=E[i],E[i+1]; n=int(math.hypot(x1-x0,y1-y0)/40)
        for k in range(n+1): u=k/n; pts.append((x0+(x1-x0)*u,y0+(y1-y0)*u+(16*math.sin(math.pi*u) if i==1 else 0),"pink" if k in(0,n) else "yellow" if k%4==2 else "orange",1.28 if k in(0,n) else 1))
    for (ex,ey) in (E[0],E[3]):
        for k in range(1,5): pts.append((ex+3*k,ey+34*k,"yellow" if k==4 else "pink" if k==3 else "orange",.92))
    sh=Image.new("RGBA",c.size,(0,0,0,0))
    for x,y,k,s in pts: d=int(86*s); ImageDraw.Draw(sh).ellipse([x-d/2+10,y-d/2+20,x+d/2+10,y+d/2+20],fill=(20,8,30,150))
    al=c.split()[3]; sh=sh.filter(ImageFilter.GaussianBlur(9)); sh.putalpha(Image.fromarray((np.array(sh.split()[3])*(np.array(al)/255.)).astype(np.uint8))); c=Image.alpha_composite(c,sh); order=pts[:]; rnd.shuffle(order)
    for x,y,k,s in order: d=int(92*s*(.94+.12*rnd.random())); f=F[k].resize((d,d),Image.LANCZOS).rotate(rnd.random()*360,resample=Image.BICUBIC); c.alpha_composite(f,(int(x-d/2),int(y-d/2)))
    b=c.getbbox(); print("calc box",b); c.crop(b).save("art/calc.webp",quality=94)
for f in (sys.argv[1:] or ["rocket","floors","lands","stone","leaf","tidy","garland"]): globals()[f]()

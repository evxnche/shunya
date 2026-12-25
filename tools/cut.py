"""Cuts figures out of the paintings. usage: cut.py name name ...   (no names: all)"""
import sys,os,numpy as np,cv2
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
from rembg import remove,new_session
B="originals/big/%s.jpg"; W="originals/wm/%s.jpg"
#  name: (file, box as fractions, longest side, keep parts at least this share of the biggest)
J={ "singh":(B%314502,(.012,.02,.985,.984),1500,.5),
 "el1":(B%144694,(.13,.04,.76,.97),1300,.3), "el2":(B%162428,(.0,.0,1,.95),1300,.3), "el3":(B%314445,(.18,.05,.95,.97),1300,.3),
 "horse1":(B%314469,(.24,.27,.80,.80),1200,.3), "horse2":(B%162524,(.0,.03,1,.99),1200,.3), "horse3":(B%146191,(.06,.26,.86,.93),1200,.3),
 "falcon":(B%170834,(.22,.17,.74,.895),1200,.3), "prince":(B%170786,(.03,.02,.97,.975),1200,.3), "king":(B%170878,(.08,.14,.92,.84),1200,.3),
 "soldier":(W%"tipusoldier",(.07,.02,.93,.98),1300,.2), "rocketman":(W%"rocketman",(.03,.10,.965,.88),1500,.1),
 "sitar1":(B%98646,(.18,.08,.88,.96),1300,.3),"sitar2":(B%98656,(.2,.02,.9,.98),1300,.3),"sar1":(B%98638,(.2,.02,.8,.97),1300,.3),"sar2":(B%98682,(.2,.06,.9,.93),1300,.3),"sar3":(B%98695,(.15,.08,.85,.95),1300,.3),"sar4":(B%98696,(.15,.03,.85,.95),1300,.3),"taus":(B%98665,(.05,.02,.95,.98),1300,.3),
 "donkey":(B%137588,(.05,.57,.78,.94),1100,.3), "lion":(B%137564,(.27,.69,.70,.975),1000,.3), "monkey":(B%137564,(.03,.745,.27,.96),700,.3),
 "deer":(B%170864,(.12,.52,.40,.79),800,.3), "todi":(B%170864,(.40,.33,.82,.74),1100,.3), "peacock":(B%107357,(.62,.17,.96,.45),1000,.3), "seal":(B%147416,(.20,.27,.78,.89),1100,.5) }
S=new_session("isnet-general-use")
def cut(n):
    f,b,big,solid=J[n]; im=Image.open(f).convert("RGB"); w,h=im.size; im=im.crop((int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h))); k=min(1,big/max(im.size)); im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
    m=np.array(remove(im,session=S,only_mask=True)).astype(np.float32)/255; m=np.clip((m-.35)/.4,0,1); c,l,st,_=cv2.connectedComponentsWithStats((m>.5).astype(np.uint8))
    if c>1: a=st[1:,4]; m*=cv2.dilate(np.isin(l,1+np.where(a>a.max()*solid)[0]).astype(np.uint8),np.ones((5,5)))
    m=cv2.GaussianBlur(m,(0,0),.8); ys,xs=np.where(m>.05); x0,x1,y0,y1=max(xs.min()-6,0),xs.max()+7,max(ys.min()-6,0),ys.max()+7
    Image.fromarray(np.dstack([np.array(im),(m*255).astype(np.uint8)])[y0:y1,x0:x1],"RGBA").save(f"art/{n}.webp",quality=93,method=3)
if __name__=="__main__":
    for n in sys.argv[1:] or J: cut(n); print(n,Image.open(f"art/{n}.webp").size,flush=True)

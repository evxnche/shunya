"""Both cutters together, inside the hand-drawn outline: used where each misses a different part."""
import sys,numpy as np,cv2; from PIL import Image; from rembg import remove,new_session; import cut2
S=new_session("isnet-general-use")
def run(n):
    f,b,big,poly,spots=cut2.J[n]; im=Image.open(f).convert("RGB"); w,h=im.size; im=im.crop((int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h))); k=min(1,big/max(im.size)); im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS); W,H=im.size; a=np.array(im)
    m=np.array(remove(im,session=S,only_mask=True)).astype(np.float32)/255; m=np.clip((m-.3)/.4,0,1); z=np.zeros((H,W),np.uint8); P=np.array([[int(x*W),int(y*H)] for x,y in poly],np.int32); cv2.fillPoly(z,[P],1); z=cv2.dilate(z,np.ones((41,41))); m*=z
    s=cv2.resize(a[:,:,::-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); hh,ww=s.shape[:2]; g=np.where(cv2.resize(z,(ww,hh))>0,cv2.GC_PR_BGD,cv2.GC_BGD).astype(np.uint8); r=cv2.resize(m,(ww,hh)); g[r>.5]=cv2.GC_PR_FGD; g[cv2.erode((r>.9).astype(np.uint8),np.ones((7,7)))>0]=cv2.GC_FGD
    for x,y,q in spots: cv2.circle(g,(int(x*ww),int(y*hh)),max(3,int(q*max(ww,hh)*.6)),cv2.GC_FGD,-1)
    cv2.grabCut(s,g,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK); q=((g==1)|(g==3)).astype(np.uint8); q=np.maximum(q,(r>.5).astype(np.uint8)); q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); c,l,st,_=cv2.connectedComponentsWithStats(q); q=(l==1+st[1:,4].argmax()).astype(np.uint8); c,l,st,_=cv2.connectedComponentsWithStats(1-q,connectivity=4)
    for i in range(1,c):
        if st[i,4]<.004*hh*ww and i!=l[0,0]: q[l==i]=1
    M=cv2.resize(q.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); M=np.clip((cv2.GaussianBlur(M,(0,0),2.2)-.42)/.2,0,1); ys,xs=np.where(M>.05); x0,x1,y0,y1=max(xs.min()-6,0),xs.max()+7,max(ys.min()-6,0),ys.max()+7
    Image.fromarray(np.dstack([a,(M*255).astype(np.uint8)])[y0:y1,x0:x1],"RGBA").save(f"art/{n}.webp",quality=93,method=3)
for n in sys.argv[1:]: run(n)

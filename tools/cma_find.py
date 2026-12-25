# keyword search over the saved museum list, then a labelled contact sheet. usage: cma_find.py name "regex" [max]
import json,re,sys,os,urllib.request,concurrent.futures as cf
from PIL import Image,ImageDraw
name,rx,mx=sys.argv[1],re.compile(sys.argv[2],re.I),int(sys.argv[3]) if len(sys.argv)>3 else 30
D=[x for x in json.load(open("originals/cma.json")) if x.get("images") and x["images"].get("web")]
def score(x): return (3 if rx.search(x["title"] or "") else 0)+(1 if rx.search(x.get("description") or "") else 0)
H=sorted([x for x in D if score(x)],key=lambda x:-score(x))[:mx]
def get(x):
    p=f"originals/cma/{x['id']}.jpg"
    if not os.path.exists(p):
        try: open(p,"wb").write(urllib.request.urlopen(urllib.request.Request(x["images"]["web"]["url"],headers={"User-Agent":"Mozilla/5.0"}),timeout=25).read())
        except Exception as e: return None
    return p
with cf.ThreadPoolExecutor(12) as ex: P=list(ex.map(get,H))
C=8; W=250; R=(len(H)+C-1)//C; S=Image.new("RGB",(C*W,R*(W+26)),(20,20,26)); d=ImageDraw.Draw(S)
for i,(x,p) in enumerate(zip(H,P)):
    X,Y=(i%C)*W,(i//C)*(W+26)
    try: im=Image.open(p).convert("RGB"); im.thumbnail((W-6,W-6)); S.paste(im,(X+3,Y+3))
    except Exception: pass
    d.text((X+4,Y+W),f"{x['id']} {x['title'][:30]}",fill=(255,230,150))
S.save(f"originals/sheet_{name}.jpg",quality=85); print(name,len(H))

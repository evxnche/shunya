# print-size versions of chosen works. usage: cma_print.py id id ...
import json,sys,os,urllib.request,concurrent.futures as cf
from PIL import Image
D={x["id"]:x for x in json.load(open("originals/cma.json"))}; os.makedirs("originals/big",exist_ok=True)
def g(i):
    p=f"originals/big/{i}.jpg"
    if not os.path.exists(p):
        u=(D[i]["images"].get("print") or D[i]["images"]["web"])["url"]
        try: open(p,"wb").write(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=50).read())
        except Exception as e: return i,str(e),""
    x=D[i]; return i,Image.open(p).size,f"{x['title'][:70]} | {x['creation_date']} | {(x.get('culture') or [''])[0][:50]} | {(x.get('description') or '')[:170]}"
with cf.ThreadPoolExecutor(10) as ex:
    for r in ex.map(g,map(int,sys.argv[1:])): print(*r)

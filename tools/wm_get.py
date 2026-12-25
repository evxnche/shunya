# fetch Commons files by exact title. usage: wm_get.py name=File title [name=title ...]
import sys,json,time,urllib.request,urllib.parse,concurrent.futures as cf
UA={"User-Agent":"generic-research-client/1.0"}
def g(a):
    n,t=a.split("=",1); u="https://commons.wikimedia.org/wiki/Special:FilePath/"+urllib.parse.quote(t)
    for k in range(5):
        try: b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read(); open(f"originals/wm/{n}.jpg","wb").write(b); return n,len(b)
        except Exception as e: err=e; time.sleep(2+k*2)
    return n,str(err)
with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(g,sys.argv[1:]): print(*r)

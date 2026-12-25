# waits out the pause Commons asked for (retry-after 600), then takes the Ellora prints one by one
import json,time,urllib.request,os
time.sleep(630); d=json.load(open("wm_urls.json")); P={p["title"]:p["imageinfo"][0] for p in d["query"]["pages"].values()}
for n in ("16","12","15","13","11","14"):
    u=P[f"File:Oriental Scenery Part 6 Fig {n}.jpg"]["url"].split("?")[0]
    try: b=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"generic-research-client/1.0"}),timeout=40).read(); open(f"wm/ell{n}.jpg","wb").write(b); print("ok",n,len(b),flush=True)
    except Exception as e: print("no",n,e,flush=True); break
    time.sleep(12)

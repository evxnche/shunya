# search Commons, a few queries at once, with retries. usage: commons.py "query" "query" ...
import sys,json,re,time,urllib.request,urllib.parse,concurrent.futures as cf
def q(s):
    u="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode({"action":"query","generator":"search","gsrsearch":s,"gsrnamespace":6,"gsrlimit":12,"prop":"imageinfo","iiprop":"url|size|extmetadata","iiextmetadatafilter":"LicenseShortName|DateTimeOriginal|Artist","format":"json"})
    for k in range(6):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"generic-research-client/1.0"}),timeout=12))
            if "error" not in d: break
        except Exception as e: d={}
        time.sleep(1.5+k)
    o=[f"== {s}"]
    for p in d.get("query",{}).get("pages",{}).values():
        i=p["imageinfo"][0]; m=i.get("extmetadata",{}); g=lambda k: re.sub("<[^>]+>","",m.get(k,{}).get("value",""))[:50].strip()
        o.append(" | ".join([p["title"],f"{i['width']}x{i['height']}",g("LicenseShortName"),g("Artist"),g("DateTimeOriginal")]))
    return "\n".join(o)
with cf.ThreadPoolExecutor(3) as ex: print("\n".join(ex.map(q,sys.argv[1:])))

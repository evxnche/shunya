import json,urllib.request,urllib.parse
out=[];skip=0
while True:
    q=urllib.parse.urlencode(dict(cc0=1,has_image=1,department="Indian and Southeast Asian Art",limit=500,skip=skip,fields="id,accession_number,title,creation_date,type,culture,technique,description,images,url,did_you_know"))
    d=json.load(urllib.request.urlopen(urllib.request.Request("https://openaccess-api.clevelandart.org/api/artworks/?"+q,headers={"User-Agent":"Mozilla/5.0"}),timeout=90))
    out+=d["data"]; print(skip,len(d["data"]),d["info"]["total"]); skip+=500
    if skip>=d["info"]["total"] or not d["data"]: break
json.dump(out,open("originals/cma.json","w"))
from collections import Counter; print(Counter(x["type"] for x in out))

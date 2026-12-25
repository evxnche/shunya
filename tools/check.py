"""Checks the finished film: size, whether picture cuts land on the beat, black or frozen stretches, flashing. usage: check.py film.mp4"""
import sys, subprocess, json, numpy as np
F=sys.argv[1]; BEAT=60/128; fps=30; j=json.loads(subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",F],capture_output=True,text=True).stdout)
v=[s for s in j["streams"] if s["codec_type"]=="video"][0]; a=[s for s in j["streams"] if s["codec_type"]=="audio"][0]
print(v["width"],"x",v["height"],v["r_frame_rate"],"fps |",v["nb_frames"],"frames | picture",v["duration"],"s | sound",a["duration"],"s |",round(int(j["format"]["size"])/1e6,1),"MB |",round(int(j["format"]["bit_rate"])/1e6,1),"Mbit/s | colour",v.get("color_space"),v.get("color_primaries"),v.get("color_transfer"))
raw=subprocess.run(["ffmpeg","-v","error","-i",F,"-vf","scale=160:90","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout; f=np.frombuffer(raw,np.uint8).reshape(-1,90,160,3).astype(np.float32); d=np.abs(np.diff(f,axis=0)).mean((1,2,3)); bad=0; off=[]
cuts={16:"nine",24:"eight",32:"seven",40:"six",45:"rain",48:"five",56:"four",64:"three",72:"two",80:"one",88:"zero",114:"title"}
for b,n in cuts.items():
    k=b*BEAT*fps; w=range(max(0,int(k)-4),min(len(d),int(k)+5)); c=max(w,key=lambda i:d[i])+1; o=(c/fps-b*BEAT)*1000; ok=-17<=o<34; bad+=not ok; off.append(o)
    if not ok: print(f"  cut to {n} due {b*BEAT:.3f}s, lands {c/fps:.3f}s ({o:+.0f} ms) OFF")
print(f"decoded frames {len(f)} | {len(cuts)} cuts, each {min(off):.0f} to {max(off):.0f} ms from its beat, {bad} off")
def runs(m):
    out=[]; i=0
    while i<len(m):
        if m[i]:
            k=i
            while k<len(m) and m[k]: k+=1
            out.append((i/fps,(k-i)/fps)); i=k
        else: i+=1
    return out
print("nearly black:",[f"{s:.2f}s for {l:.2f}s" for s,l in runs(f.mean((1,2,3))<12)]); fr=[r for r in runs(d<.02) if r[1]>.1]; print("frozen:",[f"{s:.2f}s for {l:.2f}s" for s,l in fr]); bad+=len(fr)
# flashing, after WCAG 2.3.1: relative luminance swings of 0.1 or more where the darker side is under 0.8, on a quarter of the picture; also swings of saturated red
g=f/255; lin=np.where(g<=.04045,g/12.92,((g+.055)/1.055)**2.4); Y=lin@np.array([.2126,.7152,.0722],np.float32); red=(lin[...,0]/(lin.sum(-1)+1e-6)>=.8)&(lin[...,0]>.05); red=np.maximum(0,(lin[...,0]-lin[...,1]-lin[...,2]))*320*red
def flashes(S,thr,dark=None):
    ext=S[0].copy(); sgn=np.zeros(S[0].shape,int); n=np.zeros(len(S))  # per pixel: follow the last turning point, count a turn when the swing passes the limit
    hi=S[0].copy(); lo=S[0].copy()
    for t in range(1,len(S)):
        s=S[t]; hi=np.maximum(hi,s); lo=np.minimum(lo,s); up=(s-lo>=thr)&(sgn<=0)&((lo<dark) if dark else True); dn=(hi-s>=thr)&(sgn>=0)&((s<dark) if dark else True)
        sgn=np.where(up,1,np.where(dn,-1,sgn)); hi=np.where(up|dn,s,hi); lo=np.where(up|dn,s,lo); n[t]=max(up.mean(),dn.mean())
    return n
for nm,S,thr,dk in (("light",Y,.1,.8),("red",red,20,None)):
    n=flashes(S,thr,dk)>=.25; c=np.convolve(n,np.ones(fps),"full")[:len(n)]; k=int(c.argmax()); w=c.max()/2; print(f"{nm} flashes: at most {w:.1f} in any second (limit 3), around {k/fps:.1f}s"); bad+=w>3
    print("   big swings at",[f"{i/fps:.2f}" for i in np.where(n)[0]])
print("picture problems:",bad)

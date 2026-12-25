"""Checks the soundtrack by measurement: loudness, peaks, holes in the sound, level and tone per scene, and whether hits land on the beat.
usage: hear.py in.wav picture.png     (in.wav can also be the finished film)"""
import sys, io, subprocess, numpy as np, soundfile as sf, pyloudnorm as pl, warnings; warnings.filterwarnings("ignore"); from scipy.signal import stft, resample_poly, butter, sosfilt; from PIL import Image, ImageDraw
raw=subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-f","wav","-c:a","pcm_f32le","-ar","48000","-"],capture_output=True).stdout; x,sr=sf.read(io.BytesIO(raw)); BEAT=60/128; LEN=len(x)/sr
print("loudness %.1f LUFS"%pl.Meter(sr).integrated_loudness(x),"| true peak %.2f dB"%(20*np.log10(np.abs(resample_poly(x,4,1,axis=0)).max())),"| clipped samples",int((np.abs(x)>=.999).sum()),"| left-right match %.2f"%np.corrcoef(x[:,0],x[:,1])[0,1],"| %.2f s"%LEN)
m=x.mean(1); names=dict(intro=(0,16),nine=(16,24),eight=(24,32),seven=(32,40),six=(40,48),five=(48,56),four=(56,64),three=(64,72),two=(72,80),one=(80,88),zero=(88,96),fuse=(96,104),flight=(104,114),title=(114,126),black=(126,128))
# holes: a stretch of 60 ms or more that is far quieter than the second around it. Once for the full sound, once for what a phone speaker can play.
def holes(y,name,drop=14,least=.06):
    h=int(.01*sr); w=int(.03*sr); c=np.concatenate([[0],np.cumsum(y**2)]); k=np.arange(0,len(y)-w,h); e=10*np.log10((c[k+w]-c[k])/w+1e-12); out=[]; r=100; ref=np.array([np.median(e[max(0,i-r):i+r]) for i in range(len(e))]); low=e<ref-drop; i=0
    while i<len(low):
        if low[i]:
            j=i
            while j<len(low) and low[j]: j+=1
            if (j-i)*.01>=least and k[i]/sr<LEN-.6: out.append((k[i]/sr,(j-i)*.01,(e[i:j]-ref[i:j]).min()))
            i=j
        else: i+=1
    q=e[(k/sr<LEN-.6)]; print(f"  {name}: holes {len(out)}, quietest 30 ms {q.min():.0f} dB at {k[q.argmin()]/sr:.2f} s"); [print(f"    {a:.2f} s for {b*1000:.0f} ms, {d:.0f} dB under its surroundings") for a,b,d in out[:12]]; return len(out)
print("holes in the sound"); bad=holes(m,"full sound    ")+holes(sosfilt(butter(4,250,"hp",fs=sr,output="sos"),m),"phone speaker ")
f,t,Z=stft(m,sr,nperseg=4096,noverlap=3072); P=np.abs(Z)**2; last=None
for n,(a,b) in names.items():
    s=x[int(a*BEAT*sr):int(b*BEAT*sr)]; k=(t>=a*BEAT)&(t<b*BEAT); E=P[:,k].mean(1); tot=E.sum()+1e-12; bands=[(20,60),(60,200),(200,800),(800,3000),(3000,16000)]; L=pl.Meter(sr,block_size=min(.4,len(s)/sr*.9)).integrated_loudness(s); print(f"{n:8s} {a*BEAT:5.1f}s {L:6.1f} LUFS ({'     ' if last is None else f'{L-last:+5.1f}'})  low to high:"," ".join(f"{10*np.log10(E[(f>=l)&(f<h)].sum()/tot+1e-9):5.0f}" for l,h in bands)); last=L
h=240; rise=lambda y:np.maximum(0,np.diff(np.log(np.array([np.abs(y[i:i+h]).max() for i in range(0,len(y)-h,h)])+1e-3))); d0=rise(m); d1=rise(sosfilt(butter(4,2000,"hp",fs=sr,output="sos"),m)); late=0
for nm,b in dict(nine=16,eight=24,seven=32,six=40,five=48,four=56,three=64,two=72,one=80,launch=104,title=114).items():
    c=int(b*BEAT*sr/h); w=(d1 if nm=="ting" else d0)[max(0,c-8):c+9]; g=((c-8+w.argmax()+1)*h/sr-b*BEAT)*1000; late+=abs(g)>12; print(f"  {nm:9s} due {b*BEAT:6.3f}s, heard {g:+.0f} ms")
# a picture: loudness over time (white: full sound, pink: phone speaker) above the spectrum
wd=1920; A=Image.new("RGB",(wd,760),(12,10,20)); G=ImageDraw.Draw(A); hp=sosfilt(butter(4,250,"hp",fs=sr,output="sos"),m)
for y,c in ((m,(240,235,220)),(hp,(255,60,150))):
    n=len(y)//wd; e=np.sqrt((y[:n*wd].reshape(wd,n)**2).mean(1)); v=20*np.log10(e+1e-6); G.line([(i,int(10-v[i]*4)) for i in range(wd)],fill=c)
for n,(a,b) in names.items(): X=int(a*BEAT/LEN*wd); G.line([X,0,X,240],fill=(90,80,130)); G.text((X+3,226),n,fill=(170,160,210))
I=10*np.log10(P[1:900]+1e-10); I=(np.clip((I+95)/75,0,1)*255).astype(np.uint8)[::-1]; A.paste(Image.fromarray(I).resize((wd,510)),(0,250)); A.save(sys.argv[2]); print("problems:",bad+late)

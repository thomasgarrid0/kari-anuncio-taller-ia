import wave, numpy as np, sys, pathlib
W = pathlib.Path(__file__).parent / "work"
for n in ("hook","cuerpo"):
    w = wave.open(str(W/f"{n}.wav")); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768; sr=48000; h=480
    v = np.array([20*np.log10(np.sqrt(np.mean(x[i:i+h]**2))+1e-9) for i in range(0,len(x)-h+1,h)])
    for thr in (-36,-44):
        on = v>thr; segs=[]; i=0
        while i<len(on):
            if on[i]:
                j=i
                while j<len(on) and on[j]: j+=1
                if segs and i-segs[-1][1]<12: segs[-1][1]=j
                else: segs.append([i,j])
                i=j
            else: i+=1
        print(n,thr,[(a/100,b/100,round(float(v[a:b].max()))) for a,b in segs if b-a>3])

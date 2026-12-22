"""CTA: voz TTS «Voz Kari» llevada a los tiempos de la boca con WSOLA y mapa de tiempo continuo -> work/cta_vc.wav (misma duración que cta.wav)."""
import subprocess, wave, pathlib, sys, numpy as np
D = pathlib.Path(__file__).parent; SR = 48000
src = D.parent / "voz" / "cta_tts_toma1.mp3"
x = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(src),"-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True,check=True).stdout, np.int16).astype(np.float32)/32768
# (tiempo en la toma TTS, tiempo en el video)
ANCLAS = [(0.100,1.201),(0.261,1.361),(0.703,1.783),(1.064,2.185),(1.245,2.325),(1.606,2.646),(1.827,2.707),(2.168,2.947),(2.690,3.455),
          (2.991,3.731),(3.292,4.012),(3.895,4.470),(4.597,5.216),(5.099,5.638),(5.230,5.800)]
ti, to = np.array([a for a,_ in ANCLAS]), np.array([b for _,b in ANCLAS])
N = int(round(wave.open(str(D/"work"/"cta.wav")).getnframes()))
W, H, S = int(.030*SR), int(.0075*SR), int(.008*SR)
win = np.hanning(W).astype(np.float32); y = np.zeros(N+W, np.float32); nrm = np.zeros(N+W, np.float32)
xp = np.pad(x, (W+S, 4*W+S)); off = W+S; prev = None
for o in range(int(to[0]*SR)-W//2, int(to[-1]*SR), H):
    c = (o + W//2)/SR
    p = int(np.interp(c, to, ti)*SR) - W//2 + off
    p = max(S, min(p, len(xp)-W-S))
    if prev is not None:
        ref = xp[prev+H:prev+H+W]
        seg = xp[p-S:p+S+W]
        cc = np.correlate(seg, ref, "valid")
        en = np.sqrt(np.convolve(seg**2, np.ones(W), "valid")) + 1e-6
        p = p - S + int(np.argmax(cc/en))
    y[o:o+W] += xp[p:p+W]*win; nrm[o:o+W] += win; prev = p
y = (y/np.maximum(nrm, 1e-3))[:N]
f = int(.03*SR); a, b = int(to[0]*SR)-int(.04*SR), int(to[-1]*SR)
y[:a] = 0; y[a:a+f] *= np.linspace(0,1,f); y[b-f:b] *= np.linspace(1,0,f); y[b:] = 0
w = wave.open(str(D/"work"/"cta_vc.wav"),"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); w.close()
r = np.diff(ti)/np.diff(to)
print("dur", N/SR, "| velocidad por tramo:", " ".join(f"{v:.2f}" for v in r))

"""Gancho con «Voz Kari» llevada a los tiempos de la boca (WSOLA por frase) y pista de voz de la v2 -> work_v2/.
La carpeta work/ la usa el borrador v1: aquí solo se lee y se copia. Python del sistema."""
import subprocess, wave, pathlib, shutil, json, re, numpy as np
D = pathlib.Path(__file__).parent; SR = 48000; K = 1.1
V1, V2 = D / "work", D / "work_v2"
if not V2.exists():
    shutil.copytree(V1, V2, ignore=shutil.ignore_patterns("previa_muda.mp4", "_t.wav"))
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(D.parent / "voz" / "gancho_voz_kari_toma1.mp3"), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768

def leer(p):
    w = wave.open(str(p)); y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; w.close(); return y
def escribir(p, y):
    w = wave.open(str(p), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()

# (tiempo en la toma generada, tiempo en el audio original del video), medidos con alineación forzada
FRASES = [
    [(0.08, 6.60), (0.22, 6.721), (0.641, 7.101), (1.062, 7.863), (1.483, 8.283), (1.884, 8.684), (2.345, 9.165), (2.726, 9.646), (3.047, 9.946),
     (3.43, 10.307), (3.70, 10.587), (4.009, 10.988), (4.25, 11.329), (4.57, 11.589), (4.811, 11.649), (5.19, 12.05)],
    [(5.47, 18.90), (6.374, 19.723), (6.455, 19.823), (6.976, 20.325), (7.497, 20.766), (7.778, 21.147), (7.878, 21.267), (8.219, 21.628), (8.71, 22.13)],
]
N = len(leer(V1 / "hook.wav")); total = np.zeros(N, np.float32)
W, H, S = int(.030 * SR), int(.0075 * SR), int(.008 * SR); win = np.hanning(W).astype(np.float32)
xp = np.pad(x, (W + S, 4 * W + S)); off = W + S
for anclas in FRASES:
    ti, to = np.array([a for a, _ in anclas]), np.array([b for _, b in anclas])
    y = np.zeros(N + W, np.float32); nrm = np.zeros(N + W, np.float32); prev = None
    for o in range(int(to[0] * SR) - W // 2, int(to[-1] * SR), H):
        c = (o + W // 2) / SR
        p = int(np.interp(c, to, ti) * SR) - W // 2 + off
        p = max(S, min(p, len(xp) - W - S))
        if prev is not None:
            ref = xp[prev + H:prev + H + W]; seg = xp[p - S:p + S + W]
            cc = np.correlate(seg, ref, "valid"); en = np.sqrt(np.convolve(seg ** 2, np.ones(W), "valid")) + 1e-6
            p = p - S + int(np.argmax(cc / en))
        y[o:o + W] += xp[p:p + W] * win; nrm[o:o + W] += win; prev = p
    y = (y / np.maximum(nrm, 1e-3))[:N]
    f = int(.02 * SR); a, b = int(to[0] * SR) - int(.02 * SR), int((to[-1] + .05) * SR)
    y[:a] = 0; y[a:a + f] *= np.linspace(0, 1, f); y[b - f:b] *= np.linspace(1, 0, f); y[b:] = 0
    total += y
    print("velocidad por tramo:", " ".join(f"{v:.2f}" for v in np.diff(ti) / np.diff(to)))
escribir(V2 / "hook_vc.wav", total)

# misma cadena que 1_preparar.py, solo para el gancho; cuerpo y cierre quedan idénticos a la v1
CADENA = "highpass=f=80,acompressor=threshold=-26dB:ratio=2.5:attack=8:release=120:makeup=5.4,alimiter=limit=0.78:attack=3:release=60:latency=1:level=0"
info = json.load(open(V1 / "info.json", encoding="utf-8"))
def lufs(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, errors="replace")
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])
f = int(0.006 * SR); trozos = []
for a, b in info["hook"]["tramos"]:
    s = total[int(a * SR):int(b * SR)].copy(); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); trozos.append(s)
escribir(V2 / "hook_cortado.wav", np.concatenate(trozos))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(V2 / "hook_cortado.wav"), "-af", f"atempo={K},{CADENA}", "-ar", str(SR), "-ac", "1", str(V2 / "hook_cadena.wav")], check=True)
g = -13.8 - lufs(V2 / "hook_cadena.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(V2 / "hook_cadena.wav"), "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=60:latency=1:level=0", "-ar", str(SR), "-ac", "1", str(V2 / "hook_final.wav")], check=True)
voz1 = leer(V1 / "voz.wav"); m = int(round(info["hook"]["dur"] * SR))
h = leer(V2 / "hook_final.wav"); h = np.pad(h, (0, max(0, m - len(h))))[:m]
escribir(V2 / "voz.wav", np.concatenate([h, voz1[m:]]))
print("ganancia", round(g, 2), "dB | voz", round(len(voz1) / SR, 2), "s | LUFS", lufs(V2 / "voz.wav"))

# borrador y vista previa de la v2: mismas piezas, leyendo work_v2
for origen, destino, pares in (("4_borrador.py", "4_borrador_v2.py", [('W = AQUI / "work"', 'W = AQUI / "work_v2"')]),
                               ("preview.py", "preview_v2.py", [('W = pathlib.Path(__file__).parent / "work"', 'W = pathlib.Path(__file__).parent / "work_v2"'),
                                                                 ("previa_montaje_ia_v1_1080.mp4", "previa_montaje_ia_v2_1080.mp4")])):
    t = (D / origen).read_text(encoding="utf-8")
    for a, b in pares:
        assert t.count(a) == 1, a; t = t.replace(a, b)
    (D / destino).write_text(t, encoding="utf-8")

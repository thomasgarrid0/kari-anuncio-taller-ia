"""Vista previa fuera de CapCut: mismas piezas y tiempos; el texto y los destellos son una aproximación."""
import json, subprocess, pathlib, wave, os
import numpy as np, cv2
from PIL import Image
from comun import *
W = pathlib.Path(__file__).parent / "work_v2"
FONT = os.path.expandvars(r"%LOCALAPPDATA%\CapCut\User Data\Cache\effect\7415664293070343429\166fa18cb4a14910b2f70db3d60274d6\Montserrat-Bold.otf")
I = json.load(open(W / "info.json", encoding="utf-8")); ES = json.load(open(W / "escenas.json")); TIT = json.load(open(W / "titulos.json"))
MJ = json.load(open(W / "montaje.json", encoding="utf-8")); TOTAL = MJ["total"]; N = int(round(TOTAL * FPS)); CTA0 = I["cta"]["ini"]
def leer(p, alfa=False, desde=0, n=None):
    fmt, c = ("rgba", 4) if alfa else ("rgb24", 3)
    vf = f"select='gte(n\,{desde})'," + ("scale=1080:1920" if alfa else "scale=1080:1920:in_color_matrix=bt709:out_range=full")
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-i", str(p), "-vf", vf, "-fps_mode", "passthrough"] + (["-frames:v", str(n)] if n else []) + ["-f", "rawvideo", "-pix_fmt", fmt, "-"]
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE); ult = None
    while True:
        b = pr.stdout.read(W_ * H_ * c)
        if len(b) < W_ * H_ * c: break
        yield np.frombuffer(b, np.uint8).reshape(H_, W_, c)
    pr.wait()
base = []
for n in ("hook", "cta"):
    for P in I[n]["planos"]:
        base.append((int(round(I[n]["ini"] * FPS)) + P["ini"], int(round(I[n]["ini"] * FPS)) + P["fin"], W / f"cam_{n}.mp4", P["ini"]))
T = ES["T"]; nom = [k for k in T if k != "fin"]
for k, s in enumerate(nom):
    b = T[nom[k + 1]] if k + 1 < len(nom) else T["fin"]
    base.append((int(round(T[s] * FPS)), int(round(b * FPS)), W / "escenas" / f"{s}.mp4", 0))
base.sort()
def bases():
    for a, b, p, d in base:
        ult = None; g = leer(p, desde=d, n=b - a)
        for _ in range(b - a):
            ult = next(g, ult); yield ult
ov = []
for s in ("t_vina", "t_invertir", "t_taller"):
    r = TIT[s]; a = int(round(I[r["clip"]]["ini"] * FPS)) + r["f0"]; ov.append((a, a + r["f1"] - r["f0"], W / f"{s}.mov"))
ov.append((int(round(CTA0 * FPS)) + 75, int(round(CTA0 * FPS)) + 142, W / "o_telefono.mov"))
gens = [leer(p, True) for _, _, p in ov]
ROSA = (1.0, 0.18, 0.60)
def txt(t, tam, color=BLANCO): return texto_plano(t, tam, color, FONT, 0.8 if sum(color) > 1.2 and color != (0.71, 0, 0.37) else 0.0)
px = lambda y: 960 - y * 960
subs = [(a, b, txt(t, 87 if e.startswith("clave") else 70, ((0.71, 0, 0.37) if e.startswith("clave") else (0.23, 0.03, 0.19)) if e.endswith("_osc") else (ROSA if e.startswith("clave") else BLANCO)), px(y)) for a, b, t, e, y in MJ["subtitulos"] if b - a >= 0.15]
aviso = [txt("Taller educativo. No es asesoría financiera", 30), txt("ni garantiza resultados.", 30)]
boton = cargar(W / "boton_magenta.png"); tb = txt("COMENTA «TALLER»", 62)
flecha = cargar(W / "flecha_magenta.png")
fe = min(W_ / flecha.shape[1], H_ / flecha.shape[0]) * 0.11
B0 = round((CTA0 + 80 / FPS) * FPS) / FPS; G = T["taller1"]
wr = Escritor(W / "previa_muda.mp4")
for i, fr in enumerate(bases()):
    t = i / FPS; L = fr.astype(np.float32) / 255
    for (a, b, p), g in zip(ov, gens):
        if a <= i < b:
            f = next(g, None)
            if f is not None:
                f = f.astype(np.float32) / 255; L = L * (1 - f[..., 3:]) + f[..., :3] * f[..., 3:]
    L = np.ascontiguousarray(L, np.float32)
    if 0 <= t - G < 0.25:
        v = 0.8 * np.interp(t - G, [0, 0.04, 0.25], [0, 1, 0]); L += (1 - L) * v
    for a, b, spr, y in subs:
        if a <= t < b: pegar(L, spr, 540, y, 0.9 + 0.1 * salida((t - a) / 0.12), alfa=min(1, (t - a) / 0.08 + 0.4))
    if t >= G:
        for j, s in enumerate(aviso): pegar(L, s, 540, px(-0.775) - 19 + 38 * j)
    if t >= B0:
        e = back((t - B0) / 0.3); pegar(L, boton, 540, px(-0.52), 842 / 1960 * (0.55 + 0.45 * e)); pegar(L, tb, 540, px(-0.516), 0.55 + 0.45 * e)
        if t >= B0 + 0.3:
            for j in range(2):
                al = 0.25 + 0.75 * max(0.0, np.sin(((t - B0 - 0.3) / 0.8 - 0.17 * j) * 2 * np.pi))
                pegar(L, flecha, 540, px(-0.605 - 0.055 * j), fe, alfa=al)
    wr(L)
wr.cerrar()
# mezcla igual que en CapCut: voz y efectos x0,708, música x1
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(W / "previa_muda.mp4"), "-i", str(W / "voz.wav"), "-i", str(W / "efectos.wav"), "-i", str(W / "musica.wav"),
  "-filter_complex", "[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0,volume=0.708[v];[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.708[s];[3:a]aresample=48000,aformat=channel_layouts=stereo[m];[v][s][m]amix=inputs=3:normalize=0:duration=longest[a]",
  "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL}", str(W.parent.parent / "previa_v2_color_y_voz_1080.mp4")], check=True)
print("listo", N, i + 1)

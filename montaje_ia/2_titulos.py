"""Títulos 3D en negativo magenta que salen de detrás de la cabeza de Kari.
La capa sale ya recortada con la silueta (alfa del texto x (1 - Kari)): una sola pista en CapCut, sin capas de recorte."""
import json, pathlib, subprocess, numpy as np, cv2, mediapipe as mp
from comun import *
AQUI = pathlib.Path(__file__).parent; W = AQUI / "work"
info = json.load(open(W / "info.json", encoding="utf-8"))
seg = mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0)
K3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
def leer(p, f0, f1):
    r = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(p), "-vf", f"select='between(n\\,{f0}\\,{f1 - 1})',scale=1080:1920:in_color_matrix=bt709:out_range=full", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    out = []
    while True:
        b = r.stdout.read(1080 * 1920 * 3)
        if len(b) < 1080 * 1920 * 3: break
        out.append(np.frombuffer(b, np.uint8).reshape(1920, 1080, 3))
    r.wait(); return out
def mate(frames):
    prev = None; out = []
    for fr in frames:
        m = seg.process(fr).segmentation_mask.astype(np.float32)
        n, lab, st, _ = cv2.connectedComponentsWithStats((m > 0.5).astype(np.uint8), 8)
        if n > 1:
            g = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
            m = m * cv2.dilate((lab == g).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
        m = cv2.ximgproc.guidedFilter(fr, m, 8, 1e-4); m = cv2.erode(np.clip((m - 0.45) / 0.35, 0, 1), K3)
        prev = m if prev is None else 0.65 * m + 0.35 * prev
        out.append(prev)
    return out

# (nombre, clip, plano, líneas)
TITULOS = [("t_manual", "hook", 2, [("¿TODO A", 140, 700), ("MANO?", 300)]),
           ("t_aprende", "hook", 4, [("APRENDE", 130, 700), ("IA", 330)])]
meta = {}
for nombre, clip, ip, lineas in TITULOS:
    P = info[clip]["planos"][ip]; f0, f1 = P["ini"], P["fin"]
    frs = leer(W / f"cam_{clip}.mp4", f0, f1); mats = mate(frs); n = len(frs)
    tops = []
    for m in mats:
        r = np.where((m[:, 300:780] > 0.5).sum(1) > 12)[0]
        if len(r): tops.append(r[0])
    top = float(np.percentile(tops, 20)); caras = info[clip]["caras"][f0:f1]; cxk = float(np.median([c[0] for c in caras]))
    masks = mascara_texto(lineas, IMPACT, 940); m, ids = apilar(masks, 16)
    base = int(np.clip(top + 70, 420, 760)); alto = m.shape[0]
    if base - alto < 150:                     # no pasar de la zona segura superior
        esc = (base - 150) / alto; masks = mascara_texto([(l[0], int(l[1] * esc), *l[2:]) for l in lineas], IMPACT, 940); m, ids = apilar(masks, 12); alto = m.shape[0]
    cy = base - alto / 2
    mg = 60
    M = np.pad(m, mg); alto_s, ancho_s = M.shape
    # sprite 3D (extrusión + borde); la cara se rellena en cada cuadro con el negativo del propio video
    spr = sprite_3d(m, ids, [(ROSA_L, ROSA_P)] * len(lineas), prof=22, lado=ROSA_H, borde=True)
    ids_c = np.zeros((alto_s, ancho_s, 4), np.float32); ids_c[..., :3] = 1; ids_c[..., 3] = M
    wr = Escritor(W / f"{nombre}.mov", alfa=True); tapado = []
    dur = n / FPS
    for i, (fr, k) in enumerate(zip(frs, mats)):
        t = i / FPS
        pin = clamp(t / 0.38); pout = clamp((t - (dur - 0.16)) / 0.16)
        p = back(pin) * (1 - pout ** 3)
        s = max(0.05, 0.35 + 0.65 * p) * (1 + 0.035 * t / dur)
        y = (top + 120) + (cy - (top + 120)) * p
        x = cxk + (540 - cxk) * clamp(p)
        yaw = 38 * (1 - salida(pin)) + 5 * np.sin(t * 3.1)
        capa = np.zeros((H_, W_, 3), np.float32); al = np.zeros((H_, W_, 3), np.float32)
        pegar(capa, spr, x, y, s, 0, yaw)
        blanco = spr.copy(); blanco[..., :3] = 1; pegar(al, blanco, x, y, s, 0, yaw)
        cara = np.zeros((H_, W_, 3), np.float32); pegar(cara, ids_c, x, y, s, 0, yaw)
        # relleno en negativo con contraste local + tinte magenta (estilo Kari)
        neg = 1.0 - fr.astype(np.float32) / 255
        lum = neg @ np.array([0.299, 0.587, 0.114], np.float32)
        loc = lum - cv2.GaussianBlur(lum, (0, 0), 25)
        v = np.clip(0.97 + 1.8 * loc + 0.08 * (lum - lum.mean()), 0.82, 1.08)
        yy = np.linspace(0, 1, H_, dtype=np.float32)[:, None]
        tinte = np.dstack([0.975 * v, 0.665 * v, 0.790 * v]) * (1.05 - 0.10 * yy)[..., None]
        relleno = np.clip(tinte + neg * 0.07, 0, 1)
        fm = cara[..., 0:1]
        luz = np.clip(cara[..., 0] - np.roll(cara[..., 0], 5, 0), 0, 1)[..., None]
        relleno = relleno * (1 - 0.5 * luz) + 0.5 * luz
        alfa = al[..., 0] * min(1.0, pin * 3.5) * (1 - pout)
        rgb = capa / np.maximum(al[..., 0:1], 1e-6)
        rgb = rgb * (1 - fm) + relleno * fm
        alfa_final = alfa * (1 - k)
        if pin >= 1 and pout == 0:
            tapado.append(float((cara[..., 0] * k).sum() / max(1.0, cara[..., 0].sum())))
        wr(np.dstack([rgb, alfa_final]))
    wr.cerrar()
    meta[nombre] = dict(clip=clip, f0=f0, f1=f1, top=top, base=base, alto=alto, tapado=round(float(np.mean(tapado)) if tapado else 0, 3))
    print(nombre, meta[nombre], flush=True)
json.dump(meta, open(W / "titulos.json", "w"))

"""Piezas compartidas: composición RGBA, texto 3D, animaciones. Todo en float32 0..1, RGB."""
import numpy as np, cv2, subprocess, pathlib
from PIL import Image, ImageDraw, ImageFont
W_, H_, FPS = 1080, 1920, 24
MAGENTA = (0.91, 0.11, 0.55); PLUM = (0.30, 0.03, 0.24); ORO = (1.0, 0.76, 0.24); BLANCO = (0.98, 0.97, 0.99)
IMPACT = r"C:\Windows\Fonts\impact.ttf"; NEGRA = r"C:\Windows\Fonts\seguibl.ttf"; BOLD = r"C:\Windows\Fonts\segoeuib.ttf"; REG = r"C:\Windows\Fonts\segoeui.ttf"

def clamp(x): return min(max(x, 0.0), 1.0)
def back(x): x = clamp(x); return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2
def suave(x): x = clamp(x); return x * x * (3 - 2 * x)
def salida(x): x = clamp(x); return 1 - (1 - x) ** 3

def mascara_texto(lineas, fuente=IMPACT, ancho=940, interlinea=0.12):
    """lineas = [(texto, alto_max_px, ancho_max_px?)] -> lista de máscaras L recortadas, una por línea."""
    out = []
    for l in lineas:
        t, alto = l[0], l[1]; an = l[2] if len(l) > 2 else ancho
        tam = int(alto * 1.45)
        while True:
            f = ImageFont.truetype(fuente, tam); bb = f.getbbox(t)
            if (bb[2] - bb[0] <= an and bb[3] - bb[1] <= alto) or tam < 24: break
            tam -= 3
        im = Image.new("L", (bb[2] - bb[0] + 8, bb[3] - bb[1] + 8), 0)
        ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), t, font=f, fill=255)
        out.append(np.asarray(im, np.float32) / 255)
    return out

def apilar(masks, sep=22):
    w = max(m.shape[1] for m in masks); h = sum(m.shape[0] for m in masks) + sep * (len(masks) - 1)
    c = np.zeros((h, w), np.float32); y = 0; ids = np.zeros((h, w), np.uint8)
    for i, m in enumerate(masks):
        x = (w - m.shape[1]) // 2; c[y:y + m.shape[0], x:x + m.shape[1]] = m; ids[y:y + m.shape[0], :] = i; y += m.shape[0] + sep
    return c, ids

def sprite_3d(mask, ids, caras, prof=20, lado=PLUM, borde=True):
    """Texto extruido. caras = lista de (color_arriba, color_abajo) por línea. Devuelve RGBA recto con margen."""
    mg = 60; h, w = mask.shape
    M = np.pad(mask, mg); I = np.pad(ids, mg, mode="edge")
    H, Wd = M.shape; rgb = np.zeros((H, Wd, 3), np.float32); a = np.zeros((H, Wd), np.float32)
    def capa(color, al):
        nonlocal rgb, a
        oa = al + a * (1 - al)
        rgb = (color * al[..., None] + rgb * (a * (1 - al))[..., None]) / np.maximum(oa, 1e-6)[..., None]; a = oa
    desplaza = lambda dx, dy: cv2.warpAffine(M, np.float32([[1, 0, dx], [0, 1, dy]]), (Wd, H))
    capa(np.zeros(3, np.float32), cv2.GaussianBlur(desplaza(prof * 0.8, prof * 1.6), (0, 0), 16) * 0.55)
    for k in range(prof, 0, -1):
        f = 0.45 + 0.55 * (1 - k / prof)
        capa(np.array(lado, np.float32) * (0.7 + 0.8 * f), desplaza(k * 0.45, k))
    if borde:
        capa(np.array(BLANCO, np.float32), cv2.dilate(M, np.ones((7, 7), np.uint8)))
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    cara = np.zeros((H, Wd, 3), np.float32)
    for i, (c0, c1) in enumerate(caras):
        sel = (I == i)
        filas = np.where((sel & (M > 0.5)).any(1))[0]
        if not len(filas): continue
        t = np.clip((np.arange(H) - filas[0]) / max(1, filas[-1] - filas[0]), 0, 1).astype(np.float32)[:, None, None]
        grad = np.array(c0, np.float32) * (1 - t) + np.array(c1, np.float32) * t
        cara = np.where(sel[..., None], np.broadcast_to(grad, (H, Wd, 3)), cara)
    capa(cara, M)
    luz = np.clip(M - desplaza(0, 5), 0, 1)
    capa(np.ones(3, np.float32), luz * 0.55)
    return np.dstack([rgb, a]).astype(np.float32)

def texto3d(lineas, caras, fuente=IMPACT, ancho=940, prof=18, lado=PLUM, borde=False, sep=22):
    m, ids = apilar(mascara_texto(lineas, fuente, ancho), sep)
    return sprite_3d(m, ids, caras, prof, lado, borde)

def texto_plano(t, tam, color=BLANCO, fuente=BOLD, sombra=0.6):
    f = ImageFont.truetype(fuente, tam); bb = f.getbbox(t); mg = 24
    im = Image.new("L", (bb[2] - bb[0] + 2 * mg, bb[3] - bb[1] + 2 * mg), 0)
    ImageDraw.Draw(im).text((mg - bb[0], mg - bb[1]), t, font=f, fill=255)
    M = np.asarray(im, np.float32) / 255
    sh = cv2.GaussianBlur(np.roll(M, 4, 0), (0, 0), 6) * sombra
    a = M + sh * (1 - M); rgb = np.array(color, np.float32) * (M / np.maximum(a, 1e-6))[..., None]
    return np.dstack([rgb, a]).astype(np.float32)

def pegar(lienzo, spr, cx, cy, esc=1.0, rot=0.0, yaw=0.0, alfa=1.0, sombra=0.0, recorte=None):
    """Pega sprite RGBA recto sobre lienzo RGB (in place), centrado en (cx,cy), con perspectiva (yaw) y giro (rot) en grados."""
    if alfa <= 0.004 or esc <= 0.01: return
    oh, ow = spr.shape[:2]
    q = np.array([[-ow / 2, -oh / 2, 0], [ow / 2, -oh / 2, 0], [ow / 2, oh / 2, 0], [-ow / 2, oh / 2, 0]], np.float32) * esc
    ya, ro = np.radians(yaw), np.radians(rot)
    Ry = np.array([[np.cos(ya), 0, np.sin(ya)], [0, 1, 0], [-np.sin(ya), 0, np.cos(ya)]])
    Rz = np.array([[np.cos(ro), -np.sin(ro), 0], [np.sin(ro), np.cos(ro), 0], [0, 0, 1]])
    q = q @ (Rz @ Ry).T; F = 1700.0
    dst = np.array([[cx + x * F / (F + z), cy + y * F / (F + z)] for x, y, z in q], np.float32)
    x0, y0 = np.floor(dst.min(0)).astype(int) - 60; x1, y1 = np.ceil(dst.max(0)).astype(int) + 90
    H, Wd = lienzo.shape[:2]; x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, Wd), min(y1, H)
    if x1 <= x0 or y1 <= y0: return
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [ow, 0], [ow, oh], [0, oh]]), (dst - [x0, y0]).astype(np.float32))
    pm = spr.copy(); pm[..., :3] *= pm[..., 3:4]
    w = cv2.warpPerspective(pm, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    al = np.clip(w[..., 3], 0, 1) * alfa; col = w[..., :3] * alfa
    roi = lienzo[y0:y1, x0:x1]
    if sombra > 0:
        s = cv2.GaussianBlur(cv2.warpAffine(al, np.float32([[1, 0, 18], [0, 1, 40]]), (x1 - x0, y1 - y0)), (0, 0), 22) * sombra
        roi *= (1 - s)[..., None]
    roi[:] = col + roi * (1 - al)[..., None]

def cargar(p):
    return (np.asarray(Image.open(p).convert("RGBA"), np.float32) / 255)

def separar(p, n):
    """Separa n objetos apilados en columna de una lámina PNG transparente."""
    a = cargar(p); solido = (a[..., 3] > 0.16).astype(np.uint8)
    num, lab, st, cen = cv2.connectedComponentsWithStats(cv2.dilate(solido, np.ones((7, 7), np.uint8)))
    filas = solido.sum(1); H = len(filas); cortes = [0]
    for k in range(1, n):
        c = H * k // n; r = H // (n * 3); cortes.append(c - r + int(np.argmin(filas[c - r:c + r])))
    cortes.append(H); out = []
    for k in range(n):
        t = a[cortes[k]:cortes[k + 1]].copy(); t[t[..., 3] < 0.03] = 0
        ys, xs = np.nonzero(t[..., 3] > 0.16); out.append(t[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    return out, [int(filas[c]) for c in cortes[1:-1]]

class Escritor:
    def __init__(self, ruta, alfa=False):
        fmt = "rgba" if alfa else "rgb24"
        cod = ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-vendor", "apl0"] if alfa else \
              ["-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "14",
               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
        self.p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", fmt, "-s", f"{W_}x{H_}", "-r", str(FPS), "-i", "-", *cod, str(ruta)], stdin=subprocess.PIPE)
    def __call__(self, f): self.p.stdin.write((np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    def cerrar(self): self.p.stdin.close(); assert self.p.wait() == 0

# rosa pastel (pedido para el anuncio de IA)
ROSA_P = (0.957, 0.655, 0.776); ROSA_L = (0.984, 0.835, 0.894); ROSA_H = (0.612, 0.290, 0.431)

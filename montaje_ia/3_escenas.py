"""Escenas del cuerpo: objetos 3D de ChatGPT animados, gráfica con datos oficiales, cita textual y material real de talleres.
Uso: python 3_escenas.py [nombre ...]   (sin argumentos: todas)"""
import sys, json, csv, datetime as dt, pathlib, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from comun import *
AQUI = pathlib.Path(__file__).parent; W = AQUI / "work"; IMG = AQUI.parent / "imagenes"; E = W / "escenas"; E.mkdir(exist_ok=True)
TALLER = pathlib.Path(r"C:\Users\Usuario\Desktop\CLAUDE PROYECTOS\rea_videos\Thomas\anuncio_ingresos_extra\montaje\work\placas")
info = json.load(open(W / "info.json", encoding="utf-8"))
PAL = info["palabras"]["cuerpo"]
def wt(frag, despues=0.0): return next(a for a, b, w in PAL if a >= despues - 1e-6 and frag in w.lower())
snap = lambda t: round(t * FPS) / FPS
FIN_CUERPO = info["cta"]["ini"]
# cortes entre escenas (tiempo final)
T = dict(rapido=info["cuerpo"]["ini"], competencia=wt("y", 9.5) - 0.04, vanguardia=wt("si", 12.5) - 0.04, competitivo=wt("sea") - 0.04,
         ventas=wt("y", 15.5) - 0.04, aprender=wt("tienes") - 0.04, siosi=wt("sí") - 0.06, finde=wt("este", 19.0) - 0.04,
         vina=wt("en", 20.1) - 0.04, aplicar=wt("aprende", 20.9) - 0.04, sinprog=wt("no", 22.2) - 0.04, fin=info["cta"]["ini"])
T = {k: snap(v) for k, v in T.items()}
claves = list(T); DUR = {k: T[claves[i + 1]] - T[k] for i, k in enumerate(claves[:-1])}
def rel(k, frag, despues=None): return wt(frag, T[k] - 0.06 if despues is None else despues) - T[k]

COHETE, APAGADA, CONIA, ROBOT = separar(IMG / "ia_a_competencia.png", 4)[0]
CRONO, TROFEO, BARRAS, CEREBRO = separar(IMG / "ia_b_metas.png", 4)[0]
def esc_a(spr, ancho=None, alto=None):
    f = ancho / spr.shape[1] if ancho else alto / spr.shape[0]
    return cv2.resize(spr, None, fx=f, fy=f, interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC).astype(np.float32)

yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
def fondo(c_centro, c_borde, cy=900, radio=1150):
    d = np.clip(np.hypot(xx - 540, yy - cy) / radio, 0, 1)[..., None]
    f = np.array(c_centro, np.float32) * (1 - d) + np.array(c_borde, np.float32) * d
    return f.astype(np.float32)
def claro():
    f = np.full((H_, W_, 3), (0.945, 0.925, 0.955), np.float32)
    for i in range(0, W_, 90): f[:, i:i + 2] -= 0.025
    for j in range(0, H_, 90): f[j:j + 2, :] -= 0.025
    for pts in ([(-50, 520), (500, 380), (1150, 160)], [(820, -40), (600, 900), (300, 1980)], [(-40, 1500), (700, 1640), (1120, 1380)]):
        cv2.polylines(f, [np.int32(pts)], False, (0.83, 0.74, 0.84), 3, cv2.LINE_AA)
    d = np.clip(np.hypot(xx - 540, yy - 900) / 1300, 0, 1)[..., None]
    return (f * (1 - 0.22 * d ** 2)).astype(np.float32)

# rayos y polvo de luz precalculados en baja resolución
sx, sy = np.meshgrid(np.arange(270) * 4.0, np.arange(480) * 4.0)
def rayos(c, t, cx, cy, color, fuerza=0.22, n=14):
    d = np.hypot(sx - cx, sy - cy); ang = np.arctan2(sy - cy, sx - cx)
    r = (np.clip(np.cos(ang * n + t * 1.6), 0, 1) ** 3) * np.clip(1 - d / 1100, 0, 1) * np.clip((d - 90) / 220, 0, 1)
    halo = np.exp(-((d / (340 * (1 + 0.04 * np.sin(t * 8)))) ** 2))
    al = cv2.resize((fuerza * r + 0.55 * halo).astype(np.float32), (W_, H_))[..., None]
    al = np.clip(al, 0, 1); c *= (1 - al); c += al * np.array(color, np.float32)
rng = np.random.default_rng(11)
POLVO = [(rng.uniform(0, W_), rng.uniform(0, H_), rng.uniform(3, 13), rng.uniform(40, 190), rng.uniform(0, 6.28)) for _ in range(46)]
def polvo(c, t, color=ORO, alfa=0.75):
    capa = np.zeros((480, 270), np.float32)
    for x, y, r, v, fa in POLVO:
        yb = (y - v * t) % H_; xb = x + 22 * np.sin(t * 1.7 + fa)
        cv2.circle(capa, (int(xb / 4), int(yb / 4)), max(1, int(r / 4)), 0.5 + 0.5 * float(np.sin(t * 5 + fa)), -1, cv2.LINE_AA)
    capa = cv2.GaussianBlur(capa, (0, 0), 0.8)
    al = np.clip(cv2.resize(capa, (W_, H_)) * alfa, 0, 1)[..., None]; c *= (1 - al); c += al * np.array(color, np.float32)
def anillo(c, t, cx, cy, color=BLANCO, dur=0.42):
    if not 0 <= t < dur: return
    d = np.hypot(sx - cx, sy - cy); r = 130 + 1800 * t
    al = cv2.resize((np.exp(-(((d - r) / 18) ** 2)) * (1 - t / dur)).astype(np.float32), (W_, H_))[..., None]
    c *= (1 - al); c += al * np.array(color, np.float32)
def camara(c, t, dur, z0=1.0, z1=1.06, golpe=0.10, temblor=0.0):
    z = z0 + (z1 - z0) * (t / dur) + golpe * (1 - salida(t / 0.28))
    dx = temblor * np.sin(t * 71); dy = temblor * np.cos(t * 93)
    M = np.float32([[z, 0, 540 * (1 - z) + dx], [0, z, 900 * (1 - z) + dy]])
    return cv2.warpAffine(c, M, (W_, H_), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def entra(spr_c, spr, t, t0, cx, cy, base=1.0, giro=1, flota=18, sombra=0.45):
    u = t - t0
    if u < 0: return
    s = base * max(0.02, back(u / 0.40)) * (1 + 0.025 * u)
    yaw = giro * (70 * np.exp(-u / 0.13) + 13 * np.sin(u * 2.7)); rot = giro * (-18 * np.exp(-u / 0.17) + 3.0 * np.sin(u * 2.1))
    pegar(spr_c, spr, cx, cy + flota * np.sin(u * 3.3), s, rot, yaw, clamp(u / 0.08), sombra)
def titulo(c, spr, t, t0, cx, cy, desde="abajo"):
    u = t - t0
    if u < 0: return
    p = back(u / 0.34)
    dy = (1 - p) * 140 if desde == "abajo" else (p - 1) * 140
    pegar(c, spr, cx, cy + dy, 0.55 + 0.45 * p + 0.012 * u, 0, 42 * (1 - salida(u / 0.34)) + 3.5 * np.sin(u * 2.6), clamp(u / 0.07), 0.25)

CARA_B = ((1.0, 1.0, 1.0), (0.97, 0.91, 0.94)); CARA_P = (ROSA_L, ROSA_P); CARA_H = ((0.74, 0.40, 0.54), ROSA_H)
def claro_p(): return np.clip(claro() * np.array((1.03, 0.985, 0.985), np.float32), 0, 1).astype(np.float32)
def pastel(cy=900): return fondo((0.98, 0.76, 0.85), (0.76, 0.41, 0.58), cy)
def noche(cy=900): return fondo((0.62, 0.31, 0.47), (0.20, 0.07, 0.15), cy)

def t3(lineas, caras, ancho=960, lado=ROSA_H, borde=False, prof=16): return texto3d(lineas, caras, IMPACT, ancho, prof, lado, borde, 20)

def render(nombre, dur, fn):
    wr = Escritor(E / f"{nombre}.mp4"); n = int(round(dur * FPS))
    for i in range(n): wr(fn(i / FPS, dur))
    wr.cerrar(); print(nombre, n, "cuadros", flush=True)

# ---------------------------------------------------------------- 8 · material real de talleres + título 3D
def cuadros_video(p, n, ss=0.1):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(ss), "-i", str(p), "-vf", "fps=24,scale=1080:1920:in_color_matrix=bt709:out_range=full", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    k = len(r) // (1080 * 1920 * 3)
    return [np.frombuffer(r, np.uint8, 1080 * 1920 * 3, i * 1080 * 1920 * 3).reshape(1920, 1080, 3) for i in range(k)]
def real(nombre, placa, ss, titulos, velo=0.30, golpe=0.12, tinte=0.22):
    dur = DUR[nombre]; n = int(round(dur * FPS)); frs = cuadros_video(TALLER / f"{placa}.mp4", n, ss)
    etiqueta = texto_plano("Imágenes de talleres anteriores", 30, (0.95, 0.93, 0.97), REG, 0.95)
    grad = (np.clip((yy - 150) / 900, 0, 1))[..., None]
    def f(t, d):
        c = frs[min(int(t * FPS), len(frs) - 1)].astype(np.float32) / 255
        c = camara(c, t, d, 1.0, 1.07, golpe)
        c = c * (1 - velo) + np.array((0.20, 0.07, 0.14), np.float32) * velo
        al = tinte * np.exp(-(((yy - 1700) / 520) ** 2))[..., None]; c = c * (1 - al) + np.array(ROSA_P, np.float32) * al
        for spr, t0, cx, cy, desde in titulos: titulo(c, spr, t, t0, cx, cy, desde)
        pegar(c, etiqueta, 540, 175)
        return c
    render(nombre, dur, f)
def r_p(c, t, cx, cy, f=0.26): rayos(c, t, cx, cy, ROSA_L, f)

def e_rapido():
    bg = pastel(); crono = esc_a(CRONO, ancho=820); cohete = esc_a(COHETE, ancho=430)
    a = t3([("TU NEGOCIO", 150)], [CARA_B]); b = t3([("COMPETIR", 190), ("MÁS RÁPIDO", 175)], [CARA_B, CARA_B])
    tc = rel("rapido", "competir") - 0.1
    def f(t, d):
        c = bg.copy(); r_p(c, t, 540, 900); polvo(c, t, BLANCO); anillo(c, t - tc, 540, 900)
        entra(c, crono, t, 0.0, 540, 880, 1.0 + 0.07 * (t > tc) * np.exp(-max(0, t - tc) / 0.18))
        entra(c, cohete, t, tc + 0.2, 790 + 120 * (1 - salida((t - tc - 0.2) / 0.5)), 1330 - 90 * suave((t - tc - 0.2) / 1.2), 0.95, -1)
        if t < tc: titulo(c, a, t, 0.0, 540, 360, "arriba")
        else: titulo(c, b, t, tc, 540, 380, "arriba")
        return camara(c, t, d, 1.0, 1.07, 0.13)
    render("rapido", DUR["rapido"], f)

def e_competencia():
    bg = noche(1000); off = esc_a(APAGADA, ancho=520); on = esc_a(CONIA, ancho=640)
    a = t3([("TU COMPETENCIA", 135)], [CARA_B]); b = t3([("YA USA IA", 210)], [CARA_P], borde=True)
    s_no = t3([("SIN IA", 82)], [CARA_B], lado=(0.25, 0.20, 0.23)); s_si = t3([("CON IA", 95)], [CARA_P], borde=True)
    tc = rel("competencia", "competencia") - 0.1; tu = rel("competencia", "usando") - 0.1
    def f(t, d):
        c = bg.copy(); r_p(c, t, 700, 1100, 0.20 if t > tu else 0.05); polvo(c, t, alfa=0.5)
        entra(c, off, t + 0.16, 0.0, 300, 820, 1.0, 1, 8); titulo(c, s_no, t, 0.18, 300, 1085)
        entra(c, on, t, tc, 720, 1190, 1.0 + 0.10 * (t > tu) * np.exp(-max(0, t - tu) / 0.2), -1, 14)
        titulo(c, s_si, t, tc + 0.2, 720, 1625)
        titulo(c, a, t, tc, 540, 300, "arriba"); titulo(c, b, t, tu, 540, 485, "arriba"); anillo(c, t - tu, 720, 1190, ROSA_L)
        return camara(c, t, d, 1.0, 1.06, 0.10, 16 * np.exp(-max(0, t - tu) / 0.15) if t >= tu else 0.0)
    render("competencia", DUR["competencia"], f)

def tarjeta(nombre, spr, num, lineas, centro, borde_c, col):
    bg = fondo(centro, borde_c, 760); obj = esc_a(spr, ancho=760) if spr.shape[1] >= spr.shape[0] else esc_a(spr, alto=700)
    if obj.shape[0] > 700: obj = esc_a(obj, alto=700)
    n = t3([(num, 120)], [CARA_P]); nom = t3(lineas, [CARA_B] * len(lineas))
    chispas = [(rng.uniform(0, 6.283), rng.uniform(430, 900), rng.uniform(5, 13)) for _ in range(30)]
    def f(t, d):
        c = bg.copy(); rayos(c, t, 540, 710, col, 0.30); polvo(c, t, BLANCO, 0.5); anillo(c, t - 0.02, 540, 710)
        for th, lejos, tam in chispas:
            r = 180 + (lejos - 180) * (1 - np.exp(-t * 6.5)) + 45 * t
            cv2.circle(c, (int(540 + r * np.cos(th)), int(710 + r * np.sin(th) * 0.92)), max(2, int(tam * (1 - t / 3))), (1.0, 0.93, 0.96), -1, cv2.LINE_AA)
        # entra ya avanzado: la tarjeta dura poco
        entra(c, obj, t + 0.12, 0.0, 540, 710, 1.0, 1 if num != "02" else -1, 16, 0.45)
        titulo(c, n, t + 0.14, 0.06, 540, 1140); titulo(c, nom, t + 0.16, 0.12, 540, 1215 + nom.shape[0] / 2 - 30)
        return camara(c, t, d, 1.0, 1.05, 0.09)
    render(nombre, DUR[nombre], f)
def e_vanguardia(): tarjeta("vanguardia", COHETE, "01", [("A LA", 130), ("VANGUARDIA", 190)], (0.97, 0.73, 0.83), (0.66, 0.31, 0.49), ROSA_L)
def e_competitivo(): tarjeta("competitivo", TROFEO, "02", [("MÁS", 130), ("COMPETITIVO", 190)], (0.80, 0.50, 0.66), (0.26, 0.09, 0.19), ROSA_L)
def e_ventas(): tarjeta("ventas", BARRAS, "03", [("VENDER", 170), ("MÁS", 230)], (0.99, 0.82, 0.88), (0.72, 0.36, 0.54), (1.0, 0.95, 0.97))

def e_aprender():
    bg = claro_p(); cer = esc_a(CEREBRO, ancho=850)
    a = t3([("TIENES QUE", 150)], [CARA_H], lado=(0.40, 0.16, 0.28)); b = t3([("APRENDER IA", 185)], [CARA_P], borde=True)
    ta = rel("aprender", "aprender") - 0.08
    def f(t, d):
        c = bg.copy(); polvo(c, t, ROSA_P, 0.6)
        entra(c, cer, t, 0.0, 540, 980, 1.0 + 0.05 * np.sin(t * 7), 1, 14, 0.3)
        titulo(c, a, t, 0.02, 540, 380, "arriba"); titulo(c, b, t, ta, 540, 1420); anillo(c, t - ta, 540, 980, ROSA_P)
        return camara(c, t, d, 1.0, 1.08, 0.11)
    render("aprender", DUR["aprender"], f)

def e_siosi():
    bg = noche(960); robot = esc_a(ROBOT, ancho=430)
    a = t3([("SÍ O SÍ", 420)], [CARA_P], 900, ROSA_H, True, 26)
    def f(t, d):
        c = bg.copy(); r_p(c, t, 540, 800, 0.34); polvo(c, t, ROSA_L); anillo(c, t, 540, 800, BLANCO)
        titulo(c, a, t, 0.0, 540, 760, "arriba"); entra(c, robot, t, 0.12, 540, 1300, 1.0, -1, 20)
        r = camara(c, t, d, 1.0, 1.08, 0.22, 26 * np.exp(-t / 0.17))
        if t < 0.14: r = r + (1 - t / 0.14) * 0.6 * (1 - r)
        return r
    render("siosi", DUR["siosi"], f)

def e_finde():
    a = t3([("ESTE FIN", 230)], [CARA_B]); b = t3([("DE SEMANA", 210)], [CARA_P])
    negro = fondo((0.16, 0.06, 0.12), (0.03, 0.01, 0.02)); tb = max(0.15, rel("finde", "semana") - 0.22)
    def f(t, d):
        c = negro.copy(); r_p(c, t, 540, 940, 0.07); titulo(c, a, t, 0.0, 540, 800, "arriba"); titulo(c, b, t, tb, 540, 1080)
        return camara(c, t, d, 1.0, 1.06, 0.09)
    render("finde", DUR["finde"], f)

def e_vina():
    a = t3([("TALLER PRESENCIAL", 120)], [CARA_B]); b = t3([("VIÑA", 300), ("DEL MAR", 210)], [CARA_P, CARA_P], borde=True)
    real("vina", "sala_llena", 0.1, [(a, 0.0, 540, 560, "arriba"), (b, 0.06, 540, 930, "abajo")], 0.34, 0.18)

def e_aplicar():
    bg = pastel(1000); robot = esc_a(ROBOT, ancho=700)
    a = t3([("APLÍCALA EN", 150)], [CARA_B]); b = t3([("TU NEGOCIO", 190)], [CARA_B])
    tb = rel("aplicar", "en") - 0.08
    def f(t, d):
        c = bg.copy(); r_p(c, t, 540, 1050); polvo(c, t, BLANCO)
        entra(c, robot, t, 0.0, 540, 1050, 1.0, 1, 18); titulo(c, a, t, 0.04, 540, 340, "arriba"); titulo(c, b, t, tb, 540, 520, "arriba")
        return camara(c, t, d, 1.0, 1.07, 0.11)
    render("aplicar", DUR["aplicar"], f)

def e_sinprog():
    a = t3([("NO NECESITAS", 140)], [CARA_B]); b = t3([("SABER", 175), ("PROGRAMAR", 200)], [CARA_P, CARA_P], borde=True)
    real("sinprog", "sin_experiencia", 0.0, [(a, 0.0, 540, 500, "arriba"), (b, rel("sinprog", "saber") - 0.15, 540, 960, "abajo")], 0.38, 0.10)

TODAS = dict(rapido=e_rapido, competencia=e_competencia, vanguardia=e_vanguardia, competitivo=e_competitivo, ventas=e_ventas, aprender=e_aprender,
             siosi=e_siosi, finde=e_finde, vina=e_vina, aplicar=e_aplicar, sinprog=e_sinprog)
json.dump(dict(T=T, DUR=DUR), open(W / "escenas.json", "w"))
print({k: round(v, 2) for k, v in DUR.items()})
for k in (sys.argv[1:] or TODAS): TODAS[k]()

"""Escenas del cuerpo: objetos 3D de ChatGPT animados, gráfica con datos oficiales, cita textual y material real de talleres.
Uso: python 3_escenas.py [nombre ...]   (sin argumentos: todas)"""
import sys, json, csv, datetime as dt, pathlib, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from comun import *
AQUI = pathlib.Path(__file__).parent; W = AQUI / "work_v2"; IMG = AQUI.parent / "imagenes"; E = W / "escenas"; E.mkdir(exist_ok=True)
TALLER = pathlib.Path(r"C:\Users\Usuario\Desktop\CLAUDE PROYECTOS\rea_videos\Thomas\anuncio_ingresos_extra\montaje\work\placas")
info = json.load(open(W / "info.json", encoding="utf-8"))
PAL = info["palabras"]["cuerpo"]
def wt(frag, despues=0.0): return next(a for a, b, w in PAL if a >= despues - 1e-6 and frag in w.lower())
snap = lambda t: round(t * FPS) / FPS
FIN_CUERPO = info["cta"]["ini"]
# cortes entre escenas (tiempo final)
T = dict(dolar=info["cuerpo"]["ini"], grafica=wt("subido") - 0.04, carne=wt("cerca"), alimentos=wt("también"), impacto=wt("cuando"),
         invertir=wt("por", 18), finde=wt("este", 19.9), taller1=wt("taller"), taller2=wt("vas"), portafolio=wt("es", 22.6),
         bolsa=wt("cómo", 23.5), perfil=wt("y", 25.7), sinexp=wt("no", 27.4), fin=FIN_CUERPO)
T = {k: snap(v) for k, v in T.items()}
claves = list(T); DUR = {k: T[claves[i + 1]] - T[k] for i, k in enumerate(claves[:-1])}
def rel(k, frag, despues=None): return wt(frag, T[k] - 0.06 if despues is None else despues) - T[k]

A = separar(IMG / "kari_taller_a_finanzas.png", 3)[0]; B = separar(IMG / "kari_taller_b_alimentos.png", 4)[0]; C = separar(IMG / "kari_taller_c_temas.png", 4)[0]
DOLAR, BILLETERA, FRASCO = A; CARNE, PAN, ARROZ, AZUCAR = B; PIE, GLOBO, DIANA, FONO = C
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

CARA_B = ((1.0, 1.0, 1.0), (0.86, 0.83, 0.92)); CARA_O = ((1.0, 0.90, 0.45), (0.96, 0.62, 0.08)); CARA_M = ((1.0, 0.25, 0.70), (0.80, 0.02, 0.46))
def t3(lineas, caras, ancho=960, lado=PLUM, borde=False, prof=16): return texto3d(lineas, caras, IMPACT, ancho, prof, lado, borde, 20)

def render(nombre, dur, fn):
    wr = Escritor(E / f"{nombre}.mp4"); n = int(round(dur * FPS))
    for i in range(n): wr(fn(i / FPS, dur))
    wr.cerrar(); print(nombre, n, "cuadros", flush=True)

# ---------------------------------------------------------------- 1 · dólar
def e_dolar():
    bg = fondo((0.50, 0.04, 0.38), (0.07, 0.01, 0.10)); spr = esc_a(DOLAR, ancho=800)
    a = t3([("EL DÓLAR", 230)], [CARA_O])
    def f(t, d):
        c = bg.copy(); rayos(c, t, 540, 870, (1.0, 0.55, 0.78), 0.28); polvo(c, t); anillo(c, t - 0.06, 540, 870)
        entra(c, spr, t, 0.0, 540, 900); titulo(c, a, t, rel("dolar", "dólar") - 0.12, 540, 360, "arriba")
        return camara(c, t, d, 1.0, 1.07, 0.14)
    render("dolar", DUR["dolar"], f)

# ---------------------------------------------------------------- 2 · gráfica (datos del Banco Central, sin interpolar valores en el contador)
def e_grafica():
    filas = list(csv.reader(open(AQUI.parent / "datos" / "dolar_observado_bcch_27jul-27nov2026.csv", encoding="utf-8"), delimiter=";"))[1:]
    D = [(dt.datetime.strptime(a, "%d-%m-%Y").date(), float(b.replace(".", "").replace(",", ".")), b) for a, b in filas]
    x0, x1, y0, y1, lo, hi = 190, 985, 885, 1345, 900, 1060
    X = lambda f: x0 + (x1 - x0) * (f - D[0][0]).days / (D[-1][0] - D[0][0]).days
    Y = lambda v: y1 - (y1 - y0) * (v - lo) / (hi - lo)
    pts = np.array([(X(a), Y(b)) for a, b, _ in D], np.float32)
    bg = fondo((0.22, 0.05, 0.27), (0.04, 0.01, 0.07), 1000)
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle([45, 825, 1035, 1460], radius=44, fill=(12, 6, 26, 215), outline=(232, 28, 140, 255), width=3)
    fr = ImageFont.truetype(REG, 28); fm = ImageFont.truetype(BOLD, 30)
    for v in range(900, 1061, 40):
        g.line([(x0, Y(v)), (x1, Y(v))], fill=(120, 96, 150, 120), width=2)
        g.text((x0 - 16, Y(v)), "$" + f"{v:,}".replace(",", "."), font=fr, fill=(196, 182, 214, 255), anchor="rm")
    for m, n in ((8, "AGO"), (9, "SEP"), (10, "OCT"), (11, "NOV")):
        g.text((X(dt.date(2026, m, 1)), y1 + 34), n, font=fm, fill=(222, 212, 234, 255), anchor="mm")
    g.text((540, 1426), "Fuente: Banco Central de Chile · dólar observado", font=ImageFont.truetype(REG, 27), fill=(214, 204, 228, 255), anchor="mm")
    marco = np.asarray(im, np.float32) / 255
    tit = t3([("EL DÓLAR HA", 100), ("SUBIDO FUERTE", 128)], [CARA_B, CARA_O], 900)
    sub = texto_plano("27 de julio al 27 de noviembre de 2026", 36, (0.86, 0.80, 0.92), REG)
    var = texto3d([("+9,7 % EN 4 MESES", 76)], [CARA_B], IMPACT, 800, 10, (0.55, 0.02, 0.35))
    maxi = max(D, key=lambda r: r[1]); et_max = texto_plano(f"máx. ${maxi[2]} (26-11)", 31, BLANCO, BOLD)
    et_ini = texto_plano(f"${D[0][2]}", 34, BLANCO, BOLD); mini = esc_a(DOLAR, ancho=210)
    cache = {}
    def numero(s):
        if s not in cache: cache[s] = texto3d([("$" + s, 190)], [CARA_O], IMPACT, 860, 18, (0.45, 0.20, 0.0))
        return cache[s]
    def f(t, d):
        c = bg.copy(); rayos(c, t, 540, 600, (0.85, 0.20, 0.62), 0.16); polvo(c, t, alfa=0.4)
        al = marco[..., 3:4] * clamp(t / 0.12); c = c * (1 - al) + marco[..., :3] * al
        u = suave((t - 0.12) / (d * 0.66)); k = 1 + u * (len(D) - 1.001); i = int(k); fr_ = k - i
        cab = pts[i - 1] + (pts[i] - pts[i - 1]) * fr_
        linea = np.vstack([pts[:i], cab])
        area = np.zeros((H_, W_), np.float32); cv2.fillPoly(area, [np.int32(np.vstack([linea, [cab[0], y1], [pts[0][0], y1]]))], 1.0)
        grad = np.clip(1 - (yy - y0) / (y1 - y0), 0, 1) * 0.38
        a2 = (area * grad)[..., None]; c = c * (1 - a2) + np.array(ORO, np.float32) * a2
        brillo = np.zeros((H_, W_), np.float32); cv2.polylines(brillo, [np.int32(linea)], False, 1.0, 22, cv2.LINE_AA)
        gl = cv2.GaussianBlur(brillo, (0, 0), 12)[..., None] * 0.65; c = c * (1 - gl) + np.array((1.0, 0.45, 0.2), np.float32) * gl
        nit = np.zeros((H_, W_), np.float32); cv2.polylines(nit, [np.int32(linea * 4)], False, 1.0, 8, cv2.LINE_AA, 2)
        c = c * (1 - nit[..., None]) + np.array(ORO, np.float32) * nit[..., None]
        for p, r in ((pts[0], 10), (cab, 15 + 3 * np.sin(t * 12))):
            cv2.circle(c, (int(p[0]), int(p[1])), int(r), (1.0, 1.0, 1.0), -1, cv2.LINE_AA)
        pegar(c, et_ini, pts[0][0] + 75, pts[0][1] - 48)
        titulo(c, tit, t, 0.0, 540, 285, "arriba"); pegar(c, sub, 540, 455, alfa=clamp((t - 0.15) / 0.2))
        valor = D[i if fr_ > 0.5 else i - 1][2] if u < 0.999 else D[-1][2]     # siempre un dato real de la serie
        pegar(c, numero(valor), 540, 585, 1.0 + 0.06 * np.exp(-max(0, t - d * 0.66 - 0.12) / 0.12) * (u >= 0.999), 0, 3 * np.sin(t * 2.4))
        fin = t - (0.12 + d * 0.66)
        if fin > 0:
            pegar(c, et_max, X(maxi[0]) - 215, Y(maxi[1]) - 4, alfa=clamp(fin / 0.15))
            titulo(c, var, t, 0.14 + d * 0.66, 540, 745)
        return camara(c, t, d, 1.0, 1.025, 0.07)
    render("grafica", DUR["grafica"], f)

# ---------------------------------------------------------------- 3 · carne + cita textual de ODEPA
def e_carne():
    bg = claro(); carne = esc_a(CARNE, ancho=800)
    cita = "“Las importaciones de carne bovina representan más de 65% del volumen disponible para el consumo de la población.”"
    fb = ImageFont.truetype(BOLD, 56); im = Image.new("RGBA", (990, 640), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    lineas = []; cur = ""
    for w in cita.split():
        p = (cur + " " + w).strip()
        if g.textlength(p, font=fb) > 860: lineas.append(cur); cur = w
        else: cur = p
    lineas.append(cur)
    alto = 96 + 76 * len(lineas) + 140
    im = Image.new("RGBA", (990, alto), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle([6, 6, 983, alto - 7], radius=46, fill=(255, 255, 255, 255), outline=(232, 28, 140, 255), width=5)
    g.rectangle([62, 48, 220, 60], fill=(232, 28, 140, 255))
    marcas = []; y = 92
    for l in lineas:
        x = 62
        for w in l.split():
            an = g.textlength(w, font=fb)
            if w in ("más", "de", "65%") and ("65%" in l or "más de" in l):
                idx = l.split().index(w); ws = l.split()
                cerca = any(ws[j] == "65%" or ws[j] == "más" for j in range(max(0, idx - 1), min(len(ws), idx + 2)))
                if cerca: marcas.append([x - 6, y - 2, x + an + 8, y + 68])
            g.text((x, y), w, font=fb, fill=(28, 14, 34, 255)); x += an + g.textlength(" ", font=fb)
        y += 76
    g.text((62, y + 26), "ODEPA, Ministerio de Agricultura", font=ImageFont.truetype(BOLD, 36), fill=(196, 12, 112, 255))
    g.text((62, y + 76), "«Mercado de la carne bovina» · cifra de 2024", font=ImageFont.truetype(REG, 32), fill=(98, 86, 108, 255))
    tarjeta = np.asarray(im, np.float32) / 255
    tit = t3([("2 DE CADA 3 KILOS", 128)], [CARA_M], lado=(0.34, 0.02, 0.26), borde=True)
    t_k = rel("carne", "2") if any("2" in w for _, _, w in PAL) else 0.35
    def f(t, d):
        c = bg.copy(); polvo(c, t, (0.91, 0.30, 0.62), 0.35)
        crd = tarjeta.copy(); av = salida((t - t_k - 0.45) / 0.45)
        for j, (a0, b0, a1, b1) in enumerate(marcas):
            p = clamp(av * len(marcas) - j)
            if p > 0:
                zona = crd[int(b0):int(b1), int(a0):int(a0 + (a1 - a0) * p), :3]; zona *= np.array((1.0, 0.76, 0.30), np.float32)
        u = t; pegar(c, crd, 540, 690 + (1 - back(u / 0.4)) * 220, 0.9 + 0.1 * back(u / 0.4) + 0.008 * u, 0, 24 * (1 - salida(u / 0.4)) + 2.0 * np.sin(u * 1.8), clamp(u / 0.1), 0.35)
        entra(c, carne, t, 0.18, 540, 1245, 0.86, -1, 14, 0.4)
        titulo(c, tit, t, t_k, 540, 245, "arriba")
        return camara(c, t, d, 1.0, 1.03, 0.07)
    render("carne", DUR["carne"], f)

# ---------------------------------------------------------------- 4 · trigo, arroz, azúcar
def e_alimentos():
    bg = fondo((0.97, 0.20, 0.60), (0.30, 0.02, 0.28))
    pan = esc_a(PAN, ancho=560); arroz = esc_a(ARROZ, alto=450); azu = esc_a(AZUCAR, alto=430)
    tit = t3([("TAMBIÉN", 115), ("IMPORTAMOS", 175)], [CARA_B, CARA_O])
    et = {k: t3([(k, 100)], [CARA_B], lado=(0.28, 0.0, 0.22)) for k in ("TRIGO", "ARROZ", "AZÚCAR")}
    tw, ta, tz = rel("alimentos", "trigo") - 0.12, rel("alimentos", "arroz") - 0.12, rel("alimentos", "azúcar") - 0.2
    def f(t, d):
        c = bg.copy(); rayos(c, t, 540, 960, (1.0, 0.72, 0.86), 0.24); polvo(c, t)
        titulo(c, tit, t, 0.0, 540, 340, "arriba")
        entra(c, pan, t, tw, 335, 690, 1.0, 1); titulo(c, et["TRIGO"], t, tw + 0.1, 790, 700)
        entra(c, arroz, t, ta, 780, 1010, 0.93, -1); titulo(c, et["ARROZ"], t, ta + 0.1, 280, 1020)
        entra(c, azu, t, tz, 310, 1320, 0.88, 1); titulo(c, et["AZÚCAR"], t, tz + 0.08, 765, 1330)
        for t0, p in ((tw, (335, 690)), (ta, (780, 1010)), (tz, (310, 1320))): anillo(c, t - t0 - 0.05, *p, dur=0.3)
        return camara(c, t, d, 1.0, 1.05, 0.10)
    render("alimentos", DUR["alimentos"], f)

# ---------------------------------------------------------------- 5 · impacto en el bolsillo
def e_impacto():
    bg = fondo((0.42, 0.02, 0.18), (0.04, 0.0, 0.05)); bil = esc_a(BILLETERA, ancho=860)
    a = t3([("CUANDO EL DÓLAR", 96), ("SUBE", 210)], [CARA_B, CARA_O])
    b = t3([("IMPACTO DIRECTO", 135)], [CARA_B]); b2 = t3([("A TU BOLSILLO", 175)], [CARA_M], borde=True)
    ts, ti, tb = rel("impacto", "sube"), rel("impacto", "impacto") - 0.05, rel("impacto", "tu") - 0.1
    def f(t, d):
        c = bg.copy(); rayos(c, t, 540, 900, (1.0, 0.20, 0.38), 0.30); polvo(c, t, alfa=0.6); anillo(c, t - ti, 540, 900, (1.0, 0.85, 0.9))
        entra(c, bil, t, 0.05, 540, 930, 1.0 + 0.12 * (t > ti) * np.exp(-max(0, t - ti) / 0.16), 1, 16)
        if t < ti: titulo(c, a, t, 0.0, 540, 350, "arriba")
        else:
            titulo(c, b, t, ti, 540, 330, "arriba"); titulo(c, b2, t, tb, 540, 1340)
        tem = 24 * np.exp(-max(0, t - ti) / 0.17) if t >= ti else 0.0
        r = camara(c, t, d, 1.0, 1.06, 0.09, tem)
        if 0 <= t - ti < 0.16: r = r + (1 - (t - ti) / 0.16) * 0.55 * (1 - r)
        return r
    render("impacto", DUR["impacto"], f)

# ---------------------------------------------------------------- 6 · aprender a invertir
def e_invertir():
    bg = fondo((0.62, 0.50, 0.92), (0.14, 0.04, 0.30)); fra = esc_a(FRASCO, ancho=820)
    a = t3([("ES MOMENTO DE", 112)], [CARA_B]); b = t3([("APRENDER A", 140), ("INVERTIR", 300)], [CARA_B, CARA_O])
    ta = rel("invertir", "aprender") - 0.08
    def f(t, d):
        c = bg.copy(); rayos(c, t, 540, 1040, (0.96, 0.86, 1.0), 0.28); polvo(c, t)
        entra(c, fra, t, 0.0, 540, 1075, 0.96, -1, 14)
        if t < ta: titulo(c, a, t, 0.05, 540, 360, "arriba")
        titulo(c, b, t, ta, 540, 430, "arriba"); anillo(c, t - ta, 540, 430)
        return camara(c, t, d, 1.0, 1.08, 0.12)
    render("invertir", DUR["invertir"], f)

# ---------------------------------------------------------------- 7 · «este fin de semana» (palabra por pantalla, negro/blanco)
def e_finde():
    a = t3([("ESTE FIN", 250)], [CARA_B], lado=(0.62, 0.03, 0.40)); b = t3([("DE SEMANA", 230)], [CARA_M], borde=False)
    negro = fondo((0.10, 0.02, 0.10), (0.0, 0.0, 0.0)); blanco = claro(); tb = rel("finde", "de") - 0.03
    def f(t, d):
        if t < tb:
            c = negro.copy(); titulo(c, a, t, 0.0, 540, 900); return camara(c, t, d, 1.0, 1.05, 0.08)
        c = blanco.copy(); titulo(c, b, t, tb, 540, 900); anillo(c, t - tb, 540, 900, MAGENTA)
        return camara(c, t - tb, d, 1.0, 1.05, 0.08)
    render("finde", DUR["finde"], f)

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
        c = c * (1 - velo) + np.array((0.16, 0.01, 0.14), np.float32) * velo
        al = tinte * np.exp(-(((yy - 1700) / 520) ** 2))[..., None]; c = c * (1 - al) + np.array(MAGENTA, np.float32) * al
        for spr, t0, cx, cy, desde in titulos: titulo(c, spr, t, t0, cx, cy, desde)
        pegar(c, etiqueta, 540, 175)
        return c
    render(nombre, dur, f)
def e_taller1():
    a = t3([("TALLER", 270), ("PRESENCIAL", 190)], [CARA_B, CARA_M], borde=False); b = t3([("VIÑA DEL MAR", 120)], [CARA_O])
    real("taller1", "sala_llena", 0.1, [(a, 0.0, 540, 760, "abajo"), (b, rel("taller1", "presencial"), 540, 1130, "abajo")], 0.34, 0.20)
def e_taller2():
    a = t3([("TALLER PRESENCIAL", 105)], [CARA_B]); b = t3([("VIÑA DEL MAR", 165)], [CARA_O])
    real("taller2", "laptop_monetizar", 0.3, [(a, 0.0, 540, 400, "arriba"), (b, 0.04, 540, 560, "arriba")], 0.20, 0.10)
def e_sinexp():
    a = t3([("NO NECESITAS", 140)], [CARA_B]); b = t3([("EXPERIENCIA", 175), ("PREVIA", 230)], [CARA_M, CARA_O], borde=False)
    real("sinexp", "sin_experiencia", 0.0, [(a, 0.0, 540, 500, "arriba"), (b, rel("sinexp", "experiencia") - 0.15, 540, 960, "abajo")], 0.36, 0.10)

# ---------------------------------------------------------------- 9 · tarjetas 3D de temas
def tarjeta(nombre, spr, num, lineas, centro, borde_c, col):
    bg = fondo(centro, borde_c, 760); obj = esc_a(spr, ancho=770) if spr.shape[1] >= spr.shape[0] else esc_a(spr, alto=700)
    if obj.shape[0] > 720: obj = esc_a(obj, alto=720)
    n = t3([(num, 120)], [CARA_O]); nom = t3(lineas, [CARA_B] * len(lineas))
    chispas = [(rng.uniform(0, 6.283), rng.uniform(430, 900), rng.uniform(5, 13)) for _ in range(30)]
    def f(t, d):
        c = bg.copy(); rayos(c, t, 540, 710, col, 0.34); polvo(c, t, alfa=0.5); anillo(c, t - 0.03, 540, 710)
        for th, lejos, tam in chispas:
            r = 180 + (lejos - 180) * (1 - np.exp(-t * 5.5)) + 45 * t
            cv2.circle(c, (int(540 + r * np.cos(th)), int(710 + r * np.sin(th) * 0.92)), max(2, int(tam * (1 - t / 3))), (1.0, 0.86, 0.45), -1, cv2.LINE_AA)
        entra(c, obj, t, 0.0, 540, 710, 1.0, 1 if num != "02" else -1, 16, 0.5)
        titulo(c, n, t, 0.06, 540, 1140); titulo(c, nom, t, 0.14, 540, 1215 + nom.shape[0] / 2 - 30)
        return camara(c, t, d, 1.0, 1.05, 0.10)
    render(nombre, DUR[nombre], f)
def e_portafolio(): tarjeta("portafolio", PIE, "01", [("PORTAFOLIO", 190)], (0.80, 0.08, 0.52), (0.14, 0.01, 0.16), (1.0, 0.62, 0.85))
def e_bolsa(): tarjeta("bolsa", GLOBO, "02", [("BOLSA CHILENA", 130), ("Y EXTRANJERA", 130)], (0.14, 0.22, 0.62), (0.02, 0.02, 0.14), (0.55, 0.70, 1.0))
def e_perfil(): tarjeta("perfil", DIANA, "03", [("SEGÚN TU", 135), ("PERFIL", 210)], (0.48, 0.12, 0.70), (0.08, 0.01, 0.16), (0.82, 0.62, 1.0))

TODAS = dict(dolar=e_dolar, grafica=e_grafica, carne=e_carne, alimentos=e_alimentos, impacto=e_impacto, invertir=e_invertir, finde=e_finde,
             taller1=e_taller1, taller2=e_taller2, portafolio=e_portafolio, bolsa=e_bolsa, perfil=e_perfil, sinexp=e_sinexp)
json.dump(dict(T=T, DUR=DUR), open(W / "escenas.json", "w"))
print({k: round(v, 2) for k, v in DUR.items()})
for k in (sys.argv[1:] or TODAS): TODAS[k]()

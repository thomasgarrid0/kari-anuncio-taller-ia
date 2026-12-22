"""Taller Viña · orgánico «comenta TALLER» · montaje en CapCut (borrador NUEVO). CapCut CERRADO.
Uso: PYTHONUTF8=1 ~/.capcut-pro-editor/venv/Scripts/python.exe 4_borrador.py "Kari Taller Viña invertir v1"
"""
import json, os, sys, pathlib, wave, subprocess
import numpy as np
from PIL import Image, ImageDraw
PLANT = r"C:\Users\Usuario\Desktop\CLAUDE PROYECTOS\rea_videos\Kari\Plantilla_CapCut"
sys.path.insert(0, PLANT); sys.path.insert(0, os.path.expanduser("~/.claude/skills/capcut-pro-editor/scripts"))
import build_plantilla_v2 as v2
import sfx_v6
import pycapcut as cc
from pycapcut import (VideoMaterial, VideoSegment, AudioMaterial, AudioSegment, ClipSettings, TrackType, Timerange,
                      KeyframeProperty as KP, TransitionType as TT)

AQUI = pathlib.Path(__file__).parent; W = AQUI / "work_v2"
NOMBRE = sys.argv[1]; PRUEBA = os.environ.get("DRAFTS_PRUEBA")      # carpeta temporal: genera audio y tiempos sin tocar CapCut
DRAFTS = PRUEBA or os.path.expanduser("~/Documents/capcut proyect/CapCut Drafts")
if os.path.exists(os.path.join(DRAFTS, NOMBRE)): sys.exit("Ya existe un borrador con ese nombre: usa otro")
FR = 24; snap = lambda t: round(t * FR) / FR
us = lambda t: int(round(t * 1e6)); tr = lambda a, b: Timerange(us(a), us(b) - us(a))

I = json.load(open(W / "info.json", encoding="utf-8")); ES = json.load(open(W / "escenas.json", encoding="utf-8"))
TIT = json.load(open(W / "titulos.json"))
TOTAL = I["total_voz"]; CTA0 = I["cta"]["ini"]

# botón magenta (imagen) para el cierre
BOTON = W / "boton_magenta.png"
im = Image.new("RGBA", (1960, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((20, 20, 1940, 340), 160, fill=(120, 8, 74, 255))
d.rounded_rectangle((20, 14, 1940, 318), 152, fill=(232, 28, 140, 255))
d.rounded_rectangle((20, 14, 1940, 318), 152, outline=(255, 255, 255, 235), width=10)
im.save(BOTON)

folder = cc.DraftFolder(DRAFTS)
script = folder.create_draft(NOMBRE, 1080, 1920, fps=24)
def video(p, nombre):
    m = VideoMaterial(str(p), material_name=nombre); script.add_material(m); return m
CAM = {n: video(W / f"cam_{n}.mp4", f"Kari · {'gancho' if n == 'hook' else 'cierre'} (cámara)") for n in ("hook", "cta")}
fa = Image.open(AQUI.parent.parent.parent / "Thomas" / "anuncio_vina" / "montaje" / "work" / "graficos" / "flecha.png").convert("RGBA")
fm_ = Image.new("RGBA", fa.size, (255, 46, 154, 0)); fm_.putalpha(fa.getchannel("A")); fm_.save(W / "flecha_magenta.png")
M = {"boton": video(BOTON, "Botón magenta"),
     "flecha": video(W / "flecha_magenta.png", "Flecha magenta"),
     "ring": video(os.path.join(PLANT, "assets_pro", "ring_pro.png"), "anillo toque"),
     "flash": video(os.path.join(PLANT, "assets", "flash_blanco.png"), "destello")}

# ---------------------------------------------------------------- pista base: planos reales + escenas 3D
base = []
def planos(n):
    ini = I[n]["ini"]
    for P in I[n]["planos"]:
        a, b = ini + P["ini"] / FR, ini + P["fin"] / FR
        base.append((a, b, VideoSegment(CAM[n], tr(a, b), source_timerange=Timerange(us(P["ini"] / FR), us(b) - us(a)), volume=0.0)))
planos("hook")
T = ES["T"]; nombres = [k for k in T if k != "fin"]
for k, nom in enumerate(nombres):
    a = T[nom]; b = T[nombres[k + 1]] if k + 1 < len(nombres) else T["fin"]
    m = video(W / "escenas" / f"{nom}.mp4", f"Escena 3D · {nom}")
    dur = min(us(b) - us(a), m.duration)
    base.append((a, b, VideoSegment(m, Timerange(us(a), dur), source_timerange=Timerange(0, dur), volume=0.0)))
planos("cta")
base.sort(key=lambda r: r[0])
# fundido corto solo al volver a Kari en el cierre
for k, (a, b, sg) in enumerate(base[:-1]):
    if abs(base[k + 1][0] - CTA0) < 0.02: sg.add_transition(TT.叠化, duration=us(0.25))
script.add_track(TrackType.video, "Cámara y escenas 3D")
for a, b, sg in base: script.add_segment(sg, "Cámara y escenas 3D")

lanes = {}
def put(seg, kind):
    t0 = seg.target_timerange.start; t1 = t0 + seg.target_timerange.duration; L = lanes.setdefault(kind, [])
    for ln in L:
        if ln[1] <= t0: ln[1] = t1; script.add_segment(seg, ln[0]); return
    nm = {"fx": "Gráficos ", "txt": "Textos "}[kind] + str(len(L) + 1)
    if kind == "fx": script.add_track(TrackType.video, nm, relative_index=10 + len(L))
    else: script.add_track(TrackType.text, nm)
    L.append([nm, t1]); script.add_segment(seg, nm)

# ---------------------------------------------------------------- títulos 3D (detrás de la cabeza) y teléfono 3D
def overlay(p, nombre, a, b):
    m = video(p, nombre); dur = min(us(b) - us(a), m.duration)
    put(VideoSegment(m, Timerange(us(a), dur), source_timerange=Timerange(0, dur), volume=0.0), "fx")
TT0 = {}
for nom, rot in (("t_vina", "Título 3D · VIÑA DEL MAR"), ("t_invertir", "Título 3D · APRENDE A INVERTIR"), ("t_taller", "Título 3D · COMENTA TALLER")):
    r = TIT[nom]; a = I[r["clip"]]["ini"] + r["f0"] / FR; b = I[r["clip"]]["ini"] + r["f1"] / FR; TT0[nom] = (a, b)
    overlay(W / f"{nom}.mov", rot, a, b)
TEL0, TEL1 = CTA0 + 75 / FR, CTA0 + 142 / FR
overlay(W / "o_telefono.mov", "Teléfono 3D (WhatsApp)", TEL0, TEL1)

# destellos: entrada al taller (golpe grande) y vuelta a Kari
def destello(t, fuerza):
    s = VideoSegment(M["flash"], tr(t, t + 0.25))
    for dt, v in ((0, 0.0), (0.04, fuerza), (0.25, 0.0)): s.add_keyframe(KP.alpha, us(dt) - (1 if dt == 0.25 else 0), v)
    put(s, "fx")
destello(T["taller1"], 0.8)

# ---------------------------------------------------------------- voz
voz = AudioMaterial(str(W / "voz.wav"), material_name="Voz Kari (gancho y cierre reales + cuerpo clonado) · −14 LUFS"); script.add_material(voz)
script.add_track(TrackType.audio, "Voz")
seg = AudioSegment(voz, tr(0, min(TOTAL, voz.duration / 1e6)), volume=0.708); seg.add_fade(us(0.005), us(0.05)); script.add_segment(seg, "Voz")

# ---------------------------------------------------------------- subtítulos editables (≤3 palabras; no repiten los títulos grandes)
SH = dict(alpha=0.8, color=(0, 0, 0), diffuse=30, distance=4, angle=-90)
v2.S.update({
  "sub":    dict(name="Kari · subtítulo blanco", font="Montserrat", bold=True, color="#FFFFFF", sh=SH, ls=-0.5, i="模糊", o="模糊", sub=True),
  "clave":  dict(name="Kari · palabra clave magenta", font="Montserrat", bold=True, color="#FF2E9A", ramp=("#FF6FBE", "#E8118A"), sh=SH, ls=0, i="弹入", o="模糊", sub=True),
  "sub_osc":   dict(name="Kari · subtítulo oscuro", font="Montserrat", bold=True, color="#3A0830", sh=None, ls=-0.5, i="模糊", o="模糊", sub=True),
  "clave_osc": dict(name="Kari · clave oscura", font="Montserrat", bold=True, color="#B4005F", sh=None, ls=0, i="弹入", o="模糊", sub=True),
  "boton":  dict(name="Kari · texto botón", font="Montserrat", bold=True, color="#FFFFFF", sh=None, ls=0, i="放大", o="模糊"),
  "aviso":  dict(name="Kari · aviso legal", font="Montserrat", bold=False, color="#FFFFFF", sh=SH, ls=0, i="模糊", o="模糊"),
})
Y1, Y2, Y3 = -0.385, -0.61, -0.36
SUBS = [  # (inicio, fin, texto, estilo, y)
 (0.00, 0.63, "Si vives en", "sub", Y1), (1.21, 1.83, "y te gustaría", "sub", Y1), (1.84, 2.67, "aprender a", "sub", Y1),
 (3.13, 3.75, "TUS AHORROS", "clave", Y1), (3.76, 4.44, "quédate a ver", "sub", Y1), (4.44, 4.958, "este video", "sub", Y1),
 (4.96, 5.43, "este año", "sub", Y2), (6.70, 7.29, "y eso te", "sub", Y2), (7.29, 7.52, "TOCA", "clave", Y2), (7.52, 8.74, "aunque nunca compres", "sub", Y2),
 (8.74, 9.07, "DÓLARES", "clave", Y2), (9.07, 9.43, "cerca de", "sub", Y2), (10.49, 10.99, "de carne", "sub", Y2), (10.99, 11.30, "de vacuno", "sub", Y2),
 (11.30, 11.89, "que se comen", "sub", Y2), (11.89, 12.49, "en Chile vienen", "sub", Y2), (12.49, 12.98, "DE AFUERA", "clave", Y2),
 (13.94, 14.66, "para el pan", "sub", Y2), (18.33, 18.68, "por eso", "sub", Y2), (22.15, 22.51, "vas a ver", "sub", Y2),
 (22.51, 22.97, "qué es un", "sub", Y2),
 (29.083, 29.61, "Así que si", "sub", Y3), (29.61, 29.81, "te gustaría", "sub", Y3), (29.81, 30.50, "PARTICIPAR", "clave", Y3),
 (32.21, 32.55, "la información", "sub", Y3), (32.56, 33.10, "por WHATSAPP", "clave", Y3), (33.10, 33.63, "para que puedas", "sub", Y3),
 (33.63, 34.30, "PARTICIPAR", "clave", Y3),
]
# los tiempos de arriba son los de la primera toma: se trasladan a la voz con la frase «que se comen en Chile»
V = json.load(open(AQUI / "work" / "info.json", encoding="utf-8")); va, nu = V["palabras"]["cuerpo"], I["palabras"]["cuerpo"]
k0 = next(k for k, w in enumerate(va) if w[2].lower() == "vacuno"); resto = len(va) - next(k for k, w in enumerate(va) if w[2] == "Chile") - 1
pares = list(zip(va[:k0 + 1], nu[:k0 + 1])) + list(zip(va[len(va) - resto:], nu[len(nu) - resto:]))
xs, ys = [0.0, V["cuerpo"]["ini"]], [0.0, I["cuerpo"]["ini"]]
for o_, n_ in pares: xs += o_[:2]; ys += n_[:2]
xs += [V["cta"]["ini"], V["total_voz"]]; ys += [I["cta"]["ini"], I["total_voz"]]
mover = lambda t: float(np.interp(t, xs, ys))
def palabra(w): return next(x for x in nu[k0:] if x[2].lower().strip(".,") == w)
nuevos = {"que se comen": (palabra("que")[0], palabra("comen")[1]), "en Chile vienen": (palabra("en")[0], palabra("vienen")[1])}
SUBS = [(*nuevos.get(t, (mover(a) if a < V["cta"]["ini"] - 0.001 else a + I["cta"]["ini"] - V["cta"]["ini"],
                          mover(b) if b <= V["cta"]["ini"] + 0.001 else b + I["cta"]["ini"] - V["cta"]["ini"])), t, e, y) for a, b, t, e, y in SUBS]
# mientras está el título «COMENTA TALLER» no hay subtítulos
subs = []
for a, b, t, e, y in SUBS:
    ta, tb = TT0["t_taller"]
    if a < tb and b > ta:
        if a >= ta: continue
        b = ta
    subs.append([snap(a), snap(b), t, e, y])
subs.sort()
for r in subs:   # la escena de la carne tiene fondo claro
    if T["carne"] - 0.05 <= r[0] < T["alimentos"] - 0.05: r[3] += "_osc"
for k in range(len(subs) - 1): subs[k][1] = min(subs[k][1], subs[k + 1][0])
script.add_track(TrackType.text, "Subtítulos")
for a, b, t, e, y in subs:
    if b - a < 0.15: continue
    script.add_segment(v2.mk_text(t, a, b - 2e-6, e, 13 if e.startswith("sub") else 16, y, 0), "Subtítulos")

# ---------------------------------------------------------------- aviso y botón del cierre
script.add_track(TrackType.text, "Aviso legal")
script.add_segment(v2.mk_text("Taller educativo. No es asesoría financiera\nni garantiza resultados.", snap(T["taller1"]), TOTAL - 2e-6, "aviso", 5.5, -0.775, 0), "Aviso legal")
B0 = snap(CTA0 + 80 / FR)
bt = VideoSegment(M["boton"], tr(B0, TOTAL), clip_settings=ClipSettings(transform_y=-0.52, scale_x=0.78, scale_y=0.78))
for dt, s in ((0, 0.45), (0.18, 0.84), (0.30, 0.78)): bt.add_keyframe(KP.uniform_scale, us(dt), s)
put(bt, "fx"); put(v2.mk_text("COMENTA «TALLER»", B0, TOTAL, "boton", 12, -0.516, 0), "txt")
for i in range(2):
    sg = VideoSegment(M["flecha"], tr(B0 + 0.3, TOTAL), clip_settings=ClipSettings(transform_y=-0.605 - 0.055 * i, scale_x=0.11, scale_y=0.11))
    t = 0.0; fin = TOTAL - B0 - 0.3
    while t < fin - 0.05:
        for dt, al in ((0, 0.25), (0.12 + 0.14 * i, 1.0), (0.45 + 0.14 * i, 0.25)):
            if t + dt < fin: sg.add_keyframe(KP.alpha, us(t + dt), al)
        t += 0.8
    put(sg, "fx")
def ring_(t0, x, y):
    r = VideoSegment(M["ring"], tr(t0, t0 + 0.6), clip_settings=ClipSettings(transform_x=x, transform_y=y, scale_x=0.14, scale_y=0.14))
    r.add_keyframe(KP.uniform_scale, 0, 0.05); r.add_keyframe(KP.uniform_scale, us(0.22), 0.14)
    r.add_keyframe(KP.alpha, us(0.3), 1.0); r.add_keyframe(KP.alpha, us(0.6) - 1, 0.0); put(r, "fx")
t_toque = snap(B0 + 1.2); ring_(t_toque, 0.45, -0.525)

# ---------------------------------------------------------------- SFX reales (pocos; un solo golpe grande en «taller presencial»)
G = T["taller1"]
ev = [(TT0["t_vina"][0], "whoosh_titulo"), (TT0["t_invertir"][0], "whoosh_titulo"),
      (T["dolar"], "whoosh_corto"), (T["grafica"], "pop1"), (T["carne"], "whoosh_corto"), (T["alimentos"], "pop0"),
      (T["impacto"], "corte"), (T["invertir"], "campana"), (T["finde"], "obturador"),
      (G - 0.9, "riser"), (G, "impacto_grande"), (G + 0.05, "brillo"),
      (T["portafolio"], "pop1"), (T["bolsa"], "pop2"), (T["perfil"], "pop1"), (T["sinexp"], "clic_suave"),
      (CTA0, "whoosh_corto"), (TT0["t_taller"][0], "whoosh_titulo"), (TEL0, "pop0"), (t_toque, "clic"), (TOTAL - 0.85, "ding")]
ev = sorted((max(0.0, a), b) for a, b in ev); sfx_v6.render(ev, TOTAL, str(W / "efectos.wav"))
am = AudioMaterial(str(W / "efectos.wav"), material_name="Efectos de sonido"); script.add_material(am)
script.add_track(TrackType.audio, "Efectos de sonido")
script.add_segment(AudioSegment(am, tr(0, min(TOTAL, am.duration / 1e6)), volume=0.708), "Efectos de sonido")

# música suave a −30 LUFS, hueco antes del golpe grande
subprocess.run([r"C:/Users/Usuario/AppData/Local/Programs/Python/Python312/python.exe", os.path.expanduser("~/.claude/skills/videos-explicativos-claude/musica/biblioteca.py"), "pista", "corporate-1",
                f"{TOTAL + 1:.2f}", str(W / "musica_raw.wav"), "0", "-30"], check=True)
wr_ = wave.open(str(W / "musica_raw.wav")); sr = wr_.getframerate(); nch = wr_.getnchannels()
mu = np.frombuffer(wr_.readframes(wr_.getnframes()), np.int16).astype(np.float32).reshape(-1, nch) / 32768; wr_.close()
if nch == 1: mu = np.repeat(mu, 2, 1)
env = np.ones(len(mu), np.float32); f = int(0.04 * sr)
a0, a1 = int((G - 0.4) * sr), int(G * sr); env[a0:a1] = 0; env[a0 - f:a0] = np.linspace(1, 0, f); env[a1:a1 + f] = np.linspace(0, 1, f)
n_end = int(TOTAL * sr); env[n_end - int(1.0 * sr):n_end] *= np.linspace(1, 0, int(1.0 * sr)); env[n_end:] = 0
mu = (mu * env[:, None])[:n_end]
ww = wave.open(str(W / "musica.wav"), "wb"); ww.setnchannels(2); ww.setsampwidth(2); ww.setframerate(sr); ww.writeframes((np.clip(mu, -1, 1) * 32767).astype(np.int16).tobytes()); ww.close()
mm = AudioMaterial(str(W / "musica.wav"), material_name="Música suave (sintetizada, libre) −30 LUFS"); script.add_material(mm)
script.add_track(TrackType.audio, "Música")
script.add_segment(AudioSegment(mm, tr(0, min(TOTAL, mm.duration / 1e6)), volume=1.0), "Música")

script.save()
path, dur = v2.register(script, NOMBRE, DRAFTS, hide_person=False, no_register=bool(PRUEBA))
json.dump(dict(total=TOTAL, sfx=ev, subtitulos=subs), open(W / "montaje.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("BORRADOR:", path, f"{TOTAL:.2f}s", len(base), "planos", len(subs), "subtítulos", len(ev), "SFX")

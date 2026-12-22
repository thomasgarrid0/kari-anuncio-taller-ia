"""Taller Viña · anuncio pagado de IA · montaje en CapCut (borrador NUEVO). CapCut CERRADO."""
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
BOTON = W / "boton_pastel.png"
im = Image.new("RGBA", (1960, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((20, 20, 1940, 340), 160, fill=(156, 74, 110, 255))
d.rounded_rectangle((20, 14, 1940, 318), 152, fill=(244, 167, 198, 255))
d.rounded_rectangle((20, 14, 1940, 318), 152, outline=(255, 255, 255, 235), width=10)
im.save(BOTON)

folder = cc.DraftFolder(DRAFTS)
script = folder.create_draft(NOMBRE, 1080, 1920, fps=24)
def video(p, nombre):
    m = VideoMaterial(str(p), material_name=nombre); script.add_material(m); return m
CAM = {n: video(W / f"cam_{n}.mp4", f"Kari · {'gancho' if n == 'hook' else 'cierre'} (cámara)") for n in ("hook", "cta")}
fa = Image.open(AQUI.parent.parent.parent / "Thomas" / "anuncio_vina" / "montaje" / "work" / "graficos" / "flecha.png").convert("RGBA")
fm_ = Image.new("RGBA", fa.size, (201, 62, 128, 0)); fm_.putalpha(fa.getchannel("A")); fm_.save(W / "flecha_pastel.png")
M = {"boton": video(BOTON, "Botón rosa pastel"),
     "flecha": video(W / "flecha_pastel.png", "Flecha rosa pastel"),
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
for nom, rot in (("t_manual", "Título 3D · ¿TODO A MANO?"), ("t_aprende", "Título 3D · APRENDE IA")):
    r = TIT[nom]; a = I[r["clip"]]["ini"] + r["f0"] / FR; b = I[r["clip"]]["ini"] + r["f1"] / FR; TT0[nom] = (a, b)
    overlay(W / f"{nom}.mov", rot, a, b)

# destello: vuelta a Kari
def destello(t, fuerza):
    s = VideoSegment(M["flash"], tr(t, t + 0.25))
    for dt, v in ((0, 0.0), (0.04, fuerza), (0.25, 0.0)): s.add_keyframe(KP.alpha, us(dt) - (1 if dt == 0.25 else 0), v)
    put(s, "fx")
destello(CTA0, 0.55)

# ---------------------------------------------------------------- voz
voz = AudioMaterial(str(W / "voz.wav"), material_name="Voz Kari (gancho y cierre reales + cuerpo clonado) · −14 LUFS"); script.add_material(voz)
script.add_track(TrackType.audio, "Voz")
seg = AudioSegment(voz, tr(0, min(TOTAL, voz.duration / 1e6)), volume=0.708); seg.add_fade(us(0.005), us(0.05)); script.add_segment(seg, "Voz")

# ---------------------------------------------------------------- subtítulos editables (≤3 palabras; no repiten los títulos grandes)
SH = dict(alpha=0.8, color=(0, 0, 0), diffuse=30, distance=4, angle=-90)
v2.S.update({
  "sub":    dict(name="Kari · subtítulo blanco", font="Montserrat", bold=True, color="#FFFFFF", sh=SH, ls=-0.5, i="模糊", o="模糊", sub=True),
  "clave":  dict(name="Kari · palabra clave rosa pastel", font="Montserrat", bold=True, color="#F7B4D0", ramp=("#FBD5E4", "#F4A7C6"), sh=SH, ls=0, i="弹入", o="模糊", sub=True),
  "sub_osc":   dict(name="Kari · subtítulo oscuro", font="Montserrat", bold=True, color="#4A1532", sh=None, ls=-0.5, i="模糊", o="模糊", sub=True),
  "clave_osc": dict(name="Kari · clave oscura", font="Montserrat", bold=True, color="#A02C68", sh=None, ls=0, i="弹入", o="模糊", sub=True),
  "boton":  dict(name="Kari · texto botón", font="Montserrat", bold=True, color="#5A1D3C", sh=None, ls=0, i="放大", o="模糊"),
  "aviso":  dict(name="Kari · aviso legal", font="Montserrat", bold=False, color="#FFFFFF", sh=SH, ls=0, i="模糊", o="模糊"),
})
Y1, Y2, Y3 = -0.56, -0.74, -0.34
GRUPOS = {  # sección: (primera palabra, última, texto, estilo)
 "hook": [(0, 2, "Si tienes un", "sub"), (3, 4, "negocio en", "sub"), (5, 7, "VIÑA DEL MAR", "clave"), (13, 15, "esto te va", "sub"),
          (16, 18, "a AHORRAR HORAS", "clave"), (25, 27, "en un taller", "sub"), (28, 28, "PRESENCIAL", "clave")],
 "cuerpo": [(0, 2, "Hoy tu negocio", "sub"), (3, 3, "necesita", "sub"),
            (15, 17, "si quieres que", "sub"), (18, 20, "tu negocio esté", "sub")],
 "cta": [(0, 2, "Da clic en", "sub"), (3, 4, "el BOTÓN", "clave"), (5, 6, "para enviarte", "sub"), (7, 9, "toda la información", "sub"),
         (10, 12, "y puedan asistir", "sub"), (13, 14, "a nuestro", "sub"), (15, 16, "TALLER PRESENCIAL", "clave")]}
YS = {"hook": Y1, "cuerpo": Y2, "cta": Y3}
subs = []
for sec, gs in GRUPOS.items():
    P = I["palabras"][sec]
    for k, (i0, i1, t, e) in enumerate(gs):
        a = P[i0][0]; b = P[i1][1] + 0.06
        if k + 1 < len(gs) and gs[k + 1][0] == i1 + 1: b = P[i1 + 1][0]
        for ta, tb in TT0.values():                      # nunca bajo un título grande
            if a < tb and b > ta:
                if a < ta: b = ta
                else: a = tb
        if sec != "cuerpo": e += "_osc"                     # sobre el vestido blanco se lee en ciruela
        subs.append([snap(a), snap(min(b, TOTAL)), t, e, YS[sec]])
subs.sort()
for k in range(len(subs) - 1): subs[k][1] = min(subs[k][1], subs[k + 1][0])
script.add_track(TrackType.text, "Subtítulos")
for a, b, t, e, y in subs:
    if b - a < 0.15: continue
    script.add_segment(v2.mk_text(t, a, b - 2e-6, e, 13 if e.startswith("sub") else 16, y, 0), "Subtítulos")

# ---------------------------------------------------------------- botón del cierre
B0 = snap(I["palabras"]["cta"][3][0])
bt = VideoSegment(M["boton"], tr(B0, TOTAL), clip_settings=ClipSettings(transform_y=-0.52, scale_x=0.78, scale_y=0.78))
for dt, s in ((0, 0.45), (0.18, 0.84), (0.30, 0.78)): bt.add_keyframe(KP.uniform_scale, us(dt), s)
put(bt, "fx"); put(v2.mk_text("MÁS INFORMACIÓN", B0, TOTAL, "boton", 12, -0.516, 0), "txt")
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
G = T["siosi"]
ev = [(TT0["t_manual"][0], "whoosh_titulo"), (TT0["t_aprende"][0], "whoosh_titulo"), (T["rapido"], "whoosh_corto"), (T["competencia"], "corte"),
      (T["vanguardia"], "pop1"), (T["competitivo"], "pop2"), (T["ventas"], "pop1"), (T["aprender"], "whoosh_corto"),
      (G - 0.9, "riser"), (G, "impacto_grande"), (G + 0.05, "brillo"), (T["finde"], "obturador"), (T["vina"], "campana"),
      (T["aplicar"], "pop0"), (T["sinprog"], "clic_suave"), (CTA0, "whoosh_corto"), (t_toque, "clic"), (TOTAL - 0.85, "ding")]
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

"""Plantilla CapCut v2: tipografía cinética «Your home deserves an agent…», calibrada contra el vídeo original.
- Todos los subtítulos palabra a palabra con los tiempos reales del audio (faster-whisper, word timestamps).
- Tamaños medidos comparando anchos de texto del original con la exportación de la v1.
- Crea además un borrador «Estilos» con un texto por estilo, para guardarlos en Texto > Tuyo > Predefinidos.
Uso (CapCut cerrado):  python build_plantilla_v2.py [--drafts-dir DIR] [--name NOMBRE] [--no-register]
"""
import argparse, json, os, shutil, sys, time, uuid
sys.path.insert(0, os.path.expanduser("~/.claude/skills/capcut-pro-editor/scripts"))
import pycapcut as cc
from pycapcut import (VideoMaterial, VideoSegment, TextSegment, TextStyle, TextShadow, ClipSettings,
                      TrackType, TextIntro, TextOutro, Timerange, FontType, KeyframeProperty)

HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "assets")
US = 1_000_000
def us(t): return int(round(t * US))
def tr(a, d): return Timerange(us(a), us(d))
def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def lerp(c0, c1, t): return tuple(c0[i] + (c1[i] - c0[i]) * t for i in range(3))


class RText(TextSegment):
    """Texto con degradado de color por letra (ramp=(hex_ini, hex_fin))."""
    def __init__(self, *a, ramp=None, **k):
        super().__init__(*a, **k); self.ramp = ramp

    def export_material(self):
        ret = super().export_material()
        if not self.ramp: return ret
        content = json.loads(ret["content"]); base = content["styles"][0]
        c0, c1 = rgb(self.ramp[0]), rgb(self.ramp[1]); n = max(len(self.text) - 1, 1); styles = []
        for i in range(len(self.text)):
            st = json.loads(json.dumps(base)); st["range"] = [i, i + 1]
            st["fill"]["content"]["solid"]["color"] = list(lerp(c0, c1, i / n)); styles.append(st)
        content["styles"] = styles; ret["content"] = json.dumps(content, ensure_ascii=False); return ret


# ---- Estilos (fuente, color, sombra/brillo, animación). El tamaño va en cada evento ------------------------------
SH = dict(alpha=0.5, color=(0, 0, 0), diffuse=30, distance=4, angle=-90)   # sombra negra suave 50 %
def glow(h, a=0.55, d=35): return dict(alpha=a, color=rgb(h), diffuse=d, distance=0, angle=-90)
S = {
 "ligero":        dict(name="Subtítulo ligero", font="Arimo_Regular", color="#FFFFFF", sh=SH, ls=-0.5, i="模糊", o="模糊", sub=True),
 "ligero_gris":   dict(name="Subtítulo gris", font="Arimo_Regular", color="#E4E4E4", alpha=0.85, sh=SH, ls=-0.5, i="模糊", o="模糊", sub=True),
 "negrita":       dict(name="Subtítulo negrita", font="Arimo_Regular", bold=True, color="#FFFFFF", sh=SH, ls=-0.5, i="模糊", o="模糊", sub=True),
 "serif_morado":  dict(name="Serif morado (LET ME)", font="Didot_Medium", color="#7B3FB5", ramp=("#5B2A86", "#B79BEA"), sh=glow("#4A1D7A"), ls=-1, i="向上露出", o="模糊"),
 "serif_blanco":  dict(name="Serif blanco", font="Didot_Medium", color="#FFFFFF", sh=SH, ls=-1, i="模糊", o="模糊"),
 "serif_gris":    dict(name="Serif gris-azul (something)", font="Didot_Medium", color="#8FA3B0", ramp=("#A7AEB5", "#5E8FA8"), sh=SH, ls=-1, i="叠影并入", o="模糊"),
 "cursiva_morada":dict(name="Cursiva morada", font="PlayfairDisplay_Italic", color="#7B3FB5", ramp=("#4A1D7A", "#B79BEA"), sh=glow("#4A1D7A", 0.5), ls=0, i="魔幻渐显", o="模糊"),
 "cursiva_teal":  dict(name="Cursiva teal", font="PlayfairDisplay_Italic", color="#3FB5C4", ramp=("#2C8FA8", "#8FE3EA"), sh=SH, ls=0, i="魔幻渐显", o="模糊"),
 "cursiva_blanca":dict(name="Cursiva blanca", font="PlayfairDisplay_Italic", color="#F3EEE6", sh=SH, ls=0, i="叠影并入", o="模糊"),
 "cursiva_oscura":dict(name="Cursiva gris oscuro", font="PlayfairDisplay_Italic", color="#3A3A3A", sh=dict(alpha=0.25, color=(1, 1, 1), diffuse=30, distance=0, angle=-90), ls=0, i="魔幻渐显", o="模糊"),
 "sans_morado":   dict(name="Mayúsculas moradas", font="Montserrat", bold=True, color="#7B3FB5", ramp=("#6A33A5", "#B79BEA"), sh=SH, ls=0, i="向上滑动", o="渐隐"),
 "sans_teal":     dict(name="Negrita teal (AGENT.)", font="Arimo_Regular", bold=True, color="#3FB5C4", ramp=("#2C8FA8", "#8FE3EA"), sh=glow("#1F7F95", 0.6, 40), ls=-1, i="向上滑动", o="渐隐"),
 "sans_azulgris": dict(name="Negrita azul-gris (CAN SEE.)", font="Arimo_Regular", bold=True, color="#5E8FA8", ramp=("#8FA9B8", "#2C8FA8"), sh=SH, ls=-1, i="向上滑动", o="渐隐"),
 "neon":          dict(name="Neón (TOP 1%)", font="Montserrat", bold=True, color="#E64FD8", ramp=("#E64FD8", "#7DEFF2"), sh=glow("#D75AF0", 0.95, 100), ls=-1, i="辉光入场", o="辉光渐隐"),
 "grande_blanco": dict(name="Mayúsculas grandes blancas", font="Montserrat", bold=True, color="#F3EEE6", sh=dict(alpha=0.5, color=(0, 0, 0), diffuse=35, distance=3, angle=-90), ls=-1, i="向上滑动", o="渐隐"),
 "grande_gris":   dict(name="Mayúsculas degradado gris", font="Montserrat", bold=True, color="#BBBBBB", ramp=("#FFFFFF", "#6E6E6E"), sh=SH, ls=-2, i="向上滑动", o="渐隐"),
 "pill":          dict(name="Texto de etiqueta", font="Arimo_Regular", bold=True, color="#FFFFFF", sh=None, ls=0, i="弹入", o="渐隐"),
 "barra":         dict(name="Texto barra CTA", font="Arimo_Regular", color="#E8E8E8", sh=None, ls=0, i="渐显" if hasattr(TextIntro, "渐显") else "模糊", o="渐隐"),
}

# ---- Guion completo: (texto, t0, t1, estilo, tamaño, y, x). y/x en medias pantallas (y>0 = arriba) ----------------
T = [
 ("LET ME", 0.00, 1.62, "serif_morado", 30, 0.40, 0),
 ("be the first", 0.60, 1.62, "ligero", 13.5, 0.04, 0), ("to say,", 1.12, 1.62, "negrita", 19, -0.02, 0),
 ("YOUR PROPERTY", 1.62, 3.36, "sans_morado", 18, 0.54, 0),
 ("deserves the", 2.38, 3.36, "serif_blanco", 26, 0.04, 0), ("investment", 2.96, 3.36, "cursiva_teal", 28, -0.10, 0),
 ("from your", 3.36, 4.70, "ligero", 19, 0.44, 0), ("real estate", 3.90, 4.70, "ligero", 18.5, 0.04, 0),
 ("AGENT.", 4.30, 4.70, "sans_teal", 19, -0.06, 0),
 ("There are", 4.98, 5.26, "ligero", 12, 0.03, 0), ("a lot of", 5.26, 5.60, "ligero", 12, 0.03, 0),
 ("things I", 5.60, 5.94, "ligero", 12, 0.03, 0), ("stand by", 5.94, 6.40, "ligero", 12, 0.03, 0),
 ("as", 6.40, 6.66, "ligero", 12, 0.03, 0), ("non-negotiables", 6.66, 7.44, "ligero", 12, 0.03, 0),
 ("for", 7.44, 7.78, "ligero", 12, 0.03, 0), ("my", 7.78, 7.96, "ligero", 12, 0.03, 0), ("clients,", 7.96, 8.44, "ligero", 12, 0.03, 0),
 ("but", 8.44, 8.62, "negrita", 23, 0.03, 0), ("the", 8.62, 8.74, "negrita", 23, 0.03, 0), ("most", 8.74, 8.92, "negrita", 23, 0.03, 0),
 ("important", 8.92, 9.24, "negrita", 23, 0.03, 0), ("one,", 9.24, 9.58, "negrita", 23, 0.03, 0),
 ("IS", 9.58, 10.86, "cursiva_morada", 14, 0.08, -0.32), ("TRANSPARENCY.", 9.90, 10.86, "cursiva_morada", 22, -0.02, 0),
 ("Being in", 10.86, 11.20, "ligero", 18, -0.04, 0), ("the top", 11.20, 11.48, "ligero", 18, -0.04, 0),
 ("1% of", 11.48, 12.08, "ligero", 18, -0.04, 0), ("agents in", 12.08, 12.52, "ligero", 18, -0.04, 0),
 ("North", 12.52, 12.66, "ligero", 15, -0.02, 0), ("Carolina", 12.66, 12.98, "ligero", 13.5, -0.02, 0),
 ("TOP 1%", 11.32, 13.00, "neon", 36, 0.54, 0),
 ("IS NOT", 12.98, 14.90, "grande_blanco", 24, 0.40, 0),
 ("something", 13.64, 14.90, "serif_gris", 24, 0.10, 0), ("I take lightly.", 14.12, 14.90, "cursiva_blanca", 16, -0.06, 0),
 ("I've", 15.38, 15.48, "ligero", 12, 0.02, 0), ("invested", 15.48, 15.82, "ligero", 16.5, 0.02, 0),
 ("heavily in", 15.82, 16.60, "ligero", 17, -0.02, 0), ("my", 16.60, 16.76, "ligero", 17, -0.02, 0),
 ("client's", 16.76, 17.06, "ligero", 16, -0.02, 0), ("success", 17.06, 17.78, "ligero", 17, 0.02, 0),
 ("and that", 17.78, 20.34, "ligero", 15, 0.46, -0.05), ("INVESTMENT", 18.12, 20.34, "grande_gris", 21, 0.36, 0),
 ("goes far beyond,", 18.54, 19.50, "cursiva_blanca", 18, -0.02, 0),
 ("what you", 19.50, 20.60, "ligero", 13, 0.00, -0.10), ("CAN SEE.", 19.98, 20.60, "sans_azulgris", 20, -0.08, 0),
 ("Yes,", 20.68, 21.38, "ligero", 18, 0.04, 0),
 ("retargeting", 23.50, 23.96, "cursiva_blanca", 16, 0.04, 0), ("ads", 23.96, 24.44, "cursiva_blanca", 16, 0.04, 0),
 ("and", 24.44, 24.76, "cursiva_blanca", 16, 0.04, 0), ("maximum", 24.46, 24.76, "cursiva_blanca", 16, 0.04, 0),
 ("exposure,", 24.76, 25.46, "cursiva_blanca", 16, 0.04, 0),
 ("BUT", 25.46, 26.86, "grande_blanco", 40, 0.52, 0),
 ("it's the", 25.80, 26.26, "ligero", 18, -0.02, 0), ("internal", 26.26, 26.54, "serif_blanco", 17, -0.04, 0),
 ("work.", 26.54, 26.86, "ligero", 20, -0.04, 0),
 ("my negotiation", 26.86, 27.66, "ligero", 12, 0.02, 0), ("skills,", 27.66, 28.10, "ligero", 12, 0.02, 0),
 ("and how", 28.10, 28.42, "ligero", 12, 0.02, 0), ("I show up", 28.42, 28.96, "ligero", 12, 0.02, 0),
 ("every", 28.96, 29.30, "ligero", 12, 0.02, 0), ("single", 29.30, 29.50, "ligero", 12, 0.02, 0), ("day,", 29.50, 30.14, "ligero", 12, 0.02, 0),
 ("because", 30.14, 31.60, "ligero_gris", 20, 0.00, 0),
 ("far more", 30.32, 30.84, "negrita", 21, -0.09, 0), ("goes", 30.84, 31.16, "negrita", 21, -0.09, 0),
 ("into", 31.16, 31.40, "negrita", 21, -0.09, 0), ("this,", 31.40, 31.60, "negrita", 21, -0.09, 0),
 ("than what's", 31.60, 32.70, "cursiva_oscura", 30, 0.46, 0), ("visible.", 32.04, 32.70, "cursiva_teal", 24, -0.06, 0),
 ("Your", 32.70, 32.78, "ligero", 19, 0.04, 0), ("agent's", 32.78, 33.12, "ligero", 19, 0.04, 0),
 ("character,", 33.12, 33.74, "ligero", 19, 0.04, 0), ("their", 33.74, 33.86, "ligero", 18, 0.04, 0),
 ("integrity,", 33.86, 34.50, "ligero", 11, 0.04, 0), ("and how", 34.50, 34.72, "ligero", 11, 0.04, 0),
 ("they", 34.72, 34.86, "ligero", 11, 0.04, 0), ("show up", 34.86, 35.08, "ligero", 11, 0.04, 0),
 ("for", 35.08, 35.18, "ligero", 11, 0.04, 0), ("themselves", 35.18, 35.56, "ligero", 11, 0.04, 0),
 ("will", 35.56, 35.84, "ligero", 11, 0.04, 0), ("always", 35.84, 36.08, "ligero", 11, 0.04, 0),
 ("reflect on", 36.08, 36.64, "ligero", 17, 0.04, 0), ("how they", 36.64, 36.90, "ligero", 17, 0.04, 0),
 ("treat you", 36.90, 37.36, "ligero", 17, 0.04, 0), ("and", 37.36, 37.70, "ligero", 11, 0.04, 0),
 ("your", 37.70, 37.80, "ligero", 11, 0.04, 0), ("family.", 37.80, 38.46, "ligero", 11, 0.04, 0),
 ("I would be", 38.46, 40.12, "serif_blanco", 24, 0.42, 0), ("honored", 38.80, 40.12, "cursiva_morada", 30, 0.00, 0),
 ("to get", 39.04, 39.44, "negrita", 18, -0.11, 0), ("to", 39.44, 39.56, "negrita", 18, -0.11, 0),
 ("know", 39.56, 39.72, "negrita", 18, -0.11, 0), ("you,", 39.72, 40.12, "negrita", 18, -0.11, 0),
 ("and serve", 40.12, 40.78, "serif_blanco", 24, 0.42, 0), ("you", 40.34, 40.78, "cursiva_morada", 30, 0.00, 0),
 ("Whether", 40.78, 40.88, "ligero", 18, 0.04, 0), ("you're", 40.88, 41.10, "ligero", 18, -0.02, 0),
 ("buying,", 41.10, 41.58, "ligero", 18, -0.02, 0), ("building,", 41.58, 42.12, "ligero", 18, -0.02, 0),
 ("or", 42.12, 42.18, "ligero", 18, -0.02, 0), ("selling,", 42.18, 42.72, "ligero", 18, -0.02, 0),
]
# «maximum» y «and» se solapan en el original (palabras muy rápidas): se recorta «and».
T = [(("and", 24.22, 24.46) + r[3:]) if (r[0] == "and" and r[1] == 24.44) else r for r in T]

# Etiquetas (texto, t0, t1, x, y) y anillos de toque (t0, x, y)
PILLS = [("Character", 33.30, 38.46, -0.58, 0.11), ("Integrity", 33.95, 38.46, 0.0, -0.14), ("HOW", 34.65, 38.46, 0.46, 0.10)]
RINGS = [(32.70, -0.85, 0.12), (33.60, 0.0, -0.14), (34.40, 0.62, 0.10)]


def mk_text(text, t0, t1, key, size, y, x):
    p = S[key]
    seg = RText(text, tr(t0, t1 - t0), ramp=p.get("ramp"), font=getattr(FontType, p["font"]),
                style=TextStyle(size=size, bold=p.get("bold", False), color=rgb(p["color"]), alpha=p.get("alpha", 1.0),
                                align=1, letter_spacing=p.get("ls", 0)),
                shadow=TextShadow(**p["sh"]) if p.get("sh") else None,
                clip_settings=ClipSettings(transform_x=x, transform_y=y))
    d = min(0.15 if p.get("sub") else 0.3, (t1 - t0) / 3)
    seg.add_animation(getattr(TextIntro, p["i"]), us(d)); seg.add_animation(getattr(TextOutro, p["o"]), us(d))
    return seg


def lanes_for(script):
    lanes = {"txt": [], "fx": []}
    def put(seg, kind):
        t0 = seg.target_timerange.start; t1 = t0 + seg.target_timerange.duration
        for ln in lanes[kind]:
            if ln[1] <= t0: ln[1] = t1; script.add_segment(seg, ln[0]); return
        name = ("Texto " if kind == "txt" else "Formas ") + str(len(lanes[kind]) + 1)
        if kind == "txt": script.add_track(TrackType.text, name)
        else: script.add_track(TrackType.video, name, relative_index=len(lanes[kind]) + 2)
        lanes[kind].append([name, t1]); script.add_segment(seg, name)
    return put


def register(script, name, drafts, hide_person=False, no_register=False):
    import build_capcut as bc
    d = json.load(open(script.save_path, encoding="utf-8"))
    if hide_person:
        for tk in d["tracks"]:
            if tk.get("name", "").startswith("Persona"):
                for s in tk["segments"]: s["visible"] = False
    path = os.path.dirname(script.save_path)
    ref = bc.find_reference(drafts, path)
    if ref: d.update(new_version=ref["new_version"], version=ref.get("version", d["version"]), platform=ref["platform"],
                     last_modified_platform=ref.get("last_modified_platform", ref["platform"]))
    json.dump(d, open(script.save_path, "w", encoding="utf-8"), ensure_ascii=False)
    sc2 = type("S", (), {"save_path": script.save_path})()
    path, dur = bc.finalize(sc2, {"name": name}, drafts, register=False)
    rp = os.path.expandvars(r"%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft\root_meta_info.json")
    if not no_register and os.path.exists(rp):
        shutil.copy(rp, rp + f".backup-{int(time.time())}")
        root = json.load(open(rp, encoding="utf-8")); store = root["all_draft_store"]
        if not any(e.get("draft_name") == name for e in store):
            e = json.loads(json.dumps(store[0])); now = int(time.time() * 1e6)
            e.update(draft_cover=os.path.join(path, "draft_cover.jpg"), draft_fold_path=path.replace("\\", "/"), draft_id=str(uuid.uuid4()).upper(),
                     draft_json_file=os.path.join(path, "draft_info.json"), draft_name=name, draft_root_path=drafts.replace("\\", "/"),
                     tm_draft_create=now, tm_draft_modified=now, tm_duration=int(dur * US), draft_timeline_materials_size=0)
            store.insert(0, e); json.dump(root, open(rp, "w", encoding="utf-8"), ensure_ascii=False)
    return path, dur


def build_main(folder, name):
    script = folder.create_draft(name, 1080, 1920, fps=30)
    base = VideoMaterial(os.path.join(A, "placeholder_base.mp4"), material_name="REEMPLAZA · tu vídeo aquí")
    mats = {k: VideoMaterial(os.path.join(A, f"{k}.png"), material_name=k) for k in ("pill_amarilla", "pill_gris", "anillo_tap", "tachado_rojo", "flash_blanco")}
    script.add_material(base); [script.add_material(m) for m in mats.values()]
    script.add_track(TrackType.video, "Cámara"); script.add_track(TrackType.video, "Persona recortada (activar)", relative_index=1)
    put = lanes_for(script)
    script.add_segment(VideoSegment(base, tr(0, 44), volume=1.0), "Cámara")
    script.add_segment(VideoSegment(base, tr(0, 44), volume=0.0), "Persona recortada (activar)")
    for r in sorted(T, key=lambda r: r[1]): put(mk_text(*r), "txt")
    # Halo extra del neón: copia detrás con brillo cian
    g = mk_text("TOP 1%", 11.32, 13.0, "neon", 36, 0.54, 0)
    g.shadow = TextShadow(alpha=0.8, color=rgb("#7DEFF2"), diffuse=100, distance=0, angle=-90); g.style.alpha = 0.5; put(g, "txt")
    # Tachado rojo sobre «IS NOT»
    st = VideoSegment(mats["tachado_rojo"], tr(13.28, 1.62), clip_settings=ClipSettings(transform_y=0.39, scale_x=0.55, scale_y=0.55))
    if hasattr(cc.IntroType, "向右擦除"): st.add_animation(cc.IntroType.向右擦除, us(0.3))
    put(st, "fx")
    # Etiquetas con borde amarillo + anillos de toque
    for txt, t0, t1, x, y in PILLS:
        sg = VideoSegment(mats["pill_amarilla"], tr(t0, t1 - t0), clip_settings=ClipSettings(transform_x=x, transform_y=y, scale_x=0.30, scale_y=0.30))
        if hasattr(cc.IntroType, "弹入"): sg.add_animation(cc.IntroType.弹入, us(0.25))
        put(sg, "fx"); put(mk_text(txt, t0, t1, "pill", 8.5, y, x), "txt")
    for t0, x, y in RINGS:
        ring = VideoSegment(mats["anillo_tap"], tr(t0, 0.7), clip_settings=ClipSettings(transform_x=x, transform_y=y, scale_x=0.14, scale_y=0.14))
        ring.add_keyframe(KeyframeProperty.uniform_scale, 0, 0.06); ring.add_keyframe(KeyframeProperty.uniform_scale, us(0.25), 0.14)
        ring.add_keyframe(KeyframeProperty.alpha, us(0.45), 1.0); ring.add_keyframe(KeyframeProperty.alpha, us(0.7), 0.0)
        put(ring, "fx")
    # Barra CTA final
    bar = VideoSegment(mats["pill_gris"], tr(42.72, 1.28), clip_settings=ClipSettings(transform_x=0.06, transform_y=0.04, scale_x=0.55, scale_y=0.55))
    if hasattr(cc.IntroType, "向上滑动"): bar.add_animation(cc.IntroType.向上滑动, us(0.25))
    put(bar, "fx"); put(mk_text("Click the link in my bio.", 42.72, 44.0, "barra", 9, 0.04, 0.06), "txt")
    # Flash blanco de transición
    fl = VideoSegment(mats["flash_blanco"], tr(20.25, 1.2))
    for t, v in ((0, 0.0), (0.12, 0.95), (0.5, 0.6), (1.1, 0.0)): fl.add_keyframe(KeyframeProperty.alpha, us(t), v)
    put(fl, "fx")
    script.save(); return script


# Muestrario: un texto por estilo con el tamaño típico, para «Guardar como predefinido»
SAMPLES = [("ligero", 18, "be the first"), ("ligero_gris", 20, "because"), ("negrita", 23, "important"),
           ("serif_morado", 30, "LET ME"), ("serif_blanco", 26, "deserves the"), ("serif_gris", 24, "something"),
           ("cursiva_morada", 30, "honored"), ("cursiva_teal", 28, "investment"), ("cursiva_blanca", 18, "goes far beyond,"),
           ("cursiva_oscura", 30, "than what's"), ("sans_morado", 18, "YOUR PROPERTY"), ("sans_teal", 19, "AGENT."),
           ("sans_azulgris", 20, "CAN SEE."), ("neon", 36, "TOP 1%"), ("grande_blanco", 40, "BUT"), ("grande_gris", 21, "INVESTMENT")]


def build_styles(folder, name):
    script = folder.create_draft(name, 1080, 1920, fps=30)
    base = VideoMaterial(os.path.join(A, "placeholder_base.mp4"), material_name="Fondo")
    script.add_material(base); script.add_track(TrackType.video, "Fondo")
    script.add_track(TrackType.text, "Estilo"); script.add_track(TrackType.text, "Nombre del estilo")
    dur = 2.0; total = dur * len(SAMPLES)
    script.add_segment(VideoSegment(base, tr(0, min(total, 44)), volume=0.0), "Fondo")
    if total > 44: script.add_segment(VideoSegment(base, tr(44, total - 44), source_timerange=tr(0, total - 44), volume=0.0), "Fondo")
    for k, (key, size, txt) in enumerate(SAMPLES):
        t0 = k * dur
        script.add_segment(mk_text(txt, t0, t0 + dur, key, size, 0.05, 0), "Estilo")
        lab = TextSegment(f"{k + 1:02d} · {S[key]['name']}", tr(t0, dur), font=FontType.Arimo_Regular,
                          style=TextStyle(size=7, color=(1, 1, 1), align=1), clip_settings=ClipSettings(transform_y=-0.55))
        script.add_segment(lab, "Nombre del estilo")
    script.save(); return script


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--drafts-dir", default=os.path.expanduser("~/Documents/capcut proyect/CapCut Drafts"))
    ap.add_argument("--name", default="PLANTILLA v2 · Tipografía cinética Kari"); ap.add_argument("--no-register", action="store_true")
    a = ap.parse_args()
    folder = cc.DraftFolder(a.drafts_dir)
    sname = a.name.replace("PLANTILLA", "ESTILOS", 1) if "PLANTILLA" in a.name else a.name + " · Estilos"
    for n in (a.name, sname):
        if folder.has_draft(n): sys.exit(f"Ya existe {n!r}; usa --name con otro nombre.")
    s1 = build_main(folder, a.name); p1, d1 = register(s1, a.name, a.drafts_dir, hide_person=True, no_register=a.no_register)
    s2 = build_styles(folder, sname); p2, d2 = register(s2, sname, a.drafts_dir, no_register=a.no_register)
    print("Proyecto:", p1, f"({d1:.1f}s)"); print("Estilos:", p2, f"({d2:.1f}s)")


if __name__ == "__main__":
    main()

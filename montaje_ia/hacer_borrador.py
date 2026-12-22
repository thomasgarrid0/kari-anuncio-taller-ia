"""Arma 4_borrador.py y preview.py a partir del montaje orgánico, con los textos, tiempos y colores del anuncio de IA."""
import pathlib
A = pathlib.Path(__file__).parent; O = A.parent.parent / "taller_vina_organico_invertir/montaje"
def editor(ruta):
    s = [ruta.read_text(encoding="utf-8")]
    def cambia(a, b):
        assert s[0].count(a) == 1, a; s[0] = s[0].replace(a, b)
    def tramo(desde, hasta, nuevo):
        a = s[0].index(desde); b = s[0].index(hasta, a); s[0] = s[0][:a] + nuevo + s[0][b:]
    return s, cambia, tramo

# ------------------------------------------------------------------ borrador
s, cambia, tramo = editor(O / "4_borrador.py")
tramo('"""Taller Viña', 'import json', '"""Taller Viña · anuncio pagado de IA · montaje en CapCut (borrador NUEVO). CapCut CERRADO."""\n')
cambia('W = AQUI / "work_v2"', 'W = AQUI / "work"')
cambia('BOTON = W / "boton_magenta.png"', 'BOTON = W / "boton_pastel.png"')
cambia('fill=(120, 8, 74, 255))', 'fill=(156, 74, 110, 255))')
cambia('d.rounded_rectangle((20, 14, 1940, 318), 152, fill=(232, 28, 140, 255))', 'd.rounded_rectangle((20, 14, 1940, 318), 152, fill=(244, 167, 198, 255))')
cambia('Image.new("RGBA", fa.size, (255, 46, 154, 0))', 'Image.new("RGBA", fa.size, (201, 62, 128, 0))')
cambia('W / "flecha_magenta.png")\nM = ', 'W / "flecha_pastel.png")\nM = ')
cambia('video(W / "flecha_magenta.png", "Flecha magenta")', 'video(W / "flecha_pastel.png", "Flecha rosa pastel")')
cambia('video(BOTON, "Botón magenta")', 'video(BOTON, "Botón rosa pastel")')
# títulos
tramo('TT0 = {}\n', '# destellos:', '''TT0 = {}
for nom, rot in (("t_manual", "Título 3D · ¿TODO A MANO?"), ("t_aprende", "Título 3D · APRENDE IA")):
    r = TIT[nom]; a = I[r["clip"]]["ini"] + r["f0"] / FR; b = I[r["clip"]]["ini"] + r["f1"] / FR; TT0[nom] = (a, b)
    overlay(W / f"{nom}.mov", rot, a, b)

''')
tramo('# destellos:', '# ---------------------------------------------------------------- voz', '''# destello: vuelta a Kari
def destello(t, fuerza):
    s = VideoSegment(M["flash"], tr(t, t + 0.25))
    for dt, v in ((0, 0.0), (0.04, fuerza), (0.25, 0.0)): s.add_keyframe(KP.alpha, us(dt) - (1 if dt == 0.25 else 0), v)
    put(s, "fx")
destello(CTA0, 0.55)

''')
# subtítulos por índice de palabra (sin repetir los rótulos grandes)
cambia('color="#3A0830"', 'color="#4A1532"'); cambia('color="#B4005F"', 'color="#A02C68"')
cambia('"clave":  dict(name="Kari · palabra clave magenta", font="Montserrat", bold=True, color="#FF2E9A", ramp=("#FF6FBE", "#E8118A")',
       '"clave":  dict(name="Kari · palabra clave rosa pastel", font="Montserrat", bold=True, color="#F7B4D0", ramp=("#FBD5E4", "#F4A7C6")')
cambia('"boton":  dict(name="Kari · texto botón", font="Montserrat", bold=True, color="#FFFFFF"', '"boton":  dict(name="Kari · texto botón", font="Montserrat", bold=True, color="#5A1D3C"')
tramo('Y1, Y2, Y3 =', 'script.add_track(TrackType.text, "Subtítulos")', '''Y1, Y2, Y3 = -0.56, -0.74, -0.34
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
''')
# botón del cierre (sin aviso de inversión)
tramo('# ---------------------------------------------------------------- aviso y botón del cierre', 'B0 = snap(CTA0 + 80 / FR)', '# ---------------------------------------------------------------- botón del cierre\n')
cambia('B0 = snap(CTA0 + 80 / FR)', 'B0 = snap(I["palabras"]["cta"][3][0])')
cambia('put(v2.mk_text("COMENTA «TALLER»", B0, TOTAL, "boton", 12, -0.516, 0), "txt")', 'put(v2.mk_text("MÁS INFORMACIÓN", B0, TOTAL, "boton", 12, -0.516, 0), "txt")')
# efectos: un solo golpe grande en «sí o sí»
tramo('G = T["taller1"]\nev = ', 'ev = sorted', '''G = T["siosi"]
ev = [(TT0["t_manual"][0], "whoosh_titulo"), (TT0["t_aprende"][0], "whoosh_titulo"), (T["rapido"], "whoosh_corto"), (T["competencia"], "corte"),
      (T["vanguardia"], "pop1"), (T["competitivo"], "pop2"), (T["ventas"], "pop1"), (T["aprender"], "whoosh_corto"),
      (G - 0.9, "riser"), (G, "impacto_grande"), (G + 0.05, "brillo"), (T["finde"], "obturador"), (T["vina"], "campana"),
      (T["aplicar"], "pop0"), (T["sinprog"], "clic_suave"), (CTA0, "whoosh_corto"), (t_toque, "clic"), (TOTAL - 0.85, "ding")]
''')
(A / "4_borrador.py").write_text(s[0], encoding="utf-8")

# ------------------------------------------------------------------ vista previa fuera de CapCut
s, cambia, tramo = editor(O / "preview.py")
cambia('W = pathlib.Path(__file__).parent / "work_v2"', 'W = pathlib.Path(__file__).parent / "work"')
cambia('for s in ("t_vina", "t_invertir", "t_taller"):', 'for s in ("t_manual", "t_aprende"):')
cambia('ov.append((int(round(CTA0 * FPS)) + 75, int(round(CTA0 * FPS)) + 142, W / "o_telefono.mov"))\n', '')
cambia('ROSA = (1.0, 0.18, 0.60)', 'ROSA = (0.97, 0.71, 0.82)')
cambia('((0.71, 0, 0.37) if e.startswith("clave") else (0.23, 0.03, 0.19))', '((0.63, 0.17, 0.41) if e.startswith("clave") else (0.29, 0.08, 0.20))')
cambia('(0.71, 0, 0.37) else 0.0', '(0.63, 0.17, 0.41) else 0.0')
cambia('aviso = [txt("Taller educativo. No es asesoría financiera", 30), txt("ni garantiza resultados.", 30)]\n', '')
cambia('W / "boton_magenta.png"); tb = txt("COMENTA «TALLER»", 62)', 'W / "boton_pastel.png"); tb = texto_plano("MÁS INFORMACIÓN", 62, (0.35, 0.11, 0.24), FONT, 0.0)')
cambia('flecha = cargar(W / "flecha_magenta.png")', 'flecha = cargar(W / "flecha_pastel.png")')
cambia('B0 = round((CTA0 + 80 / FPS) * FPS) / FPS; G = T["taller1"]', 'B0 = round(I["palabras"]["cta"][3][0] * FPS) / FPS')
tramo('    if 0 <= t - G < 0.25:\n', '    for a, b, spr, y in subs:', '''    if 0 <= t - CTA0 < 0.25:
        v = 0.55 * np.interp(t - CTA0, [0, 0.04, 0.25], [0, 1, 0]); L += (1 - L) * v
''')
tramo('    if t >= G:\n', '    if t >= B0:\n', '')
cambia('str(W.parent.parent / "previa_v2_color_y_voz_1080.mp4")', 'str(W.parent.parent / "previa_montaje_ia_v1_1080.mp4")')
(A / "preview.py").write_text(s[0], encoding="utf-8")
print("ok")
